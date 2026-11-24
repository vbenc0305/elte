"""Mini ZH assessments and the daily review."""
from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field

from ..deps import current_user, get_db
from ..services import assessments as zh
from ..services import progress, review, tracks
from ..services import exercises as ex

router = APIRouter(prefix="/api", tags=["assessments", "review"])


# --- assessments ---------------------------------------------------------------------------------

@router.get("/assessments")
def assessments_overview(subject_id: int | None = None, track: str | None = None, user: dict = Depends(current_user),
                         db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    if track:
        tracks.check_track(track)
    return {"chapters": zh.overview(db, user["id"], subject_id, track)}


@router.get("/assessments/history")
def assessments_history(chapter_id: int | None = None, track: str | None = None, user: dict = Depends(current_user),
                        db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    if track:
        tracks.check_track(track)
    return {"attempts": zh.history(db, user["id"], chapter_id, track)}


@router.get("/chapters/{chapter_id}/assessment")
def assessment_state(chapter_id: int, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return {"state": zh.state(db, user["id"], chapter_id), "history": zh.history(db, user["id"], chapter_id)}


@router.post("/chapters/{chapter_id}/assessment/start")
def start_assessment(chapter_id: int, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    progress.owned_chapter(db, user["id"], chapter_id)
    return {"assessment": zh.start(db, user["id"], chapter_id)}


@router.get("/assessments/{assessment_id}")
def get_assessment(assessment_id: int, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return {"assessment": zh.get_public(db, user["id"], assessment_id)}


class AnswersIn(BaseModel):
    answers: dict[str, dict[str, Any]]


@router.put("/assessments/{assessment_id}/answers")
def save_answers(assessment_id: int, body: AnswersIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, bool]:
    zh.save_answers(db, user["id"], assessment_id, body.answers)
    return {"ok": True}


class CheckIn(BaseModel):
    index: int = Field(ge=0, le=100)
    submission: dict[str, Any]


@router.post("/assessments/{assessment_id}/check")
def check_answer(assessment_id: int, body: CheckIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return zh.check_readable(db, user["id"], assessment_id, body.index, body.submission)


class SubmitIn(BaseModel):
    answers: dict[str, dict[str, Any]] = Field(default_factory=dict)
    force: bool = False
    duration_seconds: int = Field(default=0, ge=0, le=86400)


@router.post("/assessments/{assessment_id}/submit")
def submit_assessment(assessment_id: int, body: SubmitIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return zh.submit(db, user["id"], assessment_id, body.answers, body.force, body.duration_seconds)


# --- review -----------------------------------------------------------------------------------------

@router.get("/review/today")
def review_today(user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return review.get_plan(db, user["id"])


class ReviewAnswerIn(BaseModel):
    submission: dict[str, Any]
    hints_used: int = Field(default=0, ge=0, le=20)
    duration_seconds: int = Field(default=0, ge=0, le=86400)


@router.post("/review/items/{item_id}/answer")
def review_answer(item_id: int, body: ReviewAnswerIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return review.answer_item(db, user["id"], item_id, body.submission, body.hints_used, body.duration_seconds)


@router.get("/review/items/{item_id}/hint")
def review_hint(item_id: int, n: int = Query(0, ge=0, le=20), user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    from .. import db as dbm
    from ..errors import not_found
    item = dbm.one(db, "SELECT exercise_id FROM review_items WHERE id = ? AND user_id = ?", (item_id, user["id"]))
    if not item:
        raise not_found("Review item")
    return ex.hint(db, user["id"], item["exercise_id"], n)
