"""Subjects, chapters, topics, lessons, exercises and ad-hoc practice."""
from __future__ import annotations

import sqlite3
from typing import Any, Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field

from .. import db as dbm
from ..deps import current_user, get_db
from ..errors import bad_request, conflict, not_found
from ..services import assessments as zh
from ..services import exercises as ex
from ..services import gamification as gm
from ..services import content_builder, mastery, progress, tracks
from ..services.exercise_store import lesson_exercises

router = APIRouter(prefix="/api", tags=["learning"])


def resolve_subject(db: sqlite3.Connection, user_id: int, subject_id: int | None) -> dict[str, Any]:
    row = (dbm.one(db, "SELECT * FROM subjects WHERE id = ? AND user_id = ?", (subject_id, user_id)) if subject_id
           else dbm.one(db, "SELECT * FROM subjects WHERE user_id = ? ORDER BY id LIMIT 1", (user_id,)))
    if not row:
        raise not_found("Subject")
    return row


# --- subjects ------------------------------------------------------------------------------------

class SubjectIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=1000)


@router.get("/subjects")
def list_subjects(user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    rows = dbm.q(db, "SELECT * FROM subjects WHERE user_id = ? ORDER BY id", (user["id"],))
    for r in rows:
        r["chapter_count"] = dbm.scalar(db, "SELECT COUNT(*) FROM chapters WHERE subject_id = ?", (r["id"],))
    return {"subjects": rows}


@router.post("/subjects", status_code=201)
def create_subject(body: SubjectIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    from .. import clock
    if dbm.scalar(db, "SELECT 1 FROM subjects WHERE user_id = ? AND name = ?", (user["id"], body.name.strip())):
        raise conflict("You already have a subject with this name.")
    sid = dbm.execute(db, "INSERT INTO subjects (user_id, name, description, created_at) VALUES (?,?,?,?)",
                      (user["id"], body.name.strip(), body.description, clock.now_iso()))
    return {"subject": dbm.one(db, "SELECT * FROM subjects WHERE id = ?", (sid,))}


# --- learning path -----------------------------------------------------------------------------------

def _chapter_card(db: sqlite3.Connection, user_id: int, c: dict[str, Any]) -> dict[str, Any]:
    p = progress.chapter_progress(db, user_id, c["id"])
    st = zh.state(db, user_id, c["id"])
    topics = mastery.chapter_table(db, user_id, c["id"])
    rated = [t for t in topics if t["attempts"]]
    week = dbm.one(db, "SELECT week_number, title FROM weeks WHERE id = ?", (c["week_id"],)) if c["week_id"] else None
    return {"id": c["id"], "title": c["title"], "description": c["description"], "order_index": c["order_index"], "status": c["status"],
            "track": c["track"], "week_id": c["week_id"], "week_number": week["week_number"] if week else None,
            "week_title": week["title"] if week else "",
            "completion_date": c["completion_date"], "document_id": c["document_id"], "progress": p, "topic_count": len(topics),
            "zh": {"eligible": st["eligible"], "attempts": st["attempt_count"], "best_score": st["best_score"], "last_score": st["last_score"],
                   "passed": st["passed"], "reasons": st["reasons"], "in_progress_id": st["in_progress_id"]},
            "mastery": round(sum(t["mastery"] for t in rated) / len(rated), 3) if rated else None,
            "weak_topics": sum(1 for t in topics if t["is_weak"])}


@router.get("/path")
def learning_path(subject_id: int | None = None, track: str | None = None, user: dict = Depends(current_user),
                  db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    """Chapters in learning order. Without `track`, the Foundation chapters come first, then the Current Semester ones."""
    subject = resolve_subject(db, user["id"], subject_id)
    if track:
        tracks.check_track(track)
    progress.refresh_chapter_statuses(db, user["id"], subject["id"])
    chapters = [c for t in ([track] if track else tracks.TRACKS) for c in tracks.ordered_chapters(db, subject["id"], t)]
    weeks = [w for w in tracks.list_weeks(db, subject["id"]) if not track or w["track"] == track]
    return {"subject": subject, "chapters": [_chapter_card(db, user["id"], c) for c in chapters], "weeks": weeks}


class ChapterPatch(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)


@router.get("/chapters/{chapter_id}")
def chapter_detail(chapter_id: int, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    c = progress.owned_chapter(db, user["id"], chapter_id)
    card = _chapter_card(db, user["id"], c)
    lessons = progress.chapter_lessons(db, user["id"], chapter_id)
    return {**card, "lessons": lessons, "topics": mastery.chapter_table(db, user["id"], chapter_id),
            "zh_state": zh.state(db, user["id"], chapter_id)}


@router.patch("/chapters/{chapter_id}")
def edit_chapter(chapter_id: int, body: ChapterPatch, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    progress.owned_chapter(db, user["id"], chapter_id)
    if body.title is not None:
        db.execute("UPDATE chapters SET title = ? WHERE id = ?", (body.title.strip(), chapter_id))
    if body.description is not None:
        db.execute("UPDATE chapters SET description = ? WHERE id = ?", (body.description, chapter_id))
    return {"chapter": dbm.one(db, "SELECT id, title, description FROM chapters WHERE id = ?", (chapter_id,))}


class ReorderIn(BaseModel):
    order: list[int] = Field(min_length=1)


@router.post("/subjects/{subject_id}/chapters/reorder")
def reorder_chapters(subject_id: int, body: ReorderIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    subject = resolve_subject(db, user["id"], subject_id)
    existing = [r["id"] for r in dbm.q(db, "SELECT id FROM chapters WHERE subject_id = ?", (subject["id"],))]
    if sorted(existing) != sorted(body.order):
        raise bad_request("The order must list every chapter of the subject exactly once.", "invalid_order")
    progress.renumber_chapters(db, subject["id"], body.order)
    progress.refresh_chapter_statuses(db, user["id"], subject["id"])
    return learning_path(subject["id"], None, user, db)


class TopicPatch(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)


@router.patch("/topics/{topic_id}")
def edit_topic(topic_id: int, body: TopicPatch, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    progress.owned_topic(db, user["id"], topic_id)
    if body.title is not None:
        db.execute("UPDATE topics SET title = ? WHERE id = ?", (body.title.strip(), topic_id))
    if body.description is not None:
        db.execute("UPDATE topics SET description = ? WHERE id = ?", (body.description, topic_id))
    return {"topic": dbm.one(db, "SELECT id, title, description FROM topics WHERE id = ?", (topic_id,))}


# --- lessons ------------------------------------------------------------------------------------------

def _hydrate_sections(db: sqlite3.Connection, content: dict[str, Any]) -> None:
    """Flags can change after a lesson was generated (student marks a passage), so refresh them at read time."""
    for s in content.get("sections", []):
        ref = s.get("source_reference") if s.get("kind") == "source" else None
        if ref and ref.get("block_id"):
            row = dbm.one(db, "SELECT flagged, flag_reason FROM source_blocks WHERE id = ?", (ref["block_id"],))
            if row:
                s["flagged"], s["flag_reason"] = bool(row["flagged"]), row["flag_reason"]


@router.get("/lessons/{lesson_id}")
def get_lesson(lesson_id: int, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    lesson = progress.owned_lesson(db, user["id"], lesson_id)
    chapter = progress.owned_chapter(db, user["id"], lesson["chapter_id"])
    if chapter["status"] == "locked":
        raise conflict("This chapter is locked: pass the previous chapter's Mini ZH first.", "chapter_locked")
    if lesson["lesson_type"] == "practice" and not dbm.scalar(db, "SELECT COUNT(*) FROM exercises WHERE lesson_id = ?", (lesson_id,)):
        content_builder.fill_practice_lesson(db, user["id"], lesson)  # emptied lessons are rebuilt by the code generators on open
    content = dbm.loads(lesson["content"], {})
    _hydrate_sections(db, content)
    prog = progress.exercise_progress(db, user["id"], lesson_id)
    exercises = []
    for q in lesson_exercises(db, lesson_id):
        v = ex.view(q, q["id"])
        v["progress"] = prog.get(q["id"], {"attempts": 0, "solved": False})
        exercises.append(v)
    siblings = dbm.q(db, "SELECT id, title, lesson_type FROM lessons WHERE chapter_id = ? ORDER BY order_index, id", (lesson["chapter_id"],))
    ids = [s["id"] for s in siblings]
    pos = ids.index(lesson_id)
    done = progress.completed_lesson_ids(db, user["id"], lesson["chapter_id"])
    return {"id": lesson["id"], "chapter_id": lesson["chapter_id"], "chapter_title": chapter["title"], "topic_id": lesson["topic_id"],
            "title": lesson["title"], "lesson_type": lesson["lesson_type"], "difficulty": lesson["difficulty"],
            "estimated_duration": lesson["estimated_duration"], "content": content, "exercises": exercises,
            "completed": lesson_id in done, "position": pos + 1, "total": len(ids),
            "prev_id": ids[pos - 1] if pos > 0 else None, "next_id": ids[pos + 1] if pos + 1 < len(ids) else None,
            "completes_by": "reading" if lesson["lesson_type"] in ("theory", "summary") or (lesson["lesson_type"] == "remedial" and not exercises)
                            else "exercises"}


@router.post("/lessons/{lesson_id}/regenerate")
def regenerate_lesson(lesson_id: int, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    """Replace the exercises of an Independent practice lesson by a fresh, different set."""
    lesson = progress.owned_lesson(db, user["id"], lesson_id)
    if lesson["lesson_type"] != "practice":
        raise bad_request("Only independent practice lessons can be regenerated.", "not_a_practice_lesson")
    if dbm.scalar(db, "SELECT status FROM chapters WHERE id = ?", (lesson["chapter_id"],)) == "locked":
        raise conflict("This chapter is locked.", "chapter_locked")
    content_builder.regenerate_practice_lesson(db, user["id"], lesson)
    return get_lesson(lesson_id, user, db)


class CompleteIn(BaseModel):
    seconds: int = Field(default=0, ge=0, le=86400)


@router.post("/lessons/{lesson_id}/complete")
def complete_lesson(lesson_id: int, body: CompleteIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    lesson = progress.owned_lesson(db, user["id"], lesson_id)
    if dbm.scalar(db, "SELECT status FROM chapters WHERE id = ?", (lesson["chapter_id"],)) == "locked":
        raise conflict("This chapter is locked.", "chapter_locked")
    return {"events": progress.mark_reading_complete(db, user["id"], lesson_id, body.seconds)}


# --- exercises -----------------------------------------------------------------------------------------

class AttemptIn(BaseModel):
    submission: dict[str, Any]
    hints_used: int = Field(default=0, ge=0, le=20)
    duration_seconds: int = Field(default=0, ge=0, le=86400)


class StepIn(BaseModel):
    index: int = Field(ge=0, le=50)
    submission: dict[str, Any]


class RevealIn(BaseModel):
    hints_used: int = Field(default=0, ge=0, le=20)


@router.post("/exercises/{exercise_id}/attempt")
def attempt(exercise_id: int, body: AttemptIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return ex.submit(db, user["id"], exercise_id, body.submission, body.hints_used, body.duration_seconds)


@router.post("/exercises/{exercise_id}/step-check")
def step_check(exercise_id: int, body: StepIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return ex.check_step(db, user["id"], exercise_id, body.index, body.submission)


@router.get("/exercises/{exercise_id}/hint")
def get_hint(exercise_id: int, n: int = Query(0, ge=0, le=20), step: int | None = Query(None, ge=0, le=50),
             user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return ex.hint(db, user["id"], exercise_id, n, step)


@router.post("/exercises/{exercise_id}/reveal")
def reveal_solution(exercise_id: int, body: RevealIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return ex.reveal(db, user["id"], exercise_id, body.hints_used)


# --- practice --------------------------------------------------------------------------------------------

class PracticeIn(BaseModel):
    mode: Literal["weak", "chapter", "topic", "mixed"] = "mixed"
    chapter_id: int | None = None
    topic_id: int | None = None
    difficulty: Literal["beginner", "intermediate", "advanced"] = "intermediate"
    count: int = Field(default=6, ge=1, le=12)


@router.post("/practice/sets")
def practice_set(body: PracticeIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    if body.mode == "chapter" and not body.chapter_id or body.mode == "topic" and not body.topic_id:
        raise bad_request("Choose a chapter or topic.")
    return ex.build_practice_set(db, user["id"], chapter_id=body.chapter_id if body.mode == "chapter" else None,
                                 topic_ids=[body.topic_id] if body.mode == "topic" and body.topic_id else None,
                                 weak=body.mode == "weak", difficulty=body.difficulty, count=body.count)


@router.get("/practice/options")
def practice_options(track: str | None = None, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    if track:
        tracks.check_track(track)
    chapters = dbm.q(db, f"""SELECT c.id, c.title, c.status, c.track, w.week_number AS week_number FROM {tracks.CHAPTER_FROM}
                             JOIN subjects s ON s.id = c.subject_id WHERE s.user_id = ? AND c.status != 'locked'
                             {'AND c.track = ?' if track else ''} ORDER BY c.track DESC, {tracks.CHAPTER_ORDER}""",
                     (user["id"], track) if track else (user["id"],))
    for c in chapters:
        c["topics"] = dbm.q(db, "SELECT id, title FROM topics WHERE chapter_id = ? ORDER BY order_index", (c["id"],))
    return {"chapters": chapters, "weak_topics": [{"topic_id": t["topic_id"], "title": t["title"], "chapter_title": t["chapter_title"],
                                                  "track": t["track"], "week_number": t["week_number"],
                                                  "mastery": t["mastery"], "label": t["label"],
                                                  "lesson": mastery.explanation_for(db, t["topic_id"])}
                                                 for t in mastery.weak_topics(db, user["id"], None, 10, track)]}
