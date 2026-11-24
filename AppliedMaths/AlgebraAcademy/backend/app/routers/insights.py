"""Dashboard, statistics, gamification, mastery and settings."""
from __future__ import annotations

import sqlite3
from typing import Any, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from .. import db as dbm
from ..deps import current_user, get_db, user_public
from ..services import analytics, gamification as gm, mastery, progress, tracks
from .content import resolve_subject

router = APIRouter(prefix="/api", tags=["insights"])


@router.get("/dashboard")
def dashboard(subject_id: int | None = None, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    subject = resolve_subject(db, user["id"], subject_id)
    progress.refresh_chapter_statuses(db, user["id"], subject["id"])
    return analytics.dashboard(db, user["id"], subject["id"])


@router.get("/stats")
def stats(subject_id: int | None = None, days: int = 30, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return analytics.statistics(db, user["id"], subject_id, max(7, min(days, 120)))


@router.get("/gamification")
def gamification(user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return gm.overview(db, user["id"])


@router.get("/mastery")
def mastery_table(track: str | None = None, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    if track:
        tracks.check_track(track)
    topics = mastery.all_topic_stats(db, user["id"], None, track)
    return {"topics": [{k: t[k] for k in ("topic_id", "title", "chapter_id", "chapter_title", "track", "week_number", "attempts", "accuracy",
                                           "mastery", "label", "confidence", "is_weak")} for t in topics]}


class SettingsIn(BaseModel):
    theme: Literal["light", "dark", "system"] | None = None
    daily_goal: int | None = Field(default=None, ge=1, le=20)
    utc_offset_minutes: int | None = Field(default=None, ge=-840, le=840)
    current_share: int | None = Field(default=None, ge=0, le=100)          # % of the day for the Current Semester Track
    daily_minutes: int | None = Field(default=None, ge=10, le=480)         # total study time per day
    foundation_until_week: int | None = Field(default=None, ge=1, le=tracks.MAX_WEEK - 1)


def _settings_view(prefs: dict[str, Any]) -> dict[str, Any]:
    return {"theme": prefs.get("theme", "system"), "daily_goal": prefs.get("daily_goal", 6),
            "utc_offset_minutes": prefs.get("utc_offset_minutes", 0), "current_share": prefs.get("current_share", 60),
            "daily_minutes": prefs.get("daily_minutes", 60),
            "foundation_until_week": prefs.get("foundation_until_week", tracks.DEFAULT_FOUNDATION_LAST_WEEK)}


@router.get("/settings")
def get_settings_(user: dict = Depends(current_user)) -> dict[str, Any]:
    return {"user": user_public(user), "settings": _settings_view(user["preferences"])}


@router.patch("/settings")
def patch_settings(body: SettingsIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    prefs = {**user["preferences"], **{k: v for k, v in body.model_dump().items() if v is not None}}
    db.execute("UPDATE users SET preferences = ? WHERE id = ?", (dbm.dumps(prefs), user["id"]))
    return {"settings": _settings_view(prefs)}
