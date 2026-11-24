"""Learning tracks and university weeks.

Two independent tracks share one learning engine:

* ``foundation``  – catch-up on the weeks that were already taught (default: weeks 1-6).
* ``current``     – the ongoing semester (default: week 7 onwards, new weeks are created dynamically).

A chapter belongs to one track and (optionally) to one university week. Chapter unlocking is linear *within a track*
(ordered by week, then by import order), so falling behind in one track never locks anything in the other.
Week numbers are unique per subject: a university week belongs to exactly one track.
"""
from __future__ import annotations

import sqlite3
from typing import Any

from .. import clock
from .. import db as dbm
from ..errors import bad_request, conflict, not_found

FOUNDATION = "foundation"
CURRENT = "current"
TRACKS = (FOUNDATION, CURRENT)
TRACK_LABELS = {FOUNDATION: "Foundation Track", CURRENT: "Current Semester Track"}
TRACK_PURPOSE = {FOUNDATION: "Catch up and consolidate foundational knowledge.",
                 CURRENT: "Stay up to date with university lectures."}
DEFAULT_FOUNDATION_LAST_WEEK = 6
MAX_WEEK = 60

CHAPTER_FROM = "chapters c LEFT JOIN weeks w ON w.id = c.week_id"
CHAPTER_ORDER = "COALESCE(w.week_number, 0), c.order_index, c.id"


def check_track(track: str | None) -> str:
    if track not in TRACKS:
        raise bad_request("Unknown learning track. Use “foundation” or “current”.", "unknown_track")
    return track  # type: ignore[return-value]


def week_label(week_number: int | None) -> str:
    return f"Week {week_number}" if week_number else "Unassigned week"


def foundation_last_week(db: sqlite3.Connection, user_id: int) -> int:
    row = dbm.one(db, "SELECT preferences FROM users WHERE id = ?", (user_id,))
    prefs = dbm.loads(row["preferences"], {}) if row else {}
    try:
        return max(1, min(MAX_WEEK - 1, int(prefs.get("foundation_until_week", DEFAULT_FOUNDATION_LAST_WEEK))))
    except (TypeError, ValueError):
        return DEFAULT_FOUNDATION_LAST_WEEK


# --- chapters ----------------------------------------------------------------------------------------

def ordered_chapters(db: sqlite3.Connection, subject_id: int, track: str | None = None) -> list[dict[str, Any]]:
    """Chapters of a subject in learning order: by week, then import order. `week_number` is None when unassigned."""
    sql = f"""SELECT c.*, w.week_number AS week_number, w.title AS week_title FROM {CHAPTER_FROM} WHERE c.subject_id = ?"""
    params: list[Any] = [subject_id]
    if track:
        sql += " AND c.track = ?"
        params.append(track)
    return dbm.q(db, sql + f" ORDER BY {CHAPTER_ORDER}", params)


def next_open_chapter(db: sqlite3.Connection, subject_id: int, track: str) -> dict[str, Any] | None:
    return next((c for c in ordered_chapters(db, subject_id, track) if c["status"] != "completed"), None)


def frontier_chapter(db: sqlite3.Connection, user_id: int, track: str) -> dict[str, Any] | None:
    """The first studyable (available / in progress) chapter of `track`, in learning order."""
    return dbm.one(db, f"""SELECT c.*, w.week_number AS week_number FROM {CHAPTER_FROM} JOIN subjects s ON s.id = c.subject_id
                           WHERE s.user_id = ? AND c.track = ? AND c.status IN ('available','in_progress')
                           ORDER BY {CHAPTER_ORDER} LIMIT 1""", (user_id, track))


# --- weeks -------------------------------------------------------------------------------------------

def list_weeks(db: sqlite3.Connection, subject_id: int) -> list[dict[str, Any]]:
    weeks = dbm.q(db, "SELECT * FROM weeks WHERE subject_id = ? ORDER BY week_number", (subject_id,))
    for w in weeks:
        w["label"] = week_label(w["week_number"])
        w["chapter_count"] = int(dbm.scalar(db, "SELECT COUNT(*) FROM chapters WHERE week_id = ?", (w["id"],)))
        w["document_count"] = int(dbm.scalar(db, "SELECT COUNT(*) FROM documents WHERE week_id = ?", (w["id"],)))
    return weeks


def get_or_create_week(db: sqlite3.Connection, subject_id: int, track: str, week_number: int, title: str | None = None) -> dict[str, Any]:
    """Return the week with this number, creating it in `track` when new. Never changes an existing week."""
    check_track(track)
    if not 1 <= week_number <= MAX_WEEK:
        raise bad_request(f"The week number must be between 1 and {MAX_WEEK}.", "invalid_week")
    row = dbm.one(db, "SELECT * FROM weeks WHERE subject_id = ? AND week_number = ?", (subject_id, week_number))
    if row:
        if row["track"] != track:
            raise conflict(f"Week {week_number} already belongs to the {TRACK_LABELS[row['track']]}. "
                           f"Add the material to that track or choose another week.", "week_track_conflict")
        return row
    wid = dbm.execute(db, "INSERT INTO weeks (subject_id, track, week_number, title, created_at) VALUES (?,?,?,?,?)",
                      (subject_id, track, week_number, (title or "").strip()[:120], clock.now_iso()))
    return dbm.one(db, "SELECT * FROM weeks WHERE id = ?", (wid,))  # type: ignore[return-value]


def prune_empty_weeks(db: sqlite3.Connection, subject_id: int) -> None:
    db.execute("""DELETE FROM weeks WHERE subject_id = ? AND NOT EXISTS (SELECT 1 FROM chapters c WHERE c.week_id = weeks.id)
                  AND NOT EXISTS (SELECT 1 FROM documents d WHERE d.week_id = weeks.id)""", (subject_id,))


def suggest_week(db: sqlite3.Connection, user_id: int, subject_id: int, track: str) -> dict[str, Any]:
    """The next university week that makes sense for `track` (for the import dialog)."""
    check_track(track)
    used = {w["week_number"]: w for w in dbm.q(db, "SELECT * FROM weeks WHERE subject_id = ?", (subject_id,))}
    last = foundation_last_week(db, user_id)
    if track == CURRENT:
        mine = [n for n, w in used.items() if w["track"] == CURRENT]
        n = (max(mine) + 1) if mine else last + 1
        while n in used and used[n]["track"] != CURRENT:
            n += 1
        reason = (f"The next week after Week {max(mine)}." if mine else f"The first week after the Foundation weeks (1–{last}).")
    else:
        free = next((i for i in range(1, last + 1) if i not in used), None)
        if free is not None:
            n, reason = free, f"The first Foundation week without material (weeks 1–{last})."
        else:
            n = max([k for k, w in used.items() if w["track"] == FOUNDATION] or [last])
            reason = f"Weeks 1–{last} all have material; a further document would be added to Week {n}."
    n = max(1, min(MAX_WEEK, n))
    existing = used.get(n)
    return {"track": track, "week_number": n, "exists": bool(existing), "title": existing["title"] if existing else "", "reason": reason,
            "foundation_last_week": last}


def assign_document(db: sqlite3.Connection, user_id: int, document_id: int, track: str, week_number: int | None,
                    title: str | None = None) -> dict[str, Any]:
    """Move a document and its chapters to another track/week. Chapter progress is keyed by chapter and stays untouched."""
    from . import progress  # local import: progress imports this module
    doc = dbm.one(db, "SELECT * FROM documents WHERE id = ? AND user_id = ?", (document_id, user_id))
    if not doc:
        raise not_found("Document")
    check_track(track)
    week_id = get_or_create_week(db, doc["subject_id"], track, week_number, title)["id"] if week_number else None
    db.execute("UPDATE documents SET track = ?, week_id = ? WHERE id = ?", (track, week_id, document_id))
    db.execute("UPDATE chapters SET track = ?, week_id = ? WHERE document_id = ?", (track, week_id, document_id))
    prune_empty_weeks(db, doc["subject_id"])
    progress.refresh_chapter_statuses(db, user_id, doc["subject_id"])
    return {"document_id": document_id, "track": track, "week_id": week_id, "week_number": week_number}
