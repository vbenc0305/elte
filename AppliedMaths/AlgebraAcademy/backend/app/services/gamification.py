"""XP, levels, streaks and achievements.

Design rules (see docs/ARCHITECTURE.md):
* XP is only granted through `record(..., reward_key=...)`; a unique index on (user_id, reward_key) makes one-time
  rewards idempotent, so repeating trivial actions can never farm XP.
* A day counts for the streak only if it contains a *meaningful* activity (completed lesson, finished review,
  submitted Mini ZH, completed remedial work), never for merely logging in or clicking around.
"""
from __future__ import annotations

import sqlite3
from datetime import date, timedelta
from typing import Any

from .. import clock
from .. import db as dbm

XP_RULES = {"theory_lesson": 10, "guided_exercise": 5, "practice_lesson": 15, "zh_pass": 50, "remedial_all": 30,
            "daily_review": 20, "zh_perfect_bonus": 25}


def user_prefs(db: sqlite3.Connection, user_id: int) -> dict[str, Any]:
    row = dbm.one(db, "SELECT preferences FROM users WHERE id = ?", (user_id,))
    return dbm.loads(row["preferences"], {}) if row else {}


def user_today(db: sqlite3.Connection, user_id: int) -> date:
    return clock.local_today(int(user_prefs(db, user_id).get("utc_offset_minutes", 0)))


# --- levels -----------------------------------------------------------------------------------

def xp_for_level(level: int) -> int:
    """Cumulative XP required to reach `level` (level 1 = 0 XP): 25*(L-1)*(L+2) -> 100, 250, 450, 700, ..."""
    return 25 * (level - 1) * (level + 2)


def level_info(xp: int) -> dict[str, Any]:
    level = 1
    while xp >= xp_for_level(level + 1):
        level += 1
    floor, ceil = xp_for_level(level), xp_for_level(level + 1)
    return {"level": level, "xp": xp, "xp_into_level": xp - floor, "xp_for_next": ceil - floor,
            "progress": round((xp - floor) / (ceil - floor), 4)}


def total_xp(db: sqlite3.Connection, user_id: int) -> int:
    return int(dbm.scalar(db, "SELECT COALESCE(SUM(xp_earned), 0) FROM learning_activities WHERE user_id = ?", (user_id,)))


# --- recording --------------------------------------------------------------------------------

_TRACK_SQL = {
    "lesson": "SELECT c.track FROM lessons l JOIN chapters c ON c.id = l.chapter_id WHERE l.id = ?",
    "exercise": "SELECT c.track FROM exercises e JOIN topics t ON t.id = e.topic_id JOIN chapters c ON c.id = t.chapter_id WHERE e.id = ?",
    "assessment": "SELECT c.track FROM assessments a JOIN chapters c ON c.id = a.chapter_id WHERE a.id = ?",
    "review_item": "SELECT c.track FROM review_items r JOIN topics t ON t.id = r.topic_id JOIN chapters c ON c.id = t.chapter_id WHERE r.id = ?",
}


def infer_track(db: sqlite3.Connection, activity_type: str, ref_id: int | None) -> str | None:
    """The learning track an activity belongs to, derived from what it refers to (None = shared between tracks)."""
    if ref_id is None:
        return None
    if activity_type.startswith("lesson_"):
        kind = "lesson"
    elif activity_type in ("guided_exercise", "exercise_attempt"):
        kind = "exercise"
    elif activity_type in ("mini_zh", "mini_zh_pass", "mini_zh_perfect", "remedial_complete"):
        kind = "assessment"
    elif activity_type == "review_item":
        kind = "review_item"
    else:
        return None
    return dbm.scalar(db, _TRACK_SQL[kind], (ref_id,))


def record(db: sqlite3.Connection, user_id: int, activity_type: str, xp: int = 0, reward_key: str | None = None,
           ref_id: int | None = None, duration_seconds: int = 0, meaningful: bool = True, track: str | None = None) -> int:
    """Log an activity. If `reward_key` was already used the activity is ignored and 0 XP is granted.

    The activity is attributed to a learning track (explicitly, or inferred from `ref_id`) so XP and study time can be
    reported separately for the Foundation and the Current Semester track.
    """
    if reward_key and dbm.scalar(db, "SELECT 1 FROM learning_activities WHERE user_id = ? AND reward_key = ?", (user_id, reward_key)):
        return 0
    track = track or infer_track(db, activity_type, ref_id)
    dbm.execute(db, """INSERT INTO learning_activities (user_id, activity_type, xp_earned, reward_key, ref_id, duration_seconds,
                       meaningful, activity_date, created_at, track) VALUES (?,?,?,?,?,?,?,?,?,?)""",
                (user_id, activity_type, xp, reward_key, ref_id, duration_seconds, 1 if meaningful else 0,
                 user_today(db, user_id).isoformat(), clock.now_iso(), track))
    return xp


def xp_by_track(db: sqlite3.Connection, user_id: int) -> dict[str, int]:
    """XP earned per track. `shared` collects rewards that belong to neither track (achievements, mixed daily reviews)."""
    out = {"foundation": 0, "current": 0, "shared": 0}
    for r in dbm.q(db, "SELECT track, COALESCE(SUM(xp_earned), 0) AS xp FROM learning_activities WHERE user_id = ? GROUP BY track", (user_id,)):
        out[r["track"] or "shared"] = int(r["xp"])
    return out


# --- streaks ----------------------------------------------------------------------------------

def active_dates(db: sqlite3.Connection, user_id: int) -> list[date]:
    rows = dbm.q(db, "SELECT DISTINCT activity_date FROM learning_activities WHERE user_id = ? AND meaningful = 1 ORDER BY activity_date",
                 (user_id,))
    return [date.fromisoformat(r["activity_date"]) for r in rows]


def streak_info(db: sqlite3.Connection, user_id: int) -> dict[str, Any]:
    days = active_dates(db, user_id)
    today = user_today(db, user_id)
    s = set(days)
    # current streak: consecutive days ending today, or yesterday if today has no activity yet
    cursor = today if today in s else today - timedelta(days=1)
    current = 0
    while cursor in s:
        current += 1
        cursor -= timedelta(days=1)
    longest = run = 0
    prev = None
    for d in days:
        run = run + 1 if prev is not None and d - prev == timedelta(days=1) else 1
        longest = max(longest, run)
        prev = d
    return {"current": current, "longest": longest, "active_today": today in s,
            "days": [d.isoformat() for d in days if d >= today - timedelta(days=140)]}


# --- achievements -----------------------------------------------------------------------------

def _eligible(db: sqlite3.Connection, user_id: int, code: str) -> bool:
    if code == "first_steps":
        return bool(dbm.scalar(db, "SELECT COUNT(*) FROM lesson_progress WHERE user_id = ?", (user_id,)))
    if code == "mathematician":
        return bool(dbm.scalar(db, """SELECT COUNT(*) FROM chapters c JOIN subjects s ON s.id = c.subject_id
                                      WHERE s.user_id = ? AND c.status = 'completed'""", (user_id,)))
    if code == "perfectionist":
        return bool(dbm.scalar(db, "SELECT COUNT(*) FROM assessments WHERE user_id = ? AND status = 'submitted' AND score >= 0.999999", (user_id,)))
    if code == "consistency":
        return streak_info(db, user_id)["longest"] >= 7
    if code == "warm_up":
        return streak_info(db, user_id)["longest"] >= 3
    if code == "knowledge_seeker":
        return dbm.scalar(db, "SELECT COUNT(*) FROM lesson_progress WHERE user_id = ?", (user_id,)) >= 50
    if code == "comeback":
        return bool(dbm.scalar(db, """SELECT COUNT(*) FROM assessments p WHERE p.user_id = ? AND p.passed = 1 AND EXISTS
                                      (SELECT 1 FROM assessments f WHERE f.user_id = p.user_id AND f.chapter_id = p.chapter_id
                                       AND f.passed = 0 AND f.attempt_number < p.attempt_number)""", (user_id,)))
    if code == "master_of_algebra":
        total = dbm.scalar(db, "SELECT COUNT(*) FROM chapters c JOIN subjects s ON s.id = c.subject_id WHERE s.user_id = ?", (user_id,))
        done = dbm.scalar(db, "SELECT COUNT(*) FROM chapters c JOIN subjects s ON s.id = c.subject_id WHERE s.user_id = ? AND c.status = 'completed'", (user_id,))
        return total >= 2 and total == done
    if code == "recall_habit":
        return dbm.scalar(db, "SELECT COUNT(*) FROM review_sessions WHERE user_id = ? AND completed_at IS NOT NULL", (user_id,)) >= 5
    return False


def evaluate_achievements(db: sqlite3.Connection, user_id: int) -> list[dict[str, Any]]:
    unlocked = []
    owned = {r["achievement_id"] for r in dbm.q(db, "SELECT achievement_id FROM user_achievements WHERE user_id = ?", (user_id,))}
    for a in dbm.q(db, "SELECT * FROM achievements ORDER BY id"):
        if a["id"] in owned or not _eligible(db, user_id, a["code"]):
            continue
        dbm.execute(db, "INSERT INTO user_achievements (user_id, achievement_id, unlocked_at) VALUES (?,?,?)", (user_id, a["id"], clock.now_iso()))
        record(db, user_id, "achievement", a["xp_reward"], reward_key=f"ach:{a['code']}", ref_id=a["id"], meaningful=False)
        unlocked.append({"code": a["code"], "name": a["name"], "description": a["description"], "xp_reward": a["xp_reward"]})
    return unlocked


def snapshot(db: sqlite3.Connection, user_id: int) -> dict[str, Any]:
    return {"xp": total_xp(db, user_id), "level": level_info(total_xp(db, user_id))["level"]}


def finalize(db: sqlite3.Connection, user_id: int, before: dict[str, Any]) -> dict[str, Any]:
    """Evaluate achievements and describe what changed since `before` (returned to the client for toasts)."""
    achievements = evaluate_achievements(db, user_id)
    achievements += evaluate_achievements(db, user_id)  # achievements whose reward XP unlocks others (e.g. level-based)
    after = snapshot(db, user_id)
    return {"xp_gained": after["xp"] - before["xp"], "total_xp": after["xp"], "level": after["level"],
            "level_up": after["level"] > before["level"], "achievements": achievements,
            "streak": streak_info(db, user_id)["current"]}


def overview(db: sqlite3.Connection, user_id: int) -> dict[str, Any]:
    xp = total_xp(db, user_id)
    unlocked = {r["achievement_id"]: r["unlocked_at"] for r in dbm.q(db, "SELECT * FROM user_achievements WHERE user_id = ?", (user_id,))}
    achievements = [{"id": a["id"], "code": a["code"], "name": a["name"], "description": a["description"], "xp_reward": a["xp_reward"],
                     "unlocked_at": unlocked.get(a["id"])} for a in dbm.q(db, "SELECT * FROM achievements ORDER BY id")]
    return {"level": level_info(xp), "streak": streak_info(db, user_id), "achievements": achievements, "xp_rules": XP_RULES}
