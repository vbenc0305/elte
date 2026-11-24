"""AI provider abstraction, lightweight retrieval (BM25) and grounded generation.

* Nothing here is required for the core app: with `AA_AI_PROVIDER=none` (default) the learning engine, generators,
  SymPy validation and spaced repetition all work; only the features listed in `status()["features"]` need a provider.
* Credentials are read from environment variables only (AA_AI_API_KEY ...), never stored in code or the database.
* Retrieval-augmented generation: the model only sees passages retrieved from the student's own lecture material,
  must cite them as [S1], [S2]..., and its answer is rejected if it cites passages that were not provided.
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import sqlite3
import subprocess
import tempfile
import urllib.error
import urllib.request
from collections import Counter
from dataclasses import dataclass
from typing import Any, Protocol

from ..config import Settings
from .. import db as dbm
from ..errors import AppError, bad_request, unprocessable
from . import mathcheck as mc
from .exercise_store import insert_exercise
from .questions import make_question
from .source_exercises import source_reference

FEATURES = ["Ask the tutor (grounded explanations of your lecture)", "AI-assisted exercise generation from your lecture"]


class AIProvider(Protocol):
    name: str
    available: bool

    def complete(self, system: str, user: str, max_tokens: int = 900) -> str: ...


class NullProvider:
    name = "none"
    available = False

    def complete(self, system: str, user: str, max_tokens: int = 900) -> str:  # pragma: no cover - never called
        raise AppError(503, "ai_not_configured", "No AI provider is configured.")


class OpenAICompatibleProvider:
    """Works with any server that implements the OpenAI chat-completions API (OpenAI, Azure proxies, vLLM, Ollama, ...)."""

    def __init__(self, base_url: str, api_key: str, model: str):
        self.name, self.available = f"openai-compatible:{model}", True
        self.base_url, self.api_key, self.model = base_url.rstrip("/"), api_key, model

    def complete(self, system: str, user: str, max_tokens: int = 900) -> str:
        body = json.dumps({"model": self.model, "temperature": 0.2, "max_tokens": max_tokens,
                           "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}).encode()
        req = urllib.request.Request(f"{self.base_url}/chat/completions", data=body, method="POST",
                                     headers={"Content-Type": "application/json", "Authorization": f"Bearer {self.api_key}"})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310 - URL comes from operator configuration
                data = json.loads(resp.read())
            return data["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as exc:
            try:
                reason = json.loads(exc.read())["error"]["message"]
            except (ValueError, KeyError, TypeError):
                reason = exc.reason
            raise AppError(502, "ai_unavailable", f"The AI provider rejected the request (HTTP {exc.code}): {reason}") from exc
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError) as exc:
            raise AppError(502, "ai_unavailable", "The AI provider did not return a usable answer. Try again later.") from exc


class BobShellProvider:
    """Uses IBM Bob Shell (`bob run`) as the model, billed in Bobcoins. Needs the `bob` CLI and BOB_API_KEY in the environment.

    Every call is a one-shot, tool-less session in an empty temporary workspace, capped by --max-cost and --max-turns.
    """

    name, available = "bob-shell", True
    SYSTEM_SUFFIX = "\n\nAnswer directly with the requested output only. Do not use any tools, do not read or write files."

    def __init__(self, command: str = "bob", max_cost: str = "0.5", team_id: str = "", timeout: int = 180):
        self.command, self.max_cost, self.team_id, self.timeout = command, max_cost, team_id, timeout

    def _args(self, exe: str, workspace: str) -> list[str]:
        args = [exe, "run", "--format", "json", "--mode", "ask", "--max-turns", "3", "--max-cost", str(self.max_cost),
                "--disable-tool-groups", "edit,execute,mcp", "--disable-mcp", "--disable-subagents",
                "--workspace", workspace, "--trust"]
        if self.team_id:
            args += ["--team-id", self.team_id]
        return args

    def complete(self, system: str, user: str, max_tokens: int = 900) -> str:
        exe = shutil.which(self.command)
        if not exe:
            raise AppError(503, "ai_not_configured", f"Bob Shell was not found ('{self.command}'). Install it and make sure `bob` is on the PATH of the server.")
        if not os.environ.get("BOB_API_KEY"):
            raise AppError(503, "ai_not_configured", "BOB_API_KEY is not set. Create an Inference API key in the Bob web portal and set it in the server environment.")
        prompt = f"{system}{self.SYSTEM_SUFFIX}\n\n{user}"
        with tempfile.TemporaryDirectory(prefix="aa-bob-") as workspace:
            try:
                proc = subprocess.run(self._args(exe, workspace), input=prompt, capture_output=True, text=True, encoding="utf-8",
                                      timeout=self.timeout, cwd=workspace)  # noqa: S603 - fixed argv, no shell
            except subprocess.TimeoutExpired as exc:
                raise AppError(502, "ai_unavailable", f"Bob Shell did not answer within {self.timeout} seconds.") from exc
            except OSError as exc:
                raise AppError(502, "ai_unavailable", f"Bob Shell could not be started: {exc}") from exc
        return self._answer(proc)

    @staticmethod
    def _answer(proc: "subprocess.CompletedProcess[str]") -> str:
        text = (proc.stdout or "").strip()
        result = None
        for candidate in (text, *(m for m in re.findall(r"\{.*\}", text, re.DOTALL))):
            try:
                parsed = json.loads(candidate)
            except ValueError:
                continue
            if isinstance(parsed, dict) and parsed.get("type") == "result":
                result = parsed
                break
        if result is None or result.get("status") != "success" or not str(result.get("last_message") or "").strip():
            detail = ((proc.stderr or "").strip() or text)[:300] or f"exit code {proc.returncode}"
            raise AppError(502, "ai_unavailable", f"Bob Shell did not return an answer: {detail}")
        return str(result["last_message"])


def get_provider(settings: Settings) -> AIProvider:
    if settings.ai_provider == "bob":
        return BobShellProvider(settings.bob_command, settings.bob_max_cost, settings.bob_team_id)
    if settings.ai_provider == "openai" and settings.ai_api_key and settings.ai_model:
        return OpenAICompatibleProvider(settings.ai_base_url, settings.ai_api_key, settings.ai_model)
    return NullProvider()


def status(provider: AIProvider) -> dict[str, Any]:
    return {"configured": provider.available, "provider": provider.name,
            "requires_ai": FEATURES,
            "works_without_ai": ["Importing PDF/DOCX/TXT/Markdown lectures", "Theory lessons built from your lecture text",
                                 "Generated exercises verified with SymPy", "Mini ZH, remedial lessons, spaced repetition, statistics"],
            "setup": "Set AA_AI_PROVIDER=openai, AA_AI_API_KEY, AA_AI_MODEL (and optionally AA_AI_BASE_URL) in the server environment and restart. "
                     "Or use Bob Shell: AA_AI_PROVIDER=bob with the `bob` CLI installed and BOB_API_KEY set."}


# --- retrieval ------------------------------------------------------------------------------------

_TOKEN = re.compile(r"[\wáéíóöőúüű]+", re.IGNORECASE)


def _tokens(text: str) -> list[str]:
    return [t.lower() for t in _TOKEN.findall(text) if len(t) > 1]


def retrieve(db: sqlite3.Connection, user_id: int, query: str, subject_id: int | None = None, topic_id: int | None = None,
             k: int = 5) -> list[dict[str, Any]]:
    sql = """SELECT sb.*, d.filename FROM source_blocks sb JOIN documents d ON d.id = sb.document_id
             WHERE d.user_id = ? AND sb.flagged = 0"""
    params: list[Any] = [user_id]
    if subject_id:
        sql += " AND d.subject_id = ?"
        params.append(subject_id)
    blocks = dbm.q(db, sql, params)
    if not blocks:
        return []
    docs = [_tokens(f"{b['title']} {b['term']} {b['body']}") for b in blocks]
    avg = sum(len(d) for d in docs) / len(docs) or 1
    df: Counter[str] = Counter()
    for d in docs:
        df.update(set(d))
    q_tokens = _tokens(query)
    scored = []
    for b, d in zip(blocks, docs):
        tf = Counter(d)
        score = 0.0
        for t in set(q_tokens):
            if t not in tf:
                continue
            idf = math.log(1 + (len(docs) - df[t] + 0.5) / (df[t] + 0.5))
            score += idf * tf[t] * 2.2 / (tf[t] + 1.2 * (0.25 + 0.75 * len(d) / avg))
        if topic_id and b["topic_id"] == topic_id:
            score += 0.5 if score > 0 else 0.3
        if score > 0:
            scored.append((score, b))
    scored.sort(key=lambda x: -x[0])
    return [{**b, "score": round(s, 3)} for s, b in scored[:k]]


def _context(passages: list[dict[str, Any]]) -> str:
    return "\n\n".join(f"[S{i + 1}] ({source_reference(p)['label']}; {p['block_type']})\n{p['body']}" for i, p in enumerate(passages))


# --- grounded answers ------------------------------------------------------------------------------

SYSTEM_EXPLAIN = ("You are a careful university mathematics tutor. Answer ONLY using the numbered lecture passages provided. "
                  "Cite every claim you take from the lecture as [S1], [S2]. If the passages do not contain what is needed, say "
                  "'The lecture material does not cover this' and do not invent definitions, theorems or formulas. Clearly label "
                  "anything that is your own supplementary explanation with the prefix 'Supplementary:'. Use LaTeX with $...$.")


def verify_citations(answer: str, n_passages: int) -> dict[str, Any]:
    cited = {int(x) for x in re.findall(r"\[S(\d+)\]", answer)}
    invalid = sorted(c for c in cited if c < 1 or c > n_passages)
    return {"cited": sorted(cited), "invalid": invalid, "grounded": bool(cited) and not invalid}


def explain(db: sqlite3.Connection, provider: AIProvider, user_id: int, question: str, topic_id: int | None = None,
            subject_id: int | None = None) -> dict[str, Any]:
    if not provider.available:
        raise AppError(503, "ai_not_configured", "Ask the tutor needs an AI provider. See Settings > AI for setup instructions.")
    passages = retrieve(db, user_id, question, subject_id, topic_id)
    if not passages:
        return {"answer": "The lecture material you imported does not contain passages related to this question.",
                "sources": [], "grounded": False, "warnings": ["No matching lecture passages were found."]}
    answer = provider.complete(SYSTEM_EXPLAIN, f"Lecture passages:\n\n{_context(passages)}\n\nStudent question: {question}")
    check = verify_citations(answer, len(passages))
    warnings = []
    if check["invalid"]:
        warnings.append("The answer cited passages that do not exist; treat it as unverified.")
    if not check["cited"]:
        warnings.append("The answer does not cite the lecture; treat it as unverified general knowledge.")
    return {"answer": answer, "grounded": check["grounded"], "warnings": warnings,
            "sources": [{"id": f"S{i + 1}", **source_reference(p), "block_type": p["block_type"], "excerpt": p["body"][:400]}
                        for i, p in enumerate(passages)]}


AI_REQUIRED = ("Exercises are written by AI from your lecture material, but no AI provider is configured. Set AA_AI_PROVIDER=openai, "
               "AA_AI_API_KEY and AA_AI_MODEL (optionally AA_AI_BASE_URL) in the server environment and restart the server.")

SYSTEM_EXERCISES = ("You write PRACTICE PROBLEMS for a university mathematics course, in the style of a problem set or exam. This is NOT a "
                    "reading quiz. The numbered lecture passages are the theory the student has just learned: use them to decide WHICH "
                    "definitions, theorems and methods to practise, and rely only on facts that appear in them.\n"
                    "Every problem must be a NEW, self-contained task that the student solves by APPLYING that theory to concrete data you "
                    "invent (specific matrices, vectors, polynomials, numbers or maps) - for example compute, find, determine, decide whether, "
                    "classify, check or give a counterexample for a specific object. All data needed must be stated in the prompt.\n"
                    "Forbidden: asking what the lecture says; asking to recall, restate or identify a definition or theorem; true/false "
                    "statements that merely repeat a general fact from the text; copying an example from the passages (change the numbers); "
                    "mentioning 'the lecture', 'the passage', 'the text', 'according to' or the labels S1, S2 in the prompt or choices.\n"
                    "Keep numbers small so the problem can be solved by hand, and solve each problem yourself before writing its answer. "
                    "For multiple_choice, make the wrong choices typical wrong results (common mistakes), not nonsense, and state the full "
                    "question in the prompt together with its data (never just 'which statement is true?'). A numeric answer must be ONE "
                    "number or fraction (an eigenvalue, trace, determinant, rank, dimension, one entry) - never a vector, matrix or set; "
                    "ask for a single quantity or use multiple_choice instead. Use true_false only for a claim about one specific concrete "
                    "object, and then the explanation must justify it.\n"
                    'Return a JSON array (no prose) of objects: {"type": "multiple_choice"|"true_false"|"numeric", "prompt": str (LaTeX in $...$), '
                    '"choices": [4 strings] (multiple_choice only), "answer": index for multiple_choice, true/false for true_false, '
                    'an exact number or fraction string for numeric, "explanation": str (a short worked solution), '
                    '"hint": str (a nudge towards the method that does not give the answer away), "source": "S1" (the passage whose '
                    "theory the problem practises)}. Use different passages for different problems where possible.")

DIFFICULTY_GUIDE = {
    "beginner": "beginner level: a one-step application of a single method to a small concrete example (2x2 matrices, vectors in R^2 or R^3)",
    "intermediate": "intermediate level: a short calculation of two or three steps that combines two ideas on a concrete example",
    "advanced": "advanced level: a multi-step problem (e.g. 3x3 or parameter-dependent data, constructing a counterexample, or combining several results) with a single checkable answer",
}

_LECTURE_META = re.compile(r"\b(lecture|passages?|according to|the text|the notes|S\d+)\b", re.IGNORECASE)


def _topic_passages(db: sqlite3.Connection, user_id: int, topic: dict[str, Any], k: int = 3) -> list[dict[str, Any]]:
    found = retrieve(db, user_id, topic["title"], None, topic["id"], k=k + 3)
    own = [p for p in found if p["topic_id"] == topic["id"]]
    return (own or found)[:k]


def _json_items(raw: str) -> list[Any]:
    """The JSON array in a model reply. If the reply was cut off or has one broken item, keep the complete objects before it."""
    start = raw.find("[")
    if start < 0:
        return []
    try:
        items = json.loads(raw[start:raw.rfind("]") + 1])
        return items if isinstance(items, list) else []
    except ValueError:
        pass
    decoder, pos, items = json.JSONDecoder(), start + 1, []
    while True:
        nxt = raw.find("{", pos)
        if nxt < 0:
            return items
        try:
            obj, pos = decoder.raw_decode(raw, nxt)
        except ValueError:
            return items
        items.append(obj)


def _propose(provider: AIProvider, passages: list[dict[str, Any]], count: int, difficulty: str) -> list[Any]:
    raw = provider.complete(SYSTEM_EXERCISES, f"Lecture passages:\n\n{_context(passages)}\n\n"
                                              f"Write {count} practice problems at {DIFFICULTY_GUIDE[difficulty]}.", max_tokens=600 + 550 * count)
    return _json_items(raw)


def generate_questions(db: sqlite3.Connection, provider: AIProvider, user_id: int, topics: list[dict[str, Any]], difficulty: str,
                       count: int, avoid: set[str] | None = None) -> list[dict[str, Any]]:
    """AI-written, lecture-grounded questions for `topics` (not stored). Each question is attributed to the topic of the passage it cites."""
    if not provider.available:
        raise AppError(503, "ai_not_configured", AI_REQUIRED)
    seen_passages: set[int] = set()
    passages: list[dict[str, Any]] = []
    for t in topics:
        for p in _topic_passages(db, user_id, t, k=max(2, min(4, 8 // max(1, len(topics)) + 1))):
            if p["id"] not in seen_passages:
                seen_passages.add(p["id"])
                passages.append(p)
    if not passages:
        raise unprocessable("These topics have no usable lecture passages.", "no_sources")
    seen = set(avoid or ())
    out: list[dict[str, Any]] = []
    for item in _propose(provider, passages[:12], count + 2, difficulty):  # a little spare for items that fail validation
        if len(out) >= count:
            break
        try:
            q = _to_question(item, passages[:12], None, difficulty)
        except (KeyError, ValueError, TypeError, IndexError, AttributeError, mc.MathParseError):
            continue
        if q["fingerprint"] in seen:
            continue
        seen.add(q["fingerprint"])
        out.append(q)
    if not out:
        raise unprocessable("The AI provider returned no valid questions. Nothing was added.", "no_valid_questions")
    return out


def fill_practice_lesson(db: sqlite3.Connection, provider: AIProvider, user_id: int, lesson: dict[str, Any]) -> int:
    """Write the exercises of an (empty) 'Independent practice' lesson with AI, grounded in the chapter's lecture passages."""
    from .content_builder import PRACTICE_SIZE
    topics = ([dbm.one(db, "SELECT * FROM topics WHERE id = ?", (lesson["topic_id"],))] if lesson["topic_id"]
              else dbm.q(db, "SELECT * FROM topics WHERE chapter_id = ? ORDER BY order_index", (lesson["chapter_id"],)))
    qs = generate_questions(db, provider, user_id, [t for t in topics if t], lesson["difficulty"], PRACTICE_SIZE)
    for i, q in enumerate(qs):
        insert_exercise(db, user_id, q["topic_id"], q, lesson["id"], i)
    return len(qs)


def generate_exercises(db: sqlite3.Connection, provider: AIProvider, user_id: int, topic_id: int, count: int = 3,
                       difficulty: str = "intermediate") -> list[dict[str, Any]]:
    topic = dbm.one(db, "SELECT t.* FROM topics t JOIN chapters c ON c.id = t.chapter_id JOIN subjects s ON s.id = c.subject_id "
                        "WHERE t.id = ? AND s.user_id = ?", (topic_id, user_id))
    if not topic:
        raise bad_request("Unknown topic.")
    out = []
    for q in generate_questions(db, provider, user_id, [topic], difficulty, count):
        q["meta"] = {**q.get("meta", {}), "purpose": "practice", "ai_generated": True}
        eid = insert_exercise(db, user_id, q["topic_id"], q, None, 0)
        from .exercises import view
        out.append(view(q, eid))
    return out


def _to_question(it: dict[str, Any], passages: list[dict[str, Any]], topic_id: int | None, difficulty: str = "intermediate") -> dict[str, Any]:
    t = it["type"]
    src_n = int(str(it["source"]).lstrip("S")) - 1
    if src_n < 0:
        raise IndexError("bad source")
    passage = passages[src_n]  # raises IndexError when the model cites a non-existent passage
    ref = source_reference(passage)
    prompt = str(it["prompt"]).strip()
    if _LECTURE_META.search(prompt) or any(_LECTURE_META.search(str(c)) for c in it.get("choices") or []):
        raise ValueError("refers to the lecture instead of posing a self-contained problem")
    hint = str(it.get("hint") or "").strip()
    common = dict(prompt=prompt, difficulty=difficulty, category="conceptual", skill="ai.generated", origin="ai", source_reference=ref,
                  topic_id=topic_id or passage["topic_id"],
                  explanation=str(it.get("explanation", "")) + "\n\n*AI-generated from your lecture; verify against the source.*",
                  hints=[hint] if hint else ["Reread the cited lecture passage."])
    if t == "multiple_choice":
        choices = [str(c) for c in it["choices"]]
        idx = int(it["answer"])
        if len(choices) < 3 or not 0 <= idx < len(choices):
            raise ValueError("bad choices")
        return make_question(type=t, choices=choices, answer={"index": idx}, **common)
    if t == "true_false":
        if not isinstance(it["answer"], bool):
            raise ValueError("bad answer")
        return make_question(type=t, answer={"value": it["answer"]}, **common)
    if t == "numeric":
        value = str(it["answer"])
        if not mc.parse_number(value).value.is_number:  # a vector like "(1,1)" is not a checkable numeric answer
            raise ValueError("numeric answer must be a single number")
        return make_question(type=t, answer={"value": value}, **{**common, "category": "computational"})
    raise ValueError("unsupported type")
