"""Exercise interaction: submitting answers, step checks, hints, solution reveal, and ad-hoc practice sets."""
from __future__ import annotations

import random
import sqlite3
from typing import Any

from .. import db as dbm
from ..errors import bad_request, not_found, unprocessable
from . import gamification as gm
from . import mastery, progress
from .content_builder import practice_questions
from .exercise_store import insert_exercise, load_exercise, row_to_question
from .mathcheck import MathParseError
from .questions import Grade, NeedsClarification, answer_display, grade, grade_step, public_view


def _grade(q: dict[str, Any], submission: dict[str, Any]) -> Grade:
    try:
        return grade(q, submission)
    except NeedsClarification as exc:
        raise unprocessable(str(exc), "needs_clarification") from exc
    except MathParseError as exc:
        raise unprocessable(str(exc), "unreadable_math") from exc


def solution_payload(q: dict[str, Any]) -> dict[str, Any]:
    return {"explanation": q.get("explanation", ""), "answer": answer_display(q), "source_reference": q.get("source_reference")}


def view(q: dict[str, Any], exercise_id: int | None = None) -> dict[str, Any]:
    v = public_view(q)
    if exercise_id is not None:
        v["id"] = exercise_id
    v["topic_id"] = q.get("topic_id")
    return v


def _guard_purpose(row: dict[str, Any], allowed: tuple[str, ...]) -> None:
    purpose = dbm.loads(row["meta"], {}).get("purpose", "lesson" if row["lesson_id"] else "practice")
    if purpose not in allowed:
        raise bad_request("This exercise belongs to a daily review and must be answered there.", "wrong_context")


def submit(db: sqlite3.Connection, user_id: int, exercise_id: int, submission: dict[str, Any], hints_used: int = 0,
           duration: int = 0) -> dict[str, Any]:
    row, q = load_exercise(db, user_id, exercise_id)
    _guard_purpose(row, ("lesson", "practice"))
    g = _grade(q, submission)  # unreadable input is *not* recorded as an attempt
    before = gm.snapshot(db, user_id)
    context = "lesson" if row["lesson_id"] else "practice"
    progress.record_attempt(db, user_id, row["topic_id"], exercise_id, context, row["lesson_id"], submission, g.correct, g.score,
                            hints_used, False, q["difficulty"], duration)
    gm.record(db, user_id, "exercise_attempt", 0, ref_id=exercise_id, duration_seconds=min(duration or 0, 3600),
              meaningful=g.correct or g.score > 0)
    if row["lesson_id"]:
        events = progress.after_lesson_attempt(db, user_id, {"id": exercise_id, "lesson_id": row["lesson_id"]}, g.correct, before)
    else:
        events = gm.finalize(db, user_id, before)
    out = {"result": g.as_dict(), "events": events, "mastery": mastery.topic_stats(db, user_id, row["topic_id"])}
    if not g.correct or q["type"] == "proof":
        out["solution"] = solution_payload(q)
    else:
        out["solution"] = {"explanation": q.get("explanation", ""), "answer": None, "source_reference": q.get("source_reference")}
    return out


def check_step(db: sqlite3.Connection, user_id: int, exercise_id: int, index: int, submission: dict[str, Any]) -> dict[str, Any]:
    """Immediate feedback for one stage of a guided exercise. Not recorded: the final submission is."""
    row, q = load_exercise(db, user_id, exercise_id)
    if q["type"] != "multi_step":
        raise bad_request("This exercise has no steps.")
    try:
        g = grade_step(q, index, submission)
    except NeedsClarification as exc:
        raise unprocessable(str(exc), "needs_clarification") from exc
    except MathParseError as exc:
        raise unprocessable(str(exc), "unreadable_math") from exc
    step = q["steps"][index]
    out: dict[str, Any] = {"result": g.as_dict()}
    out["explanation"] = step.get("explanation", "") if g.correct else ""
    return out


def hint(db: sqlite3.Connection, user_id: int, exercise_id: int, n: int, step: int | None = None) -> dict[str, Any]:
    _, q = load_exercise(db, user_id, exercise_id)
    source = q["steps"][step] if step is not None and q["type"] == "multi_step" and 0 <= step < len(q["steps"]) else q
    hints = source.get("hints") or q.get("hints") or []
    if not hints:
        return {"hint": "No hint is available for this question. Reread the related theory lesson.", "index": 0, "total": 0}
    i = max(0, min(n, len(hints) - 1))
    return {"hint": hints[i], "index": i, "total": len(hints)}


def reveal(db: sqlite3.Connection, user_id: int, exercise_id: int, hints_used: int = 0) -> dict[str, Any]:
    """Show the full solution. Counts as an unsuccessful attempt (honest mastery tracking)."""
    row, q = load_exercise(db, user_id, exercise_id)
    _guard_purpose(row, ("lesson", "practice"))
    before = gm.snapshot(db, user_id)
    context = "lesson" if row["lesson_id"] else "practice"
    progress.record_attempt(db, user_id, row["topic_id"], exercise_id, context, row["lesson_id"], {"revealed": True}, False, 0.0,
                            hints_used, True, q["difficulty"])
    events = progress.after_lesson_attempt(db, user_id, {"id": exercise_id, "lesson_id": row["lesson_id"]}, False, before) \
        if row["lesson_id"] else gm.finalize(db, user_id, before)
    return {"solution": solution_payload(q), "events": events}


# --- ad-hoc practice sets (Practice page) --------------------------------------------------------

def build_practice_set(db: sqlite3.Connection, user_id: int, *, chapter_id: int | None = None,
                       topic_ids: list[int] | None = None, weak: bool = False, difficulty: str = "intermediate", count: int = 6,
                       subject_id: int | None = None) -> dict[str, Any]:
    """Practice sets are generated by code (SymPy-verified templates) from the topics of the chosen scope."""
    if difficulty not in ("beginner", "intermediate", "advanced"):
        raise bad_request("Unknown difficulty.")
    topics: list[dict[str, Any]] = []
    if topic_ids:
        topics = [progress.owned_topic(db, user_id, t) for t in topic_ids]
    elif chapter_id:
        ch = progress.owned_chapter(db, user_id, chapter_id)
        if ch["status"] == "locked":
            raise bad_request("This chapter is still locked.", "chapter_locked")
        topics = dbm.q(db, "SELECT * FROM topics WHERE chapter_id = ? ORDER BY order_index", (chapter_id,))
    elif weak:
        ids = [t["topic_id"] for t in mastery.weak_topics(db, user_id, subject_id)]
        topics = [progress.owned_topic(db, user_id, i) for i in ids]
        if not topics:
            raise bad_request("No weak topics detected yet. Answer more exercises or choose a chapter.", "no_weak_topics")
    else:
        rows = dbm.q(db, """SELECT t.* FROM topics t JOIN chapters c ON c.id = t.chapter_id JOIN subjects s ON s.id = c.subject_id
                            WHERE s.user_id = ? AND c.status != 'locked' ORDER BY c.order_index, t.order_index""", (user_id,))
        topics = rows
    if not topics:
        raise bad_request("There are no topics to practise yet. Import lecture material first.", "no_topics")
    qs = practice_questions(db, topics, difficulty, max(1, min(count, 12)), random.SystemRandom().randrange(1, 10 ** 9))
    out = []
    for q in qs:
        q["meta"] = {**q.get("meta", {}), "purpose": "practice"}
        eid = insert_exercise(db, user_id, q["topic_id"], q, None, 0)
        out.append(view(q, eid))
    if not out:
        raise bad_request("No exercises could be generated for the selection.", "no_exercises")
    return {"exercises": out, "difficulty": difficulty}
