"""Dual learning path endpoints: tracks, weeks, the daily planner, concept mastery and per-track statistics."""
from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends

from ..deps import current_user, get_db
from ..errors import not_found
from ..services import concepts, planner, progress, track_stats, tracks
from .content import resolve_subject

router = APIRouter(prefix="/api", tags=["tracks"])


@router.get("/tracks")
def track_overviews(user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    """Both tracks side by side. Their completion percentages are independent and never merged."""
    subject = resolve_subject(db, user["id"], None)
    progress.refresh_chapter_statuses(db, user["id"], subject["id"])
    ov = {t: track_stats.track_overview(db, user["id"], t) for t in tracks.TRACKS}
    return {"tracks": ov, "combined": track_stats.combined(db, user["id"], ov)}


@router.get("/tracks/{track}")
def track_detail(track: str, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    tracks.check_track(track)
    subject = resolve_subject(db, user["id"], None)
    progress.refresh_chapter_statuses(db, user["id"], subject["id"])
    return track_stats.track_overview(db, user["id"], track)


@router.get("/weeks")
def weeks(subject_id: int | None = None, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    subject = resolve_subject(db, user["id"], subject_id)
    return {"weeks": tracks.list_weeks(db, subject["id"]), "foundation_last_week": tracks.foundation_last_week(db, user["id"])}


@router.get("/weeks/suggest")
def suggest_week(track: str = "current", subject_id: int | None = None, user: dict = Depends(current_user),
                 db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    """The next university week for the import dialog (Current Semester: the week after the latest one)."""
    subject = resolve_subject(db, user["id"], subject_id)
    return tracks.suggest_week(db, user["id"], subject["id"], track)


@router.get("/planner/today")
def planner_today(user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    subject = resolve_subject(db, user["id"], None)
    progress.refresh_chapter_statuses(db, user["id"], subject["id"])
    return planner.today_plan(db, user["id"])


@router.get("/stats/tracks")
def track_statistics(user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    """Separate statistics for the Foundation and the Current Semester track, plus an optional combined overview."""
    subject = resolve_subject(db, user["id"], None)
    progress.refresh_chapter_statuses(db, user["id"], subject["id"])
    per_track = {t: track_stats.track_statistics(db, user["id"], t) for t in tracks.TRACKS}
    return {"tracks": per_track, "combined": track_stats.combined(db, user["id"], per_track)}


# --- concept mastery layer ----------------------------------------------------------------------------

@router.get("/concepts")
def concept_overview(user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return {"concepts": concepts.overview(db, user["id"]), "alerts": concepts.dependency_alerts(db, user["id"])}


@router.get("/concepts/alerts")
def concept_alerts(user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return concepts.dependency_alerts(db, user["id"])


@router.get("/concepts/{concept_id}")
def concept_detail(concept_id: str, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    out = concepts.detail(db, user["id"], concept_id)
    if not out:
        raise not_found("Concept")
    return out
