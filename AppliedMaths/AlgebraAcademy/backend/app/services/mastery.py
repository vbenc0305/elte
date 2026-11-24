"""Per-topic mastery and weakness detection.

Mastery of a topic is a recency- and difficulty-weighted accuracy over the student's last attempts on that topic,
shrunk towards a neutral prior so that a single answer can neither make a topic "Critical" nor "Strong".
Mastery is tracked per topic, never per chapter: one wrong answer only moves the topic it belongs to.
"""
from __future__ import annotations

import sqlite3
from typing import Any

from .. import db as dbm

WINDOW = 30                # most recent attempts considered
DECAY = 0.88               # weight multiplier per step back in time
PRIOR_WEIGHT = 1.5         # pseudo-observations at PRIOR_VALUE
PRIOR_VALUE = 0.5
HINT_FACTOR = 0.85         # an answer found with hints counts a little less
DIFF_WEIGHT = {"beginner": 0.8, "intermediate": 1.0, "advanced": 1.3}
MIN_ATTEMPTS_FOR_WEAKNESS = 3

LABELS = [(0.90, "Strong"), (0.70, "Good"), (0.50, "Weak"), (0.0, "Critical")]


def label_for(mastery: float, attempts: int) -> str:
    if attempts == 0:
        return "New"
    for threshold, label in LABELS:
        if mastery >= threshold:
            return label
    return "Critical"


def compute(attempts: list[dict[str, Any]]) -> float:
    """`attempts` newest first. Returns mastery in [0, 1]."""
    num = den = 0.0
    for i, a in enumerate(attempts[:WINDOW]):
        w = (DECAY ** i) * DIFF_WEIGHT.get(a.get("difficulty", "intermediate"), 1.0)
        value = float(a["score"]) * (HINT_FACTOR if a.get("hints_used") and a["score"] >= 0.999 else 1.0)
        num += w * value
        den += w
    num += PRIOR_WEIGHT * PRIOR_VALUE
    den += PRIOR_WEIGHT
    return round(num / den, 4)


# Only the *first* attempt at an exercise counts: retrying after seeing the solution must not inflate mastery.
FIRST_ONLY = """AND NOT EXISTS (SELECT 1 FROM exercise_attempts p WHERE p.user_id = a.user_id
                                AND p.exercise_id = a.exercise_id AND p.id < a.id)"""


def topic_attempts(db: sqlite3.Connection, user_id: int, topic_id: int) -> list[dict[str, Any]]:
    return dbm.q(db, f"""SELECT a.score, a.is_correct, a.hints_used, a.difficulty, a.created_at FROM exercise_attempts a
                        WHERE a.user_id = ? AND a.topic_id = ? {FIRST_ONLY} ORDER BY a.created_at DESC, a.id DESC LIMIT ?""",
                 (user_id, topic_id, WINDOW))


def topic_stats(db: sqlite3.Connection, user_id: int, topic_id: int) -> dict[str, Any]:
    attempts = topic_attempts(db, user_id, topic_id)
    total = int(dbm.scalar(db, f"SELECT COUNT(*) FROM exercise_attempts a WHERE a.user_id = ? AND a.topic_id = ? {FIRST_ONLY}",
                           (user_id, topic_id)))
    correct = int(dbm.scalar(db, f"SELECT COALESCE(SUM(a.is_correct),0) FROM exercise_attempts a WHERE a.user_id = ? AND a.topic_id = ? {FIRST_ONLY}",
                             (user_id, topic_id)))
    m = compute(attempts) if attempts else 0.0
    return {"topic_id": topic_id, "attempts": total, "correct": correct,
            "accuracy": round(correct / total, 4) if total else None, "mastery": m,
            "label": label_for(m, total), "confidence": "low" if total < MIN_ATTEMPTS_FOR_WEAKNESS else "ok",
            "is_weak": total >= MIN_ATTEMPTS_FOR_WEAKNESS and m < 0.70}


def sync_schedule(db: sqlite3.Connection, user_id: int, topic_id: int) -> float:
    """Store the latest mastery in the review schedule (if the topic is enrolled)."""
    m = topic_stats(db, user_id, topic_id)["mastery"]
    db.execute("UPDATE review_schedules SET mastery_score = ? WHERE user_id = ? AND topic_id = ?", (m, user_id, topic_id))
    return m


def chapter_table(db: sqlite3.Connection, user_id: int, chapter_id: int) -> list[dict[str, Any]]:
    rows = []
    for t in dbm.q(db, "SELECT id, title FROM topics WHERE chapter_id = ? ORDER BY order_index", (chapter_id,)):
        rows.append({"title": t["title"], **topic_stats(db, user_id, t["id"])})
    return rows


def subject_topics(db: sqlite3.Connection, user_id: int, subject_id: int | None = None, track: str | None = None) -> list[dict[str, Any]]:
    sql = """SELECT t.id, t.title, t.skill_tags, c.id AS chapter_id, c.title AS chapter_title, c.order_index AS chapter_order,
                    t.order_index, c.track AS track, c.status AS chapter_status, w.week_number AS week_number
             FROM topics t JOIN chapters c ON c.id = t.chapter_id JOIN subjects s ON s.id = c.subject_id
             LEFT JOIN weeks w ON w.id = c.week_id
             WHERE s.user_id = ?"""
    params: list[Any] = [user_id]
    if subject_id is not None:
        sql += " AND s.id = ?"
        params.append(subject_id)
    if track:
        sql += " AND c.track = ?"
        params.append(track)
    return dbm.q(db, sql + " ORDER BY c.track DESC, COALESCE(w.week_number, 0), c.order_index, t.order_index", params)


def all_topic_stats(db: sqlite3.Connection, user_id: int, subject_id: int | None = None, track: str | None = None) -> list[dict[str, Any]]:
    out = []
    for t in subject_topics(db, user_id, subject_id, track):
        s = topic_stats(db, user_id, t["id"])
        out.append({**t, "topic_id": t["id"], **s})
    return out


def weak_topics(db: sqlite3.Connection, user_id: int, subject_id: int | None = None, limit: int = 10, track: str | None = None) -> list[dict[str, Any]]:
    weak = [t for t in all_topic_stats(db, user_id, subject_id, track) if t["is_weak"]]
    weak.sort(key=lambda t: t["mastery"])
    return weak[:limit]


def explanation_for(db: sqlite3.Connection, topic_id: int) -> dict[str, Any]:
    """Pointer to the theory lesson that explains a weak topic."""
    row = dbm.one(db, "SELECT id, title, chapter_id FROM lessons WHERE topic_id = ? AND lesson_type = 'theory' ORDER BY order_index LIMIT 1",
                  (topic_id,))
    return {"lesson_id": row["id"], "title": row["title"], "chapter_id": row["chapter_id"]} if row else {}

