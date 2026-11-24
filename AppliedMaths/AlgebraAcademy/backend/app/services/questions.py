"""Question model, public (answer-free) views, and grading for every exercise type.

A *question* is a plain dict (JSON-serialisable) so that it can be snapshotted into assessments and
review items:

    type        multiple_choice | true_false | numeric | expression | matrix | vector | number_list |
                fill_blank | proof | multi_step
    prompt      markdown with $...$ LaTeX
    difficulty  beginner | intermediate | advanced
    category    computational | conceptual | recall | proof
    skill       generator key / topic skill, e.g. "eigen.char_poly"
    choices     list[str] (multiple_choice)
    answer      type-specific answer specification (never sent to the client before submission)
    explanation, hints, steps, source_reference, origin, meta
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from typing import Any

import sympy as sp

from . import mathcheck as mc
from .mathcheck import MathParseError

DIFFICULTIES = ("beginner", "intermediate", "advanced")
SELF_ASSESSED_TYPES = {"proof"}


class NeedsClarification(ValueError):
    """The submission cannot be graded yet (e.g. unreadable maths, missing justification).
    It is *not* recorded as an attempt; the student is asked to fix the input."""


@dataclass
class Grade:
    correct: bool
    score: float
    feedback: str = ""
    needs_review: bool = False
    details: list[dict[str, Any]] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {"correct": self.correct, "score": round(self.score, 4), "feedback": self.feedback,
                "needs_review": self.needs_review, "details": self.details}


def fingerprint(skill: str, prompt: str) -> str:
    squashed = re.sub(r"\s+", " ", prompt).strip()
    return hashlib.sha1((skill + "|" + squashed).encode()).hexdigest()[:16]


def make_question(**kw: Any) -> dict[str, Any]:
    q: dict[str, Any] = {
        "type": kw["type"], "prompt": kw["prompt"], "difficulty": kw.get("difficulty", "intermediate"),
        "category": kw.get("category", "computational"), "skill": kw.get("skill", ""),
        "choices": kw.get("choices", []), "answer": kw.get("answer", {}),
        "explanation": kw.get("explanation", ""), "hints": kw.get("hints", []),
        "steps": kw.get("steps", []), "source_reference": kw.get("source_reference"),
        "origin": kw.get("origin", "generated"), "meta": kw.get("meta", {}), "topic_id": kw.get("topic_id"),
    }
    assert q["difficulty"] in DIFFICULTIES, q["difficulty"]
    q["fingerprint"] = kw.get("fingerprint") or fingerprint(q["skill"], q["prompt"])
    return q


# --- public view ---------------------------------------------------------------------------

def public_view(q: dict[str, Any]) -> dict[str, Any]:
    """What the client may see before answering (no solutions, no explanation, no hint text)."""
    ans = q.get("answer") or {}
    view: dict[str, Any] = {
        "type": q["type"], "prompt": q["prompt"], "difficulty": q["difficulty"],
        "category": q.get("category", "computational"), "choices": q.get("choices", []),
        "hint_count": len(q.get("hints", [])), "origin": q.get("origin", "generated"),
        "source_reference": q.get("source_reference"), "self_assessed": q["type"] in SELF_ASSESSED_TYPES,
        "justify": bool(q.get("meta", {}).get("justify")),
        "stage": q.get("meta", {}).get("stage"),
    }
    if q["type"] in ("matrix", "vector"):
        m = mc.parse_matrix(ans["matrix"], allow_symbols=True)
        view["shape"] = [m.rows, m.cols]
    if q["type"] == "fill_blank":
        view["blank_count"] = len(ans.get("blanks", []))
    if q["type"] == "proof":
        view["criteria"] = ans.get("criteria", [])
    if q["type"] == "multi_step":
        view["steps"] = [public_view(s) for s in q.get("steps", [])]
    return view


def answer_display(q: dict[str, Any]) -> str:
    """Markdown/LaTeX rendering of the correct answer, shown only after attempting/revealing."""
    t, a = q["type"], q.get("answer") or {}
    if t == "multiple_choice":
        return q["choices"][a["index"]]
    if t == "true_false":
        return "True" if a["value"] else "False"
    if t == "numeric":
        return f"${mc.tex(mc.parse_expression(a['value']))}$"
    if t == "expression":
        return f"${mc.tex(mc.parse_expression(a['expr']))}$"
    if t in ("matrix", "vector"):
        text = f"${mc.tex_matrix(mc.parse_matrix(a['matrix'], allow_symbols=True))}$"
        return text + (" (any non-zero scalar multiple is accepted)" if a.get("mode") == "proportional" else "")
    if t == "number_list":
        return ", ".join(f"${mc.tex(mc.parse_expression(v))}$" for v in a["values"])
    if t == "fill_blank":
        return "; ".join(b["accept"][0] for b in a["blanks"])
    if t == "proof":
        return a.get("model", "")
    if t == "multi_step":
        return "\n".join(f"{i + 1}. {answer_display(s)}" for i, s in enumerate(q.get("steps", [])))
    return ""


# --- grading --------------------------------------------------------------------------------

def _norm_text(s: str) -> str:
    s = s.casefold().replace("-", " ").replace("_", " ")
    s = re.sub(r"[^\w\s]", "", s)
    s = re.sub(r"^(a|an|the)\s+", "", s.strip())
    return re.sub(r"\s+", " ", s).strip()


def _get_text(sub: dict[str, Any]) -> str:
    return str(sub.get("text", "")).strip()


def grade(q: dict[str, Any], sub: dict[str, Any]) -> Grade:
    """Grade a submission. Raises NeedsClarification / MathParseError when the input cannot be read."""
    t, a = q["type"], q.get("answer") or {}
    try:
        if t == "multiple_choice":
            if sub.get("index") is None:
                raise NeedsClarification("Select one of the options.")
            ok = int(sub["index"]) == a["index"]
            return Grade(ok, 1.0 if ok else 0.0, "" if ok else "That option is not correct.")

        if t == "true_false":
            if sub.get("value") is None:
                raise NeedsClarification("Choose True or False.")
            if q.get("meta", {}).get("justify") and len(str(sub.get("justification", "")).strip()) < 8:
                raise NeedsClarification("Add a short justification (at least a sentence) before submitting.")
            ok = bool(sub["value"]) == bool(a["value"])
            fb = "" if ok else "The truth value is wrong."
            if ok and q.get("meta", {}).get("justify"):
                fb = "Truth value correct. Compare your justification with the model reasoning below."
            return Grade(ok, 1.0 if ok else 0.0, fb)

        if t == "numeric":
            text = _get_text(sub)
            student = mc.parse_number(text)
            expected = mc.parse_expression(a["value"])
            ok = mc.numbers_equal(student, expected, float(a.get("tol", 1e-6)))
            fb = ""
            if not ok and student.decimals is not None and student.decimals < 3:
                fb = "If you answer with decimals, give at least 3 decimal places, or use an exact fraction."
            return Grade(ok, 1.0 if ok else 0.0, fb)

        if t == "expression":
            student = mc.parse_expression(_get_text(sub))
            expected = mc.parse_expression(a["expr"])
            ok = mc.expressions_equal(student, expected)
            return Grade(ok, 1.0 if ok else 0.0, "" if ok else "Your expression is not equivalent to the expected one.")

        if t in ("matrix", "vector"):
            raw = sub.get("matrix") if sub.get("matrix") is not None else sub.get("text", "")
            if raw in ("", None, []):
                raise NeedsClarification("Enter your answer.")
            student = mc.parse_matrix(raw, allow_symbols=a.get("symbolic", False))
            expected = mc.parse_matrix(a["matrix"], allow_symbols=True)
            mode = a.get("mode", "exact")
            if t == "vector" and mode == "exact" and 1 in student.shape and 1 in expected.shape:
                student, expected = sp.Matrix(list(student)), sp.Matrix(list(expected))
            ok, reason = mc.matrices_equal(student, expected, mode)
            return Grade(ok, 1.0 if ok else 0.0, "" if ok else reason)

        if t == "number_list":
            student = mc.parse_number_list(sub.get("text", ""))
            expected = [mc.parse_expression(v) for v in a["values"]]
            ok = mc.multisets_equal(student, expected) if a.get("multiset", True) else mc.sets_equal(student, expected)
            fb = ""
            if not ok and len(student) != len(expected) and a.get("multiset", True):
                fb = f"Expected {len(expected)} values (counting repeats), got {len(student)}."
            return Grade(ok, 1.0 if ok else 0.0, fb)

        if t == "fill_blank":
            blanks = a.get("blanks", [])
            given = sub.get("blanks") or []
            if not any(str(g).strip() for g in given):
                raise NeedsClarification("Fill in the blanks first.")
            correct = 0
            details = []
            for i, spec in enumerate(blanks):
                g = str(given[i]).strip() if i < len(given) else ""
                if spec.get("math"):
                    try:
                        gv = mc.parse_expression(g)
                        ok = any(mc.expressions_equal(gv, mc.parse_expression(x)) for x in spec["accept"])
                    except MathParseError:
                        ok = False
                else:
                    ok = _norm_text(g) in {_norm_text(x) for x in spec["accept"]}
                details.append({"blank": i + 1, "correct": ok})
                correct += ok
            score = correct / max(1, len(blanks))
            return Grade(score > 0.999, score, "" if score > 0.999 else f"{correct} of {len(blanks)} blanks correct.", details=details)

        if t == "proof":
            text = _get_text(sub)
            if len(text) < 20:
                raise NeedsClarification("Write out your argument (at least a couple of sentences) before self-assessing.")
            criteria = a.get("criteria", [])
            checked = list(sub.get("checked") or [])
            if len(checked) != len(criteria):
                raise NeedsClarification("Tick each rubric criterion you satisfied (or leave unticked if not).")
            score = sum(1 for c in checked if c) / max(1, len(criteria))
            ok = score >= 0.8
            return Grade(ok, score, "Self-assessed against the rubric. Compare with the model answer below.",
                         needs_review=True, details=[{"criterion": c, "met": bool(m)} for c, m in zip(criteria, checked)])

        if t == "multi_step":
            subs = sub.get("answers") or []
            steps = q.get("steps", [])
            grades = []
            for i, step in enumerate(steps):
                s = subs[i] if i < len(subs) and subs[i] else None
                if s is None:
                    grades.append(Grade(False, 0.0, "Not answered."))
                else:
                    grades.append(grade(step, s))
            score = sum(g.score for g in grades) / max(1, len(grades))
            return Grade(all(g.correct for g in grades), score, details=[
                {"step": i + 1, **g.as_dict()} for i, g in enumerate(grades)])
    except sp.SympifyError as exc:  # pragma: no cover - defensive
        raise MathParseError("I could not understand that answer.") from exc
    raise NeedsClarification(f"Unsupported question type: {t}")


def grade_step(q: dict[str, Any], index: int, sub: dict[str, Any]) -> Grade:
    steps = q.get("steps", [])
    if q["type"] != "multi_step" or not 0 <= index < len(steps):
        raise NeedsClarification("No such step.")
    return grade(steps[index], sub)


def reference_submission(q: dict[str, Any]) -> dict[str, Any]:
    """A submission that grades as fully correct. Used by tests and the demo tooling only."""
    t, a = q["type"], q.get("answer") or {}
    if t == "multiple_choice":
        return {"index": a["index"]}
    if t == "true_false":
        return {"value": a["value"], "justification": "Reasoning follows from the definition."}
    if t == "numeric":
        return {"text": a["value"]}
    if t == "expression":
        return {"text": a["expr"]}
    if t in ("matrix", "vector"):
        return {"matrix": a["matrix"]}
    if t == "number_list":
        return {"text": ", ".join(a["values"])}
    if t == "fill_blank":
        return {"blanks": [b["accept"][0] for b in a["blanks"]]}
    if t == "proof":
        return {"text": "A complete argument following the model solution.", "checked": [True] * len(a["criteria"])}
    if t == "multi_step":
        return {"answers": [reference_submission(s) for s in q["steps"]]}
    raise ValueError(t)


def describe_submission(q: dict[str, Any], sub: dict[str, Any] | None) -> str:
    """Human-readable text of what the student answered (for results pages and remedial analysis)."""
    if not sub:
        return "(no answer)"
    t = q["type"]
    try:
        if t == "multiple_choice":
            return q["choices"][int(sub["index"])] if sub.get("index") is not None else "(no answer)"
        if t == "true_false":
            return ("True" if sub.get("value") else "False") + (f" — {sub['justification']}" if sub.get("justification") else "")
        if t in ("matrix", "vector"):
            m = sub.get("matrix")
            if isinstance(m, list):
                return "; ".join("[" + ", ".join(str(x) for x in (r if isinstance(r, list) else [r])) + "]" for r in m)
            return str(sub.get("text", m or ""))
        if t == "fill_blank":
            return " | ".join(str(b) for b in (sub.get("blanks") or []))
        if t == "proof":
            return str(sub.get("text", ""))[:600]
        if t == "multi_step":
            return " ; ".join(describe_submission(s, a) for s, a in zip(q["steps"], sub.get("answers") or []))
    except (KeyError, ValueError, IndexError, TypeError):
        return "(unreadable answer)"
    return str(sub.get("text", ""))
