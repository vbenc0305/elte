"""Persistence helpers for exercises (rows <-> question dicts)."""
from __future__ import annotations

import sqlite3
from typing import Any

from .. import clock
from .. import db as dbm
from ..errors import not_found


def insert_exercise(db: sqlite3.Connection, owner_id: int, topic_id: int, q: dict[str, Any],
                    lesson_id: int | None = None, order_index: int = 0) -> int:
    meta = {**q.get("meta", {}), "category": q.get("category", "computational")}
    return dbm.execute(db, """INSERT INTO exercises (lesson_id, topic_id, owner_id, question, exercise_type, difficulty, options,
                              correct_answer, explanation, hints, steps, meta, source_reference, skill, origin, fingerprint,
                              order_index, created_at)
                              VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                       (lesson_id, topic_id, owner_id, q["prompt"], q["type"], q["difficulty"], dbm.dumps(q.get("choices", [])),
                        dbm.dumps(q.get("answer", {})), q.get("explanation", ""), dbm.dumps(q.get("hints", [])),
                        dbm.dumps(q.get("steps", [])), dbm.dumps(meta),
                        dbm.dumps(q["source_reference"]) if q.get("source_reference") else None,
                        q.get("skill", ""), q.get("origin", "generated"), q["fingerprint"], order_index, clock.now_iso()))


def row_to_question(row: dict[str, Any]) -> dict[str, Any]:
    meta = dbm.loads(row["meta"], {})
    return {
        "id": row["id"], "type": row["exercise_type"], "prompt": row["question"], "difficulty": row["difficulty"],
        "category": meta.get("category", "computational"), "skill": row["skill"], "choices": dbm.loads(row["options"], []),
        "answer": dbm.loads(row["correct_answer"], {}), "explanation": row["explanation"], "hints": dbm.loads(row["hints"], []),
        "steps": dbm.loads(row["steps"], []), "source_reference": dbm.loads(row["source_reference"]), "origin": row["origin"],
        "meta": meta, "topic_id": row["topic_id"], "fingerprint": row["fingerprint"], "lesson_id": row["lesson_id"],
    }


def load_exercise(db: sqlite3.Connection, user_id: int, exercise_id: int) -> tuple[dict[str, Any], dict[str, Any]]:
    row = dbm.one(db, "SELECT * FROM exercises WHERE id = ? AND owner_id = ?", (exercise_id, user_id))
    if not row:
        raise not_found("Exercise")
    return row, row_to_question(row)


def lesson_exercises(db: sqlite3.Connection, lesson_id: int) -> list[dict[str, Any]]:
    return [row_to_question(r) for r in dbm.q(db, "SELECT * FROM exercises WHERE lesson_id = ? ORDER BY order_index, id", (lesson_id,))]
