"""SM-2-inspired adaptive spaced repetition (one schedule per user and topic).

State: interval_days, ease_factor (>= 1.3), repetition_count, lapses, reviews_total/correct, mastery_score.

Quality (0-5, as in SM-2) is derived from the answer:
    1 incorrect / solution revealed      -> lapse: repetition_count = 0, interval = 1 day, ease -= 0.20 (short-term queue)
    3 correct but needed hints (hard)    -> ease -= 0.15, interval x0.7 (shorter)
    4 correct (good)                     -> ease unchanged
    5 correct and clearly easy           -> ease += 0.10, interval x1.3 (longer)

Interval after n correct reviews in a row (enrollment itself schedules review #1 after 1 day):
    n < 5    ladder[n] = 3, 7, 14, 30 days scaled by ease/2.5 (clamped to 0.7..1.4) and by the quality multiplier
    n >= 5   previous interval x ease x quality multiplier
Further adaptive modifiers: low mastery shortens (x0.7), high mastery lengthens (x1.15), poor historical retention
(< 60% over >= 4 reviews) shortens (x0.8), answering correctly after being overdue earns half of the overdue days.
The interval never exceeds 180 days, and a "good/easy" answer never produces a shorter interval than before.
"""
from __future__ import annotations

import sqlite3
from datetime import date, timedelta
from typing import Any

from .. import clock
from .. import db as dbm

LADDER = [1, 3, 7, 14, 30]
MAX_INTERVAL = 180
MIN_EASE = 1.3
DEFAULT_EASE = 2.5


def quality_from(correct: bool, score: float, hints_used: int, revealed: bool, easy: bool = False) -> int:
    if revealed or not correct:
        return 1 if score < 0.5 else 2
    if hints_used > 0:
        return 3
    return 5 if easy else 4


def next_state(state: dict[str, Any], quality: int, today: date, mastery: float = 0.5) -> dict[str, Any]:
    """Pure scheduling function. `state` needs interval_days, ease_factor, repetition_count, lapses, reviews_total,
    reviews_correct and next_review_date (ISO)."""
    ease = float(state["ease_factor"])
    rc = int(state["repetition_count"])
    prev_interval = int(state["interval_days"])
    lapses = int(state["lapses"])
    total = int(state["reviews_total"]) + 1
    correct = int(state["reviews_correct"]) + (1 if quality >= 3 else 0)

    if quality < 3:
        rc, interval, ease, lapses = 0, 1, max(MIN_EASE, ease - 0.20), lapses + 1
    else:
        rc += 1
        mult = {3: 0.7, 4: 1.0, 5: 1.3}[quality]
        ease = max(MIN_EASE, ease + {3: -0.15, 4: 0.0, 5: 0.10}[quality])
        if rc < len(LADDER):
            # enrollment schedules review #1 after LADDER[0] = 1 day; passing it schedules LADDER[1] = 3 days, and so on
            base = LADDER[rc] * min(1.4, max(0.7, ease / DEFAULT_EASE))
        else:
            base = prev_interval * ease
        interval = base * mult
        if mastery < 0.5:
            interval *= 0.7
        elif mastery > 0.9:
            interval *= 1.15
        if total >= 4 and correct / total < 0.6:
            interval *= 0.8
        due = date.fromisoformat(state["next_review_date"])
        overdue = (today - due).days
        if overdue > 0 and quality >= 4:
            interval += overdue * 0.5
        interval = round(interval)
        if quality >= 4 and rc > 1:
            interval = max(interval, prev_interval)
        interval = max(1, min(MAX_INTERVAL, interval))
    return {"interval_days": interval, "ease_factor": round(ease, 3), "repetition_count": rc, "lapses": lapses,
            "reviews_total": total, "reviews_correct": correct,
            "next_review_date": (today + timedelta(days=interval)).isoformat()}


# --- persistence ---------------------------------------------------------------------------------

def get(db: sqlite3.Connection, user_id: int, topic_id: int) -> dict[str, Any] | None:
    return dbm.one(db, "SELECT * FROM review_schedules WHERE user_id = ? AND topic_id = ?", (user_id, topic_id))


def enroll_topics(db: sqlite3.Connection, user_id: int, topic_ids: list[int], today: date, lapse: bool = False) -> int:
    """Add topics to the review system (first review in 1 day). Existing schedules are kept, except that a `lapse`
    (topic failed in a Mini ZH) brings the next review forward to tomorrow."""
    added = 0
    for tid in topic_ids:
        row = get(db, user_id, tid)
        tomorrow = (today + timedelta(days=1)).isoformat()
        if row is None:
            dbm.execute(db, """INSERT INTO review_schedules (user_id, topic_id, next_review_date, interval_days, ease_factor,
                               repetition_count, lapses, mastery_score, created_at) VALUES (?,?,?,?,?,?,?,?,?)""",
                        (user_id, tid, tomorrow, 1, DEFAULT_EASE - (0.2 if lapse else 0), 0, 1 if lapse else 0,
                         0, clock.now_iso()))
            added += 1
        elif lapse and row["next_review_date"] > tomorrow:
            db.execute("""UPDATE review_schedules SET next_review_date = ?, interval_days = 1, repetition_count = 0, lapses = lapses + 1,
                          ease_factor = MAX(?, ease_factor - 0.2) WHERE id = ?""", (tomorrow, MIN_EASE, row["id"]))
    return added


def apply_review(db: sqlite3.Connection, user_id: int, topic_id: int, quality: int, today: date, mastery: float) -> dict[str, Any]:
    row = get(db, user_id, topic_id)
    if row is None:
        enroll_topics(db, user_id, [topic_id], today)
        row = get(db, user_id, topic_id)
        row["next_review_date"] = today.isoformat()
    new = next_state(row, quality, today, mastery)
    db.execute("""UPDATE review_schedules SET next_review_date = ?, interval_days = ?, ease_factor = ?, repetition_count = ?,
                  lapses = ?, reviews_total = ?, reviews_correct = ?, mastery_score = ?, last_reviewed_at = ? WHERE id = ?""",
               (new["next_review_date"], new["interval_days"], new["ease_factor"], new["repetition_count"], new["lapses"],
                new["reviews_total"], new["reviews_correct"], mastery, clock.now_iso(), row["id"]))
    return new


def due_counts(db: sqlite3.Connection, user_id: int, today: date) -> dict[str, int]:
    iso = today.isoformat()
    overdue = dbm.scalar(db, "SELECT COUNT(*) FROM review_schedules WHERE user_id = ? AND next_review_date < ?", (user_id, iso))
    due_today = dbm.scalar(db, "SELECT COUNT(*) FROM review_schedules WHERE user_id = ? AND next_review_date = ?", (user_id, iso))
    total = dbm.scalar(db, "SELECT COUNT(*) FROM review_schedules WHERE user_id = ?", (user_id,))
    return {"overdue": int(overdue), "due_today": int(due_today), "due": int(overdue) + int(due_today), "enrolled": int(total)}
