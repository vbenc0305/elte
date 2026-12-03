"""Exercises derived from the student's *own* lecture material (origin = 'source').

Each exercise quotes the lecture text verbatim and carries a precise `source_reference`. Nothing mathematical
is invented here: forms are mechanical transformations (hide the defined term).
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
    return out


def concept_links_for_topic(db: sqlite3.Connection, topic_id: int) -> list[dict[str, Any]]:
    return dbm.q(db, """SELECT cl.term, cl.related_topic_id AS topic_id, t.title AS topic_title, c.title AS chapter_title, c.order_index AS chapter_order
                        FROM concept_links cl JOIN topics t ON t.id = cl.related_topic_id JOIN chapters c ON c.id = t.chapter_id
                        WHERE cl.topic_id = ? ORDER BY c.order_index, t.order_index""", (topic_id,))
