"""Statistics page and dashboard summaries. Every number is computed from stored data; nothing is placeholder."""
from __future__ import annotations

import sqlite3
from datetime import date, timedelta
from typing import Any

from .. import db as dbm
from . import assessments as zh
from . import gamification as gm
from . import mastery, planner, progress, review, srs, track_stats, tracks


def _chapters(db: sqlite3.Connection, user_id: int, subject_id: int | None = None) -> list[dict[str, Any]]:
    """All chapters, Foundation first, each track in learning order (week, then import order)."""
    sql = f"""SELECT c.*, s.name AS subject_name, w.week_number AS week_number FROM {tracks.CHAPTER_FROM}
              JOIN subjects s ON s.id = c.subject_id WHERE s.user_id = ?"""
    params: list[Any] = [user_id]
    if subject_id:
        sql += " AND s.id = ?"
        params.append(subject_id)
    return dbm.q(db, sql + f" ORDER BY c.track DESC, {tracks.CHAPTER_ORDER}", params)


def study_seconds(db: sqlite3.Connection, user_id: int) -> int:
    a = dbm.scalar(db, "SELECT COALESCE(SUM(duration_seconds),0) FROM exercise_attempts WHERE user_id = ?", (user_id,))
    l = dbm.scalar(db, "SELECT COALESCE(SUM(time_spent_seconds),0) FROM lesson_progress WHERE user_id = ?", (user_id,))
    z = dbm.scalar(db, "SELECT COALESCE(SUM(duration_seconds),0) FROM learning_activities WHERE user_id = ? AND activity_type = 'mini_zh'", (user_id,))
    return int(a + l + z)


def _improvement_insight(db: sqlite3.Connection, user_id: int, topics: list[dict[str, Any]]) -> str | None:
    best = None
    for t in topics:
        rows = dbm.q(db, f"""SELECT a.is_correct FROM exercise_attempts a WHERE a.user_id = ? AND a.topic_id = ? {mastery.FIRST_ONLY}
                             ORDER BY a.created_at, a.id""", (user_id, t["topic_id"]))
        if len(rows) < 8:
            continue
        k = max(3, len(rows) // 3)
        first = sum(r["is_correct"] for r in rows[:k]) / k
        last = sum(r["is_correct"] for r in rows[-k:]) / k
        if last - first >= 0.15 and (best is None or last - first > best[0]):
            best = (last - first, t["title"], first, last)
    if best:
        return f"You improved your accuracy on “{best[1]}” from {round(best[2] * 100)}% to {round(best[3] * 100)}%."
    return None


def statistics(db: sqlite3.Connection, user_id: int, subject_id: int | None = None, days: int = 30) -> dict[str, Any]:
    today = gm.user_today(db, user_id)
    chapters = _chapters(db, user_id, subject_id)
    topics = mastery.all_topic_stats(db, user_id, subject_id)

    lessons_done = int(dbm.scalar(db, "SELECT COUNT(*) FROM lesson_progress WHERE user_id = ?", (user_id,)))
    attempted = int(dbm.scalar(db, "SELECT COUNT(*) FROM exercise_attempts WHERE user_id = ? AND revealed = 0", (user_id,)))
    correct = int(dbm.scalar(db, "SELECT COALESCE(SUM(is_correct),0) FROM exercise_attempts WHERE user_id = ? AND revealed = 0", (user_id,)))

    start = today - timedelta(days=days - 1)
    daily_map: dict[str, dict[str, Any]] = {(start + timedelta(days=i)).isoformat(): {"date": (start + timedelta(days=i)).isoformat(),
                                                                                       "xp": 0, "exercises": 0, "lessons": 0, "minutes": 0}
                                            for i in range(days)}
    for r in dbm.q(db, "SELECT activity_date AS d, SUM(xp_earned) AS xp FROM learning_activities WHERE user_id = ? AND activity_date >= ? GROUP BY d",
                   (user_id, start.isoformat())):
        daily_map[r["d"]]["xp"] = r["xp"]
    # attempts / lessons per local day (created_at is UTC; apply the user's offset)
    off = int(gm.user_prefs(db, user_id).get("utc_offset_minutes", 0))
    for r in dbm.q(db, "SELECT created_at, duration_seconds FROM exercise_attempts WHERE user_id = ? AND created_at >= ?",
                   (user_id, (start - timedelta(days=1)).isoformat())):
        from datetime import datetime
        d = (datetime.fromisoformat(r["created_at"]) + timedelta(minutes=off)).date().isoformat()
        if d in daily_map:
            daily_map[d]["exercises"] += 1
            daily_map[d]["minutes"] += round(r["duration_seconds"] / 60, 1)
    for r in dbm.q(db, "SELECT activity_date AS d, COUNT(*) AS n FROM learning_activities WHERE user_id = ? AND activity_type LIKE 'lesson_%' AND activity_date >= ? GROUP BY d",
                   (user_id, start.isoformat())):
        daily_map[r["d"]]["lessons"] = r["n"]

    hist = zh.history(db, user_id)
    scores = [h["score"] for h in hist]
    total_items = int(dbm.scalar(db, "SELECT COUNT(*) FROM review_items WHERE user_id = ? AND review_date <= ?", (user_id, today.isoformat())))
    answered_items = int(dbm.scalar(db, "SELECT COUNT(*) FROM review_items WHERE user_id = ? AND review_date <= ? AND status = 'answered'",
                                    (user_id, today.isoformat())))
    due = srs.due_counts(db, user_id, today)

    chapter_rows = []
    for c in chapters:
        p = progress.chapter_progress(db, user_id, c["id"])
        best = dbm.scalar(db, "SELECT MAX(score) FROM assessments WHERE user_id = ? AND chapter_id = ? AND status = 'submitted'", (user_id, c["id"]))
        chapter_rows.append({"id": c["id"], "title": c["title"], "status": c["status"], "percent": p["percent"],
                             "track": c["track"], "week_number": c["week_number"],
                             "best_score": best, "attempts": int(dbm.scalar(db, "SELECT COUNT(*) FROM assessments WHERE user_id = ? AND chapter_id = ? AND status = 'submitted'",
                                                                              (user_id, c["id"])))})
    weak = sorted([t for t in topics if t["is_weak"]], key=lambda t: t["mastery"])
    insights: list[str] = []
    if weak:
        insights.append(f"Your weakest topic is “{weak[0]['title']}” ({round(weak[0]['mastery'] * 100)}% mastery). A targeted practice set is waiting on the Practice page.")
    imp = _improvement_insight(db, user_id, topics)
    if imp:
        insights.append(imp)
    if due["due"]:
        insights.append(f"You have {due['due']} concept{'s' if due['due'] != 1 else ''} scheduled for review today.")
    st = gm.streak_info(db, user_id)
    if st["current"] >= 2:
        insights.append(f"You are on a {st['current']}-day learning streak. Keep it going!")
    if hist and len(hist) >= 2 and hist[-1]["improvement"] and hist[-1]["improvement"] > 0:
        insights.append(f"Your latest Mini ZH score improved by {round(hist[-1]['improvement'] * 100)} points over the previous attempt.")
    if not insights:
        insights.append("Complete a few lessons and exercises: personal insights appear as soon as there is enough data.")

    return {
        "totals": {"study_seconds": study_seconds(db, user_id), "lessons_completed": lessons_done, "exercises_attempted": attempted,
                   "accuracy": round(correct / attempted, 4) if attempted else None,
                   "chapters_completed": sum(1 for c in chapters if c["status"] == "completed"), "chapters_total": len(chapters),
                   "average_zh_score": round(sum(scores) / len(scores), 4) if scores else None, "zh_attempts": len(scores),
                   "review_completion_rate": round(answered_items / total_items, 4) if total_items else None,
                   "reviews_answered": answered_items, "reviews_assigned": total_items},
        "streak": st, "level": gm.level_info(gm.total_xp(db, user_id)),
        "daily": list(daily_map.values()), "chapters": chapter_rows, "assessments": hist,
        "topics": [{"topic_id": t["topic_id"], "title": t["title"], "chapter_title": t["chapter_title"], "chapter_id": t["chapter_id"],
                    "track": t["track"], "week_number": t["week_number"],
                    "attempts": t["attempts"], "accuracy": t["accuracy"], "mastery": t["mastery"], "label": t["label"],
                    "confidence": t["confidence"], "is_weak": t["is_weak"]} for t in topics],
        "due": due, "insights": insights,
    }


# --- dashboard ----------------------------------------------------------------------------------

def dashboard(db: sqlite3.Connection, user_id: int, subject_id: int | None = None) -> dict[str, Any]:
    """Two independent track panels (never a merged percentage), the unified daily plan and the shared review state."""
    user = dbm.one(db, "SELECT username FROM users WHERE id = ?", (user_id,))
    today = gm.user_today(db, user_id)
    ov = {t: track_stats.track_overview(db, user_id, t) for t in tracks.TRACKS}
    has_content = any(ov[t]["has_content"] for t in tracks.TRACKS)
    # headline "continue": current semester first, then foundation; each is derived from its own track only
    cont = next((ov[t]["continue"] for t in (tracks.CURRENT, tracks.FOUNDATION)
                 if ov[t]["has_content"] and ov[t]["continue"]["kind"] not in ("practice", "import")), None)
    if cont is None:
        cont = (next((ov[t]["continue"] for t in (tracks.CURRENT, tracks.FOUNDATION) if ov[t]["has_content"]), None)
                or {"kind": "import", "label": "Import lecture material", "path": "/library", "detail": "Upload a PDF, DOCX, TXT or Markdown file"})
    current = next((ov[t]["current_chapter"] for t in (tracks.CURRENT, tracks.FOUNDATION) if ov[t]["current_chapter"]), None)
    due = srs.due_counts(db, user_id, today)
    plan = review.get_plan(db, user_id)
    recommended = cont
    if plan["total"] and not plan["completed"]:
        recommended = {"kind": "review", "label": "Do today's review", "path": "/review",
                       "detail": f"{plan['total'] - plan['answered']} of {plan['total']} questions left · +{plan['xp_reward']} XP"}
    recent = [a for a in gm.overview(db, user_id)["achievements"] if a["unlocked_at"]]
    recent.sort(key=lambda a: a["unlocked_at"], reverse=True)
    st = gm.streak_info(db, user_id)
    return {"username": user["username"], "level": gm.level_info(gm.total_xp(db, user_id)), "streak": {k: st[k] for k in ("current", "longest", "active_today")},
            "tracks": ov, "planner": planner.today_plan(db, user_id), "combined": track_stats.combined(db, user_id, ov),
            "current_chapter": current, "continue": cont, "recommended": recommended,
            "daily_plan": {"goal": plan["goal"], "answered": plan["answered"], "total": plan["total"], "tasks": plan["tasks"],
                           "completed": plan["completed"]},
            "pending_reviews": due, "recent_achievements": recent[:4], "has_content": has_content}
