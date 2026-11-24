"""Unified Daily Learning Planner.

One plan for the day that covers both learning tracks. Tasks carry a priority:

    1 overdue / due spaced-repetition reviews (always included)
    2 current semester material (and short revision of foundation concepts that upcoming material depends on)
    3 foundation weaknesses (remedial lessons, weak-topic practice, the next foundation lesson)
    4 upcoming / pending Mini ZH assessments
    5 general reinforcement

The student's daily time is split between the tracks by `current_share` (default 60 % current / 40 % foundation). A track
that runs out of work hands its unused minutes to the other one, so the plan never pads a track with filler.
The plan is a *suggestion*: it is derived from stored progress and never changes progress or chapter statuses.
"""
from __future__ import annotations

import sqlite3
from typing import Any

from .. import db as dbm
from . import concepts, mastery, progress, review, track_stats, tracks
from . import gamification as gm

DEFAULT_MINUTES = 60
DEFAULT_SHARE = 60
REVIEW_MINUTES_PER_QUESTION = 2
PRACTICE_MINUTES = 10
PRIORITY_LABELS = {1: "Overdue review", 2: "Current semester", 3: "Foundation weak spot", 4: "Mini ZH", 5: "Reinforcement"}
MAX_LESSONS = {tracks.CURRENT: 12, tracks.FOUNDATION: 12}  # candidates only: the minute budget decides how many make the plan


def preferences(db: sqlite3.Connection, user_id: int) -> dict[str, int]:
    prefs = gm.user_prefs(db, user_id)
    try:
        minutes = max(10, min(480, int(prefs.get("daily_minutes", DEFAULT_MINUTES))))
    except (TypeError, ValueError):
        minutes = DEFAULT_MINUTES
    share = review.current_share(db, user_id)
    return {"current_share": share, "foundation_share": 100 - share, "daily_minutes": minutes,
            "foundation_until_week": tracks.foundation_last_week(db, user_id)}


def _task(track: str, priority: int, kind: str, key: str, title: str, detail: str, minutes: int, path: str,
          done: bool = False, **extra: Any) -> dict[str, Any]:
    return {"id": f"{track}:{kind}:{key}", "track": track, "priority": priority, "priority_label": PRIORITY_LABELS[priority],
            "kind": kind, "title": title, "detail": detail, "minutes": max(1, int(minutes)), "path": path, "done": done, **extra}


def _wk(week: int | None) -> str:
    return f"Week {week}" if week else ""


def _review_tasks(plan: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    out: dict[str, list[dict[str, Any]]] = {t: [] for t in tracks.TRACKS}
    for track in tracks.TRACKS:
        items = [i for i in plan["items"] if i.get("track") == track]
        groups = [
            (1, "review_due", [i for i in items if i["reason"] in ("overdue", "due")], "Spaced-repetition review"),
            (2 if track == tracks.CURRENT else 3, "review_weak",
             [i for i in items if i["reason"] in ("misunderstood", "previous_incorrect")], "Revisit tricky topics"),
            (5, "review_reinforce", [i for i in items if i["reason"] in ("upcoming", "reinforcement")], "Keep knowledge fresh"),
        ]
        for priority, kind, group, title in groups:
            if not group:
                continue
            weeks = sorted({i["week_number"] for i in group if i["week_number"]})
            where = f" · {', '.join(_wk(w) for w in weeks)}" if weeks else ""
            overdue = sum(1 for i in group if i["reason"] == "overdue")
            label = f"{title}: {len(group)} question{'s' if len(group) != 1 else ''}"
            detail = (f"{overdue} overdue{where}" if overdue else f"{', '.join(sorted({i['topic_title'] for i in group})[:3])}{where}")
            out[track].append(_task(track, priority, kind, "today", label, detail, len(group) * REVIEW_MINUTES_PER_QUESTION, "/review",
                                    done=all(i["status"] == "answered" for i in group), questions=len(group)))
    return out


def _lessons_done_today(db: sqlite3.Connection, user_id: int, track: str, today_iso: str) -> list[int]:
    return [r["ref_id"] for r in dbm.q(db, """SELECT DISTINCT ref_id FROM learning_activities WHERE user_id = ? AND track = ? AND activity_date = ?
                                              AND activity_type LIKE 'lesson_%' AND ref_id IS NOT NULL""", (user_id, track, today_iso))]


def _lesson_task(track: str, priority: int, lesson: dict[str, Any], chapter: dict[str, Any], done: bool) -> dict[str, Any]:
    wk = _wk(chapter.get("week_number"))
    return _task(track, priority, "lesson", str(lesson["id"]), lesson["title"], f"{wk + ' · ' if wk else ''}{chapter['title']}",
                 lesson.get("estimated_duration") or lesson.get("minutes") or 10, f"/lessons/{lesson['id']}", done=done,
                 lesson_id=lesson["id"], chapter_id=chapter["id"], week_number=chapter.get("week_number"), lesson_type=lesson.get("lesson_type"))


def _track_tasks(db: sqlite3.Connection, user_id: int, track: str, rows: list[dict[str, Any]], today_iso: str) -> list[dict[str, Any]]:
    tasks: list[dict[str, Any]] = []
    lesson_priority = 2 if track == tracks.CURRENT else 3

    # lessons finished today stay in the plan as completed tasks, so the day's progress is visible
    for lid in _lessons_done_today(db, user_id, track, today_iso):
        row = dbm.one(db, """SELECT l.id, l.title, l.lesson_type, l.estimated_duration, l.chapter_id FROM lessons l
                             JOIN chapters c ON c.id = l.chapter_id WHERE l.id = ? AND c.track = ?""", (lid, track))
        chapter = next((c for c in rows if row and c["id"] == row["chapter_id"]), None)
        if row and chapter and row["lesson_type"] != "remedial":
            tasks.append(_lesson_task(track, lesson_priority, row, chapter, True))

    # remedial lessons (a failed Mini ZH) come first within the foundation weaknesses
    for r in track_stats._remedial_queue(rows)[:2]:
        wk = _wk(r["week_number"])
        tasks.append(_task(track, 2 if track == tracks.CURRENT else 3, "remedial", str(r["lesson_id"]), f"Remedial lesson: {r['title']}",
                           f"{wk + ' · ' if wk else ''}{r['chapter_title']}", 10, f"/lessons/{r['lesson_id']}", lesson_id=r["lesson_id"],
                           chapter_id=r["chapter_id"], week_number=r["week_number"]))

    if track == tracks.FOUNDATION:
        weak = mastery.weak_topics(db, user_id, None, 1, track)
        if weak:
            t = weak[0]
            wk = _wk(t["week_number"])
            tasks.append(_task(track, 3, "practice_weak", str(t["topic_id"]), f"Practise: {t['title']}",
                               f"{wk + ' · ' if wk else ''}mastery {round(t['mastery'] * 100)}% – a few exercises will lift it",
                               PRACTICE_MINUTES, f"/practice?topic={t['topic_id']}", topic_id=t["topic_id"], week_number=t["week_number"]))

    frontier = next((c for c in rows if c["status"] in ("available", "in_progress")), None)
    if frontier:
        remedial_open = bool(frontier["zh"]["remedial"] and frontier["zh"]["remedial"]["done"] < frontier["zh"]["remedial"]["total"])
        if not remedial_open:
            todo = [l for l in progress.chapter_lessons(db, user_id, frontier["id"], include_remedial=False)
                    if not l["completed"]][:MAX_LESSONS[track]]
            tasks += [_lesson_task(track, lesson_priority, l, frontier, False) for l in todo]
        z, wk = frontier["zh"], _wk(frontier["week_number"])
        label = f"{wk + ' ' if wk else ''}Mini ZH"
        if z["in_progress_id"]:
            tasks.append(_task(track, 4, "zh_resume", str(frontier["id"]), f"Resume the {label}", frontier["title"], 10,
                               f"/assessments/{z['in_progress_id']}", chapter_id=frontier["id"], week_number=frontier["week_number"]))
        elif z["eligible"]:
            tasks.append(_task(track, 4, "zh_take", str(frontier["id"]), f"Take the {label}", f"{frontier['title']} · all lessons done",
                               track_stats.ZH_MINUTES, f"/chapters/{frontier['id']}", chapter_id=frontier["id"],
                               week_number=frontier["week_number"]))
        elif frontier["percent"] >= 50 and not remedial_open:
            tasks.append(_task(track, 4, "zh_prepare", str(frontier["id"]), f"Practise for the {label}", f"{frontier['title']} · {frontier['percent']}% of lessons done",
                               PRACTICE_MINUTES, f"/practice?chapter={frontier['id']}", chapter_id=frontier["id"], week_number=frontier["week_number"]))
    return tasks


def _prerequisite_tasks(alerts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for a in alerts[:2]:
        rev = a["revision"]
        if not rev:
            continue
        need = a["needed_by"]
        wk = _wk(rev["week_number"])
        out.append(_task(tracks.CURRENT, 2, "prerequisite_revision", a["concept_id"], f"Quick revision: {a['label']}",
                         f"{wk + ' lesson · ' if wk else ''}{need['chapter_title']} builds on it", min(rev["minutes"], 10),
                         f"/lessons/{rev['lesson_id']}", lesson_id=rev["lesson_id"], concept_id=a["concept_id"], cross_track=True,
                         practice_path=a["practice_path"], week_number=need["week_number"]))
    return out


def _fill(cands: dict[str, list[dict[str, Any]]], budgets: dict[str, int]) -> dict[str, list[dict[str, Any]]]:
    """Choose tasks per track within the minute budgets. Reviews due, tasks already done and the first task of each track
    are always kept; unused minutes of an exhausted track flow to the other track."""
    chosen: dict[str, list[dict[str, Any]]] = {t: [] for t in tracks.TRACKS}
    used = {t: 0 for t in tracks.TRACKS}
    picked: set[str] = set()

    def take(task: dict[str, Any]) -> None:
        chosen[task["track"]].append(task)
        used[task["track"]] += task["minutes"]
        picked.add(task["id"])

    for t in tracks.TRACKS:
        for task in cands[t]:
            if task["priority"] == 1 or task["done"]:
                take(task)
        first = next((x for x in cands[t] if x["id"] not in picked), None)
        if first:
            take(first)

    def fill(t: str, limit: int) -> None:
        for task in cands[t]:
            if task["id"] not in picked and used[t] + task["minutes"] <= limit:
                take(task)

    for t in tracks.TRACKS:
        fill(t, budgets[t])
    spare = 0
    for t in tracks.TRACKS:  # tracks without anything left over lend their unused minutes
        if all(x["id"] in picked for x in cands[t]):
            spare += max(0, budgets[t] - used[t])
    if spare:
        for t in tracks.TRACKS:
            if any(x["id"] not in picked for x in cands[t]):
                fill(t, used[t] + spare)
    return chosen


def _message(done: int, total: int, has_content: bool, tracks_with_work: int) -> str:
    if not has_content:
        return "Import your lecture material to get a daily plan for both tracks."
    if not total:
        return "Nothing is waiting today. Enjoy the break – or practise a topic you like."
    if done >= total:
        return "Today's plan is complete. Both tracks moved forward – well done!"
    if done:
        return f"{done} of {total} done. Every small step counts – you can stop at any point and pick up tomorrow."
    if tracks_with_work > 1:
        return ("Here is a manageable plan for both tracks. The Foundation Track and the Current Semester Track are measured "
                "separately, so a quiet day in one never counts against the other.")
    return "Here is a manageable plan for today. Start with the first task – the rest is optional."


def today_plan(db: sqlite3.Connection, user_id: int) -> dict[str, Any]:
    today = gm.user_today(db, user_id)
    prefs = preferences(db, user_id)
    current_minutes = round(prefs["daily_minutes"] * prefs["current_share"] / 100)
    budgets = {tracks.CURRENT: current_minutes, tracks.FOUNDATION: prefs["daily_minutes"] - current_minutes}
    rows = {t: track_stats.chapter_rows(db, user_id, t) for t in tracks.TRACKS}
    plan = review.get_plan(db, user_id)
    dep = concepts.dependency_alerts(db, user_id)

    cands: dict[str, list[dict[str, Any]]] = {t: [] for t in tracks.TRACKS}
    reviews = _review_tasks(plan)
    for t in tracks.TRACKS:
        cands[t] = reviews[t] + _track_tasks(db, user_id, t, rows[t], today.isoformat())
    cands[tracks.CURRENT] = _prerequisite_tasks(dep["alerts"]) + cands[tracks.CURRENT]  # short revision comes before new material
    for t in tracks.TRACKS:  # stable order: priority, then done-first (so finished work stays on top), then discovery order
        cands[t] = [x for _, x in sorted(enumerate(cands[t]), key=lambda p: (p[1]["priority"], not p[1]["done"], p[0]))]
    chosen = _fill(cands, budgets)

    by_track = {}
    for t in tracks.TRACKS:
        items = chosen[t]
        by_track[t] = {"track": t, "label": tracks.TRACK_LABELS[t], "purpose": tracks.TRACK_PURPOSE[t], "budget_minutes": budgets[t],
                       "planned_minutes": sum(x["minutes"] for x in items), "done_minutes": sum(x["minutes"] for x in items if x["done"]),
                       "done": sum(1 for x in items if x["done"]), "total": len(items), "tasks": items,
                       "has_material": bool(rows[t]), "more_available": sum(1 for x in cands[t] if x not in items)}
    flat = sorted([x for t in tracks.TRACKS for x in chosen[t]], key=lambda x: (x["priority"], x["track"] != tracks.CURRENT))
    done = sum(1 for x in flat if x["done"])
    return {"date": today.isoformat(), "allocation": {**prefs, "current_minutes": budgets[tracks.CURRENT],
                                                      "foundation_minutes": budgets[tracks.FOUNDATION]},
            "priorities": [{"priority": p, "label": l} for p, l in PRIORITY_LABELS.items()],
            "tracks": by_track, "tasks": flat, "done": done, "total": len(flat),
            "planned_minutes": sum(x["minutes"] for x in flat), "alerts": dep["alerts"][:3], "head_starts": dep["head_starts"][:3],
            "message": _message(done, len(flat), any(rows[t] for t in tracks.TRACKS), sum(1 for t in tracks.TRACKS if chosen[t])),
            "review": {"total": plan["total"], "answered": plan["answered"], "completed": plan["completed"]}}
