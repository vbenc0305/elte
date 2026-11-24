"""Chapter state machine, lesson completion rules, XP for lessons, and exercise attempt recording.

Chapter unlocking is strictly linear: the first chapter that is not completed is the "frontier" (available / in progress);
every later, uncompleted chapter is locked. Completed chapters always stay completed, even when chapters are reordered.
A chapter becomes completed only through a passed Mini ZH (see assessments.py).
"""
from __future__ import annotations

import sqlite3
from typing import Any

from .. import clock
from .. import db as dbm
from ..errors import bad_request, not_found
from . import gamification as gm
from . import mastery, tracks

MAX_SECONDS = 3600  # sanity cap for client-reported durations


def owned_chapter(db: sqlite3.Connection, user_id: int, chapter_id: int) -> dict[str, Any]:
    row = dbm.one(db, """SELECT c.* FROM chapters c JOIN subjects s ON s.id = c.subject_id
                         WHERE c.id = ? AND s.user_id = ?""", (chapter_id, user_id))
    if not row:
        raise not_found("Chapter")
    return row


def owned_lesson(db: sqlite3.Connection, user_id: int, lesson_id: int) -> dict[str, Any]:
    row = dbm.one(db, """SELECT l.* FROM lessons l JOIN chapters c ON c.id = l.chapter_id JOIN subjects s ON s.id = c.subject_id
                         WHERE l.id = ? AND s.user_id = ?""", (lesson_id, user_id))
    if not row:
        raise not_found("Lesson")
    return row


def owned_topic(db: sqlite3.Connection, user_id: int, topic_id: int) -> dict[str, Any]:
    row = dbm.one(db, """SELECT t.* FROM topics t JOIN chapters c ON c.id = t.chapter_id JOIN subjects s ON s.id = c.subject_id
                         WHERE t.id = ? AND s.user_id = ?""", (topic_id, user_id))
    if not row:
        raise not_found("Topic")
    return row


# --- chapter statuses ------------------------------------------------------------------------

def _touched(db: sqlite3.Connection, user_id: int, chapter_id: int) -> bool:
    return bool(dbm.scalar(db, """SELECT 1 FROM lesson_progress lp JOIN lessons l ON l.id = lp.lesson_id
                                  WHERE lp.user_id = ? AND l.chapter_id = ? LIMIT 1""", (user_id, chapter_id)) or
                dbm.scalar(db, """SELECT 1 FROM exercise_attempts a JOIN topics t ON t.id = a.topic_id
                                  WHERE a.user_id = ? AND t.chapter_id = ? LIMIT 1""", (user_id, chapter_id)))


def refresh_chapter_statuses(db: sqlite3.Connection, user_id: int, subject_id: int) -> None:
    """Linear unlocking *per learning track*: the first uncompleted chapter of each track is its frontier.

    Chapters after the frontier are locked, except that a chapter the student has already worked on is never locked
    again (e.g. when an earlier week is imported later): importing material must never take away existing progress.
    """
    for track in tracks.TRACKS:
        frontier_seen = False
        for c in tracks.ordered_chapters(db, subject_id, track):
            if c["status"] == "completed":
                continue
            touched = _touched(db, user_id, c["id"])
            if frontier_seen:
                new = "in_progress" if touched else "locked"
            else:
                frontier_seen = True
                new = "in_progress" if touched else "available"
            if new != c["status"]:
                db.execute("UPDATE chapters SET status = ?, completion_date = NULL WHERE id = ?", (new, c["id"]))


def renumber_chapters(db: sqlite3.Connection, subject_id: int, ordered_ids: list[int]) -> None:
    for i, cid in enumerate(ordered_ids, start=1):
        db.execute("UPDATE chapters SET order_index = ? WHERE id = ? AND subject_id = ?", (i, cid, subject_id))


# --- lesson state ------------------------------------------------------------------------------

def completed_lesson_ids(db: sqlite3.Connection, user_id: int, chapter_id: int) -> set[int]:
    rows = dbm.q(db, """SELECT lp.lesson_id FROM lesson_progress lp JOIN lessons l ON l.id = lp.lesson_id
                        WHERE lp.user_id = ? AND l.chapter_id = ?""", (user_id, chapter_id))
    return {r["lesson_id"] for r in rows}


def chapter_lessons(db: sqlite3.Connection, user_id: int, chapter_id: int, include_remedial: bool = True) -> list[dict[str, Any]]:
    done = completed_lesson_ids(db, user_id, chapter_id)
    rows = dbm.q(db, "SELECT id, topic_id, title, lesson_type, difficulty, estimated_duration, order_index, assessment_id "
                     "FROM lessons WHERE chapter_id = ? ORDER BY order_index, id", (chapter_id,))
    return [{**r, "completed": r["id"] in done} for r in rows if include_remedial or r["lesson_type"] != "remedial"]


def chapter_progress(db: sqlite3.Connection, user_id: int, chapter_id: int) -> dict[str, Any]:
    lessons = chapter_lessons(db, user_id, chapter_id, include_remedial=False)
    done = sum(1 for l in lessons if l["completed"])
    nxt = next((l for l in lessons if not l["completed"]), None)
    return {"lessons_total": len(lessons), "lessons_done": done, "percent": round(100 * done / len(lessons)) if lessons else 0,
            "next_lesson_id": nxt["id"] if nxt else None}


def exercise_progress(db: sqlite3.Connection, user_id: int, lesson_id: int) -> dict[int, dict[str, Any]]:
    rows = dbm.q(db, """SELECT e.id, COUNT(a.id) AS attempts, COALESCE(MAX(a.is_correct), 0) AS solved
                        FROM exercises e LEFT JOIN exercise_attempts a ON a.exercise_id = e.id AND a.user_id = ?
                        WHERE e.lesson_id = ? GROUP BY e.id""", (user_id, lesson_id))
    return {r["id"]: {"attempts": r["attempts"], "solved": bool(r["solved"])} for r in rows}


# --- completion + XP ---------------------------------------------------------------------------

def _complete(db: sqlite3.Connection, user_id: int, lesson: dict[str, Any], seconds: int = 0) -> bool:
    """Insert lesson_progress (idempotent) and award XP. Returns True if newly completed."""
    if dbm.scalar(db, "SELECT 1 FROM lesson_progress WHERE user_id = ? AND lesson_id = ?", (user_id, lesson["id"])):
        return False
    seconds = max(0, min(int(seconds or 0), MAX_SECONDS))
    dbm.execute(db, "INSERT INTO lesson_progress (user_id, lesson_id, completed_at, time_spent_seconds) VALUES (?,?,?,?)",
                (user_id, lesson["id"], clock.now_iso(), seconds))
    xp = {"theory": gm.XP_RULES["theory_lesson"], "practice": gm.XP_RULES["practice_lesson"]}.get(lesson["lesson_type"], 0)
    gm.record(db, user_id, f"lesson_{lesson['lesson_type']}", xp, reward_key=f"lesson:{lesson['id']}", ref_id=lesson["id"])
    if lesson["lesson_type"] == "remedial" and lesson["assessment_id"]:
        total = dbm.scalar(db, "SELECT COUNT(*) FROM lessons WHERE assessment_id = ? AND lesson_type = 'remedial'", (lesson["assessment_id"],))
        done = dbm.scalar(db, """SELECT COUNT(*) FROM lesson_progress lp JOIN lessons l ON l.id = lp.lesson_id
                                 WHERE lp.user_id = ? AND l.assessment_id = ? AND l.lesson_type = 'remedial'""", (user_id, lesson["assessment_id"]))
        if total and total == done:
            gm.record(db, user_id, "remedial_complete", gm.XP_RULES["remedial_all"],
                      reward_key=f"remedial_all:{lesson['assessment_id']}", ref_id=lesson["assessment_id"])
    return True


def mark_reading_complete(db: sqlite3.Connection, user_id: int, lesson_id: int, seconds: int = 0) -> dict[str, Any]:
    lesson = owned_lesson(db, user_id, lesson_id)
    if lesson["lesson_type"] not in ("theory", "summary", "remedial"):
        raise bad_request("Exercise lessons are completed by answering their exercises.", "not_a_reading_lesson")
    if lesson["lesson_type"] == "remedial" and dbm.scalar(db, "SELECT COUNT(*) FROM exercises WHERE lesson_id = ?", (lesson_id,)):
        raise bad_request("This remedial lesson is completed by answering its exercises.", "not_a_reading_lesson")
    before = gm.snapshot(db, user_id)
    newly = _complete(db, user_id, lesson, seconds)
    return _after(db, user_id, lesson, before, newly)


def _after(db: sqlite3.Connection, user_id: int, lesson: dict[str, Any], before: dict[str, Any], newly: bool) -> dict[str, Any]:
    chapter = dbm.one(db, "SELECT subject_id FROM chapters WHERE id = ?", (lesson["chapter_id"],))
    refresh_chapter_statuses(db, user_id, chapter["subject_id"])
    events = gm.finalize(db, user_id, before)
    events["lesson_completed"] = newly
    events["lesson_id"] = lesson["id"]
    return events


def after_lesson_attempt(db: sqlite3.Connection, user_id: int, exercise: dict[str, Any], correct: bool, before: dict[str, Any]) -> dict[str, Any]:
    """Called after a lesson-context attempt: guided XP per exercise and completion of exercise lessons."""
    lesson = dbm.one(db, "SELECT * FROM lessons WHERE id = ?", (exercise["lesson_id"],)) if exercise.get("lesson_id") else None
    newly = False
    if lesson:
        if lesson["lesson_type"] == "guided" and correct:
            gm.record(db, user_id, "guided_exercise", gm.XP_RULES["guided_exercise"], reward_key=f"gex:{exercise['id']}", ref_id=exercise["id"])
        prog = exercise_progress(db, user_id, lesson["id"])
        if prog:
            if lesson["lesson_type"] == "guided":
                finished = all(p["solved"] for p in prog.values())
            elif lesson["lesson_type"] in ("practice", "remedial"):
                finished = all(p["attempts"] > 0 for p in prog.values())
            else:
                finished = False
            if finished:
                newly = _complete(db, user_id, lesson)
        return _after(db, user_id, lesson, before, newly)
    return gm.finalize(db, user_id, before)


# --- attempts ----------------------------------------------------------------------------------

def record_attempt(db: sqlite3.Connection, user_id: int, topic_id: int, exercise_id: int | None, context: str,
                   context_id: int | None, submitted: dict[str, Any], correct: bool, score: float, hints_used: int = 0,
                   revealed: bool = False, difficulty: str = "intermediate", duration: int = 0) -> int:
    attempt_id = dbm.execute(db, """INSERT INTO exercise_attempts (user_id, exercise_id, topic_id, context, context_id, submitted_answer,
                                    is_correct, score, hints_used, revealed, difficulty, duration_seconds, created_at)
                                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                             (user_id, exercise_id, topic_id, context, context_id, dbm.dumps(submitted), 1 if correct else 0,
                              max(0.0, min(1.0, score)), max(0, hints_used), 1 if revealed else 0, difficulty,
                              max(0, min(int(duration or 0), MAX_SECONDS)), clock.now_iso()))
    mastery.sync_schedule(db, user_id, topic_id)
    return attempt_id
