"""Exercises derived from the student's *own* lecture material (origin = 'source').

Each exercise quotes the lecture text verbatim and carries a precise `source_reference`. Nothing mathematical
is invented here: forms are mechanical transformations (hide the defined term, ask to restate/prove the
lecturer's statement). Self-assessed forms use a rubric and show the lecture text as the model answer.
"""
from __future__ import annotations

import random
import re
import sqlite3
from typing import Any

from .. import db as dbm
from .questions import make_question

BLANK = "\\_\\_\\_\\_"


def source_reference(block: dict[str, Any]) -> dict[str, Any]:
    page = block.get("page_number")
    label = block.get("filename", "source")
    label += f" · p.{page}" if page else (f" · {block['section']}" if block.get("section") else "")
    return {"document_id": block["document_id"], "filename": block.get("filename", ""), "page": page,
            "section": block.get("section", ""), "block_id": block["id"], "label": label}


def topic_blocks(db: sqlite3.Connection, topic_id: int) -> list[dict[str, Any]]:
    return dbm.q(db, """SELECT sb.*, d.filename FROM source_blocks sb JOIN documents d ON d.id = sb.document_id
                        WHERE sb.topic_id = ? ORDER BY sb.order_index""", (topic_id,))


def subject_terms(db: sqlite3.Connection, topic_id: int) -> list[str]:
    rows = dbm.q(db, """SELECT DISTINCT sb.term FROM source_blocks sb
                        JOIN topics t ON t.id = sb.topic_id JOIN chapters c ON c.id = t.chapter_id
                        WHERE sb.block_type = 'definition' AND sb.term != ''
                          AND c.subject_id = (SELECT c2.subject_id FROM topics t2 JOIN chapters c2 ON c2.id = t2.chapter_id WHERE t2.id = ?)""",
                 (topic_id,))
    return [r["term"] for r in rows]


def quote(text: str) -> str:
    return "> " + "\n> ".join(text.splitlines())


def _label(block: dict[str, Any]) -> str:
    kind = block["block_type"].capitalize()
    num = f" {block['number']}" if block.get("number") else ""
    ttl = f" ({block['title']})" if block.get("title") else ""
    return f"{kind}{num}{ttl}"


def _mask(body: str, term: str, mark: str) -> tuple[str, int]:
    pattern = re.compile(re.escape(term), re.IGNORECASE)
    return pattern.subn(mark, body)


def candidates_for_topic(db: sqlite3.Connection, topic_id: int, rng: random.Random | None = None) -> list[dict[str, Any]]:
    """All source-derived question candidates for a topic (deterministic order; callers choose among them)."""
    rng = rng or random.Random(topic_id)
    blocks = topic_blocks(db, topic_id)
    terms = subject_terms(db, topic_id)
    out: list[dict[str, Any]] = []
    for i, b in enumerate(blocks):
        if b["flagged"]:
            continue  # never build exercises on passages flagged as garbled/incomplete
        ref = source_reference(b)
        kind, body = b["block_type"], b["body"].strip()
        if kind == "definition" and b["term"]:
            term = b["term"]
            masked, n = _mask(body, term, "▢▢▢")
            others = [t for t in terms if t.lower() != term.lower()]
            rng.shuffle(others)
            if len(others) >= 3 and len(body) >= 30:
                choices = [term] + others[:3]
                rng.shuffle(choices)
                out.append(make_question(
                    type="multiple_choice", prompt=f"Which term is defined by this statement from your lecture?\n\n{quote(masked)}",
                    choices=choices, answer={"index": choices.index(term)}, difficulty="beginner", category="recall",
                    skill=f"source.term_mc", origin="source", source_reference=ref, topic_id=topic_id,
                    fingerprint=f"src:{b['id']}:term_mc",
                    explanation=f"The lecture ({ref['label']}) defines **{term}**: {body}",
                    hints=["Look at the key properties stated and recall which concept they describe."]))
            if n >= 1:
                cloze, _ = _mask(body, term, BLANK)
                accept = list(dict.fromkeys([term, term.lower(), term + "s", term.lower() + "s"]))
                out.append(make_question(
                    type="fill_blank", prompt=f"Complete the definition from your lecture.\n\n{quote(cloze)}",
                    answer={"blanks": [{"accept": accept, "math": False}]}, difficulty="intermediate", category="recall",
                    skill="source.cloze", origin="source", source_reference=ref, topic_id=topic_id,
                    fingerprint=f"src:{b['id']}:cloze",
                    explanation=f"Original text ({ref['label']}): {body}",
                    hints=["The missing word is the name of the concept being defined."]))
            out.append(make_question(
                type="proof", prompt=f"State the definition of **{term}** from the lecture as precisely as you can.",
                answer={"criteria": ["Names the objects involved and their setting (e.g. the underlying set or field).",
                                     "States every condition of the lecture's definition (none missing).",
                                     "Uses correct mathematical notation and quantifiers."],
                        "model": body},
                difficulty="intermediate", category="recall", skill="source.restate_definition", origin="source",
                source_reference=ref, topic_id=topic_id, fingerprint=f"src:{b['id']}:restate",
                explanation=f"Lecture text ({ref['label']}): {body}",
                hints=["Write the definition from memory first; then compare it with the lecture."]))
        elif kind in ("theorem", "proposition", "lemma", "corollary"):
            proof = next((x for x in blocks[i + 1:i + 3] if x["block_type"] == "proof" and not x["flagged"]), None)
            label = _label(b)
            out.append(make_question(
                type="proof", prompt=f"State **{label}** from your lecture (all hypotheses and the conclusion).",
                answer={"criteria": ["States all hypotheses of the result.", "States the conclusion exactly (no weaker or stronger claim).",
                                     "Uses correct notation."],
                        "model": body},
                difficulty="intermediate", category="recall", skill="source.restate_theorem", origin="source",
                source_reference=ref, topic_id=topic_id, fingerprint=f"src:{b['id']}:restate",
                explanation=f"Lecture text ({ref['label']}): {body}",
                hints=["Recall what has to hold (hypotheses) and what follows (conclusion)."]))
            if proof and len(proof["body"]) > 40:
                out.append(make_question(
                    type="proof", prompt=f"Prove the following statement from your lecture.\n\n{quote(body)}",
                    answer={"criteria": ["Sets up the proof correctly (what is assumed, what has to be shown).",
                                         "Uses the key idea or step of the argument correctly.",
                                         "Justifies every step by a definition, theorem or computation.",
                                         "Reaches the stated conclusion."],
                            "model": proof["body"]},
                    difficulty="advanced", category="proof", skill="source.prove", origin="source",
                    source_reference=source_reference(proof), topic_id=topic_id, fingerprint=f"src:{b['id']}:prove",
                    explanation=f"Lecture proof ({source_reference(proof)['label']}): {proof['body']}",
                    hints=["Start from the hypotheses and use the relevant definitions."]))
        elif kind == "example" and len(body) > 40:
            parts = re.split(r"\n\s*(?:\*\*)?(?:solution|megoldás)\b[.:]?(?:\*\*)?\s*", body, maxsplit=1, flags=re.IGNORECASE)
            if len(parts) == 2 and parts[0].strip() and parts[1].strip():
                question_text, solution = parts[0].strip(), parts[1].strip()
                out.append(make_question(
                    type="proof", prompt=f"Solve this example from your lecture, then compare with the lecture's solution.\n\n{quote(question_text)}",
                    answer={"criteria": ["I obtained the same final result as the lecture.",
                                         "I could justify every step of the calculation.",
                                         "I can explain which definition or theorem each step uses."],
                            "model": solution},
                    difficulty="intermediate", category="computational", skill="source.example", origin="source",
                    source_reference=ref, topic_id=topic_id, fingerprint=f"src:{b['id']}:example",
                    explanation=f"Lecture solution ({ref['label']}): {solution}",
                    hints=["Identify which definition or method from this topic the example uses."]))
    return out


def concept_links_for_topic(db: sqlite3.Connection, topic_id: int) -> list[dict[str, Any]]:
    return dbm.q(db, """SELECT cl.term, cl.related_topic_id AS topic_id, t.title AS topic_title, c.title AS chapter_title, c.order_index AS chapter_order
                        FROM concept_links cl JOIN topics t ON t.id = cl.related_topic_id JOIN chapters c ON c.id = t.chapter_id
                        WHERE cl.topic_id = ? ORDER BY c.order_index, t.order_index""", (topic_id,))
