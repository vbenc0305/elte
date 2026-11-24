"""Per-track overview and statistics for the dual learning path system.

Everything here is computed per learning track (Foundation / Current Semester). Percentages of the two tracks are never
merged: the combined overview shows them side by side. The learning engine (lessons, Mini ZH, SRS, mastery) is shared,
only the *selection* of chapters differs.
"""
from __future__ import annotations

import sqlite3
from typing import Any

from .. import db as dbm
from . import assessments as zh
from . import concepts, mastery, progress, tracks
from . import gamification as gm

ZH_MINUTES = 15            # rough duration of one Mini ZH, used for workload estimates
UPCOMING_LESSONS = 5


def track_chapters(db: sqlite3.Connection, user_id: int, track: str) -> list[dict[str, Any]]:
    return dbm.q(db, f"""SELECT c.*, w.week_number AS week_number, w.title AS week_title FROM {tracks.CHAPTER_FROM}
                         JOIN subjects s ON s.id = c.subject_id WHERE s.user_id = ? AND c.track = ?
                         ORDER BY {tracks.CHAPTER_ORDER}""", (user_id, track))


def next_action(db: sqlite3.Connection, user_id: int, chapter: dict[str, Any], p: dict[str, Any], zst: dict[str, Any]) -> dict[str, Any] | None:
    """What to do next in a chapter: resume the Mini ZH, finish remedial lessons, continue the lessons, or take the Mini ZH."""
    rem = zst["remedial"]
    wk = f"{tracks.week_label(chapter.get('week_number'))} · " if chapter.get("week_number") else ""
    if zst["in_progress_id"]:
        return {"kind": "assessment", "label": "Resume your Mini ZH", "path": f"/assessments/{zst['in_progress_id']}",
                "detail": f"{wk}{chapter['title']}"}
    if rem and rem["done"] < rem["total"]:
        nxt = next(l for l in rem["lessons"] if not l["completed"])
        return {"kind": "remedial", "label": "Continue remedial lessons", "path": f"/lessons/{nxt['id']}",
                "detail": f"{rem['done']}/{rem['total']} done · {nxt['title']}"}
    if p["next_lesson_id"]:
        lesson = dbm.one(db, "SELECT title FROM lessons WHERE id = ?", (p["next_lesson_id"],))
        return {"kind": "lesson", "label": "Continue learning" if p["lessons_done"] else "Start learning",
                "path": f"/lessons/{p['next_lesson_id']}", "detail": f"{wk}{chapter['title']} · {lesson['title']}"}
    if zst["eligible"]:
        return {"kind": "assessment_ready", "label": "Take the Mini ZH", "path": f"/chapters/{chapter['id']}/zh",
                "detail": f"{wk}{chapter['title']} · pass with {round(zst['pass_threshold'] * 100)}%"}
    return None


def _study_seconds(db: sqlite3.Connection, user_id: int, track: str) -> int:
    a = dbm.scalar(db, """SELECT COALESCE(SUM(a.duration_seconds),0) FROM exercise_attempts a JOIN topics t ON t.id = a.topic_id
                          JOIN chapters c ON c.id = t.chapter_id WHERE a.user_id = ? AND c.track = ?""", (user_id, track))
    l = dbm.scalar(db, """SELECT COALESCE(SUM(lp.time_spent_seconds),0) FROM lesson_progress lp JOIN lessons l ON l.id = lp.lesson_id
                          JOIN chapters c ON c.id = l.chapter_id WHERE lp.user_id = ? AND c.track = ?""", (user_id, track))
    z = dbm.scalar(db, "SELECT COALESCE(SUM(duration_seconds),0) FROM learning_activities WHERE user_id = ? AND activity_type = 'mini_zh' AND track = ?",
                   (user_id, track))
    return int(a + l + z)


def _remaining_minutes(db: sqlite3.Connection, user_id: int, track: str) -> tuple[int, int]:
    """(minutes, lessons) still to study in the track, including one Mini ZH per unfinished chapter."""
    row = dbm.one(db, """SELECT COALESCE(SUM(l.estimated_duration),0) AS minutes, COUNT(*) AS n FROM lessons l JOIN chapters c ON c.id = l.chapter_id
                         JOIN subjects s ON s.id = c.subject_id WHERE s.user_id = ? AND c.track = ? AND c.status != 'completed'
                         AND l.lesson_type != 'remedial'
                         AND NOT EXISTS (SELECT 1 FROM lesson_progress lp WHERE lp.user_id = ? AND lp.lesson_id = l.id)""",
                  (user_id, track, user_id)) or {"minutes": 0, "n": 0}
    open_chapters = int(dbm.scalar(db, """SELECT COUNT(*) FROM chapters c JOIN subjects s ON s.id = c.subject_id
                                          WHERE s.user_id = ? AND c.track = ? AND c.status != 'completed'""", (user_id, track)))
    return int(row["minutes"]) + open_chapters * ZH_MINUTES, int(row["n"])


def _week_rows(rows: list[dict[str, Any]], topic_stats: list[dict[str, Any]]) -> list[dict[str, Any]]:
    weeks: dict[Any, dict[str, Any]] = {}
    for c in rows:
        key = c["week_number"]
        w = weeks.setdefault(key, {"week_number": key, "label": tracks.week_label(key), "title": c.get("week_title") or "",
                                   "chapters": [], "chapter_count": 0, "completed_chapters": 0, "lessons_total": 0, "lessons_done": 0})
        w["chapters"].append({"id": c["id"], "title": c["title"], "status": c["status"], "percent": c["percent"]})
        w["chapter_count"] += 1
        w["completed_chapters"] += 1 if c["status"] == "completed" else 0
        w["lessons_total"] += c["lessons_total"]
        w["lessons_done"] += c["lessons_done"]
    out = []
    found_up_next = False
    for key, w in weeks.items():
        mine = [t for t in topic_stats if t["week_number"] == key]
        agg = concepts._aggregate(mine)
        full = w["completed_chapters"] == w["chapter_count"]
        started = w["lessons_done"] > 0 or any(c["status"] in ("in_progress", "completed") for c in w["chapters"])
        if full:
            status = "completed"
        elif started:
            status = "in_progress"
        elif not found_up_next and any(c["status"] == "available" for c in w["chapters"]):
            status = "up_next"
        else:
            status = "not_started"
        found_up_next = found_up_next or status in ("in_progress", "up_next")
        out.append({**w, "status": status,
                    "percent": round(100 * w["completed_chapters"] / w["chapter_count"]) if w["chapter_count"] else 0,
                    "lesson_percent": round(100 * w["lessons_done"] / w["lessons_total"]) if w["lessons_total"] else 0,
                    "mastery": agg["mastery"], "mastery_label": agg["label"], "attempts": agg["attempts"],
                    "weak_topics": sum(1 for t in mine if t["is_weak"])})
    return out


def _pending_assessments(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for c in rows:
        if c["status"] in ("completed", "locked"):
            continue
        z = c["zh"]
        state = ("in_progress" if z["in_progress_id"] else "remedial" if z["remedial"] and z["remedial"]["done"] < z["remedial"]["total"]
                 else "ready" if z["eligible"] else "not_ready")
        out.append({"chapter_id": c["id"], "chapter_title": c["title"], "week_number": c["week_number"], "state": state,
                    "attempts": z["attempt_count"], "last_score": z["last_score"], "lessons_left": c["lessons_total"] - c["lessons_done"],
                    "percent": c["percent"], "assessment_id": z["in_progress_id"],
                    "path": f"/assessments/{z['in_progress_id']}" if z["in_progress_id"] else f"/chapters/{c['id']}"})
    return out


def _remedial_queue(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for c in rows:
        rem = c["zh"]["remedial"]
        if c["status"] != "completed" and rem and rem["done"] < rem["total"]:
            out += [{"lesson_id": l["id"], "title": l["title"], "chapter_id": c["id"], "chapter_title": c["title"],
                     "week_number": c["week_number"]} for l in rem["lessons"] if not l["completed"]]
    return out


def upcoming_lessons(db: sqlite3.Connection, user_id: int, rows: list[dict[str, Any]], limit: int = UPCOMING_LESSONS) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for c in rows:
        if c["status"] == "completed":
            continue
        for l in progress.chapter_lessons(db, user_id, c["id"], include_remedial=False):
            if not l["completed"]:
                out.append({"lesson_id": l["id"], "title": l["title"], "lesson_type": l["lesson_type"], "minutes": l["estimated_duration"],
                            "chapter_id": c["id"], "chapter_title": c["title"], "week_number": c["week_number"],
                            "locked": c["status"] == "locked"})
                if len(out) >= limit:
                    return out
    return out


def chapter_rows(db: sqlite3.Connection, user_id: int, track: str) -> list[dict[str, Any]]:
    rows = []
    for c in track_chapters(db, user_id, track):
        p = progress.chapter_progress(db, user_id, c["id"])
        rows.append({**c, **p, "zh": zh.state(db, user_id, c["id"])})
    return rows


def _message(track: str, total: int, done: int) -> str:
    if not total:
        return ("No Foundation material yet. Import the lectures of Weeks 1–6 to start catching up at your own pace."
                if track == tracks.FOUNDATION else
                "No Current Semester material yet. Import the latest lecture to start keeping pace with the course.")
    if done == total:
        return ("Foundation complete – you have rebuilt the groundwork. Well done!" if track == tracks.FOUNDATION
                else "You are fully up to date with the lectures imported so far. Nice work!")
    if track == tracks.FOUNDATION:
        return (f"{done} of {total} Foundation chapters done. Every chapter you rebuild here also makes the new lectures easier – "
                f"and it never changes your Current Semester progress.")
    return (f"{done} of {total} Current Semester chapters done. You can pause here any time; the Foundation Track is measured "
            f"separately, so neither track puts the other behind.")


def track_overview(db: sqlite3.Connection, user_id: int, track: str) -> dict[str, Any]:
    tracks.check_track(track)
    rows = chapter_rows(db, user_id, track)
    topics = mastery.all_topic_stats(db, user_id, None, track)
    total = len(rows)
    completed = sum(1 for c in rows if c["status"] == "completed")
    lessons_total = sum(c["lessons_total"] for c in rows)
    lessons_done = sum(c["lessons_done"] for c in rows)
    weeks = _week_rows(rows, topics)
    remaining = [{"id": c["id"], "title": c["title"], "week_number": c["week_number"], "status": c["status"], "percent": c["percent"]}
                 for c in rows if c["status"] != "completed"]
    frontier = next((c for c in rows if c["status"] in ("available", "in_progress")), None)
    current = cont = None
    if frontier:
        current = {"id": frontier["id"], "title": frontier["title"], "status": frontier["status"], "week_number": frontier["week_number"],
                   "lessons_total": frontier["lessons_total"], "lessons_done": frontier["lessons_done"], "percent": frontier["percent"],
                   "next_lesson_id": frontier["next_lesson_id"],
                   "zh": {"eligible": frontier["zh"]["eligible"], "attempts": frontier["zh"]["attempt_count"],
                          "last_score": frontier["zh"]["last_score"]}}
        cont = next_action(db, user_id, frontier, frontier, frontier["zh"])
    if cont is None:
        cont = ({"kind": "practice", "label": "Practise your weakest topics", "path": "/practice", "detail": "All chapters in this track are completed"}
                if rows else {"kind": "import", "label": "Import lecture material", "path": "/library",
                              "detail": "Upload a PDF, DOCX, TXT or Markdown file"})
    practised = sorted([t for t in topics if t["attempts"] > 0], key=lambda t: t["mastery"])
    weakest = [{"topic_id": t["topic_id"], "title": t["title"], "chapter_id": t["chapter_id"], "chapter_title": t["chapter_title"],
                "week_number": t["week_number"], "mastery": t["mastery"], "label": t["label"], "attempts": t["attempts"],
                "is_weak": t["is_weak"]} for t in practised[:5]]
    pending = _pending_assessments(rows)
    hist = zh.history(db, user_id, track=track)
    scores = [h["score"] for h in hist]
    minutes, lessons_left = _remaining_minutes(db, user_id, track)
    weak_concepts = [{"id": e["id"], "label": e["label"], "mastery": e["tracks"][track]["mastery"], "mastery_label": e["tracks"][track]["label"],
                      "weeks": e["tracks"][track]["weeks"], "is_weak": e["tracks"][track]["is_weak"], "shared": e["shared"]}
                     for e in sorted([e for e in concepts.overview(db, user_id) if e["tracks"][track]["attempts"] > 0],
                                     key=lambda e: e["tracks"][track]["mastery"])[:5]]
    xp = gm.xp_by_track(db, user_id)
    out: dict[str, Any] = {
        "track": track, "label": tracks.TRACK_LABELS[track], "purpose": tracks.TRACK_PURPOSE[track],
        "range": (f"Weeks 1–{tracks.foundation_last_week(db, user_id)}" if track == tracks.FOUNDATION else
                  f"Week {tracks.foundation_last_week(db, user_id) + 1} onwards"),
        "progress": {"chapters_total": total, "chapters_completed": completed, "percent": round(100 * completed / total) if total else 0,
                     "lessons_total": lessons_total, "lessons_done": lessons_done,
                     "lesson_percent": round(100 * lessons_done / lessons_total) if lessons_total else 0},
        "weeks": weeks, "weeks_total": len(weeks), "weeks_completed": sum(1 for w in weeks if w["status"] == "completed"),
        "remaining_chapters": remaining, "current_chapter": current, "continue": cont, "recommended": cont,
        "weakest_topics": weakest, "weak_concepts": weak_concepts, "pending_assessments": pending,
        "remedial_queue": _remedial_queue(rows), "upcoming_lessons": upcoming_lessons(db, user_id, rows),
        "remaining_minutes": minutes, "remaining_lessons": lessons_left,
        "mini_zh": {"attempts": len(hist), "chapters_passed": completed, "pending": len(pending),
                    "average_score": round(sum(scores) / len(scores), 4) if scores else None,
                    "best_score": max(scores) if scores else None, "last_score": scores[-1] if scores else None,
                    "history": hist[-8:]},
        "xp": xp.get(track, 0), "study_seconds": _study_seconds(db, user_id, track),
        "message": _message(track, total, completed), "has_content": bool(rows),
    }
    if track == tracks.CURRENT:
        numbered = [w for w in weeks if w["week_number"]]
        latest = numbered[-1] if numbered else None
        docs = dbm.q(db, """SELECT d.id, d.filename, d.uploaded_at, w.week_number AS week_number,
                                   (SELECT COUNT(*) FROM chapters c WHERE c.document_id = d.id) AS chapters
                            FROM documents d JOIN subjects s ON s.id = d.subject_id LEFT JOIN weeks w ON w.id = d.week_id
                            WHERE s.user_id = ? AND d.track = ? ORDER BY d.uploaded_at DESC, d.id DESC LIMIT 3""", (user_id, track))
        out.update({"current_week": latest["week_number"] if latest else None, "latest_week": latest,
                    "latest_week_completion": latest["percent"] if latest else None, "latest_material": docs})
    else:
        out["foundation_last_week"] = tracks.foundation_last_week(db, user_id)
    return out


def combined(db: sqlite3.Connection, user_id: int, overviews: dict[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    """Optional combined view. The two completion percentages are listed side by side and are *not* averaged."""
    ov = overviews or {t: track_overview(db, user_id, t) for t in tracks.TRACKS}
    xp = gm.xp_by_track(db, user_id)
    st = gm.streak_info(db, user_id)
    return {"tracks": {t: {"label": ov[t]["label"], "percent": ov[t]["progress"]["percent"],
                           "chapters_completed": ov[t]["progress"]["chapters_completed"], "chapters_total": ov[t]["progress"]["chapters_total"],
                           "lesson_percent": ov[t]["progress"]["lesson_percent"], "xp": ov[t]["xp"],
                           "study_seconds": ov[t]["study_seconds"], "remaining_minutes": ov[t]["remaining_minutes"],
                           "mini_zh_average": ov[t]["mini_zh"]["average_score"]} for t in tracks.TRACKS},
            "shared_xp": xp.get("shared", 0), "total_xp": gm.total_xp(db, user_id),
            "study_seconds": sum(ov[t]["study_seconds"] for t in tracks.TRACKS),
            "streak": st, "shared_concepts": [e["label"] for e in concepts.overview(db, user_id) if e["shared"]],
            "note": "Each track is measured on its own. Falling behind in one never counts against the other."}


def track_statistics(db: sqlite3.Connection, user_id: int, track: str) -> dict[str, Any]:
    """Statistics page data for one track: the overview plus per-chapter rows and topic mastery."""
    ov = track_overview(db, user_id, track)
    topics = mastery.all_topic_stats(db, user_id, None, track)
    rows = []
    for c in chapter_rows(db, user_id, track):
        best = dbm.scalar(db, "SELECT MAX(score) FROM assessments WHERE user_id = ? AND chapter_id = ? AND status = 'submitted'", (user_id, c["id"]))
        rows.append({"id": c["id"], "title": c["title"], "week_number": c["week_number"], "status": c["status"], "percent": c["percent"],
                     "best_score": best, "attempts": c["zh"]["attempt_count"]})
    attempts = int(dbm.scalar(db, """SELECT COUNT(*) FROM exercise_attempts a JOIN topics t ON t.id = a.topic_id JOIN chapters c ON c.id = t.chapter_id
                                     WHERE a.user_id = ? AND c.track = ? AND a.revealed = 0""", (user_id, track)))
    correct = int(dbm.scalar(db, """SELECT COALESCE(SUM(a.is_correct),0) FROM exercise_attempts a JOIN topics t ON t.id = a.topic_id
                                    JOIN chapters c ON c.id = t.chapter_id WHERE a.user_id = ? AND c.track = ? AND a.revealed = 0""", (user_id, track)))
    return {**ov, "chapters": rows, "exercises_attempted": attempts, "accuracy": round(correct / attempts, 4) if attempts else None,
            "topics": [{"topic_id": t["topic_id"], "title": t["title"], "chapter_title": t["chapter_title"], "chapter_id": t["chapter_id"],
                        "week_number": t["week_number"], "attempts": t["attempts"], "accuracy": t["accuracy"], "mastery": t["mastery"],
                        "label": t["label"], "confidence": t["confidence"], "is_weak": t["is_weak"]} for t in topics]}
