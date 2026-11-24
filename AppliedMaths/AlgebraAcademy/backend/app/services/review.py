"""Daily review: a persisted, prioritised plan of retrieval exercises drawn from previously studied material.

Priority tiers (highest first), one exercise per topic per day:
    1 overdue / due today          spaced-repetition schedule says the topic must be reviewed
    2 frequently misunderstood     topics with weak/critical mastery or repeated lapses
    3 previously incorrect         the most recent answer on the topic was wrong
    4 approaching                  due within the next 3 days
    5 reinforcement                random mastered topics, so that strong knowledge does not decay unnoticed
The plan is stored in `review_items` the first time it is requested on a given day, so it survives restarts and
reloads and cannot be re-rolled.  At least one item is a conceptual question when any topic supports it.
"""
from __future__ import annotations

import random
import sqlite3
from datetime import date, timedelta
from typing import Any

from .. import clock
from .. import db as dbm
from ..errors import conflict, not_found
from . import gamification as gm
from . import generators, mastery, progress, srs, tracks
from .exercise_store import insert_exercise, load_exercise
from .exercises import _grade, solution_payload, view
from .source_exercises import candidates_for_topic

DEFAULT_GOAL = 6
REASON_LABELS = {"overdue": "Overdue review", "due": "Due today", "misunderstood": "Frequently misunderstood",
                 "previous_incorrect": "Previously incorrect", "upcoming": "Coming up soon", "reinforcement": "Reinforcement"}
TASK_ORDER = ["overdue", "due", "misunderstood", "previous_incorrect", "upcoming", "reinforcement"]


def daily_goal(db: sqlite3.Connection, user_id: int) -> int:
    return max(1, min(20, int(gm.user_prefs(db, user_id).get("daily_goal", DEFAULT_GOAL))))


def current_share(db: sqlite3.Connection, user_id: int) -> int:
    """Percentage (0-100) of the daily effort that goes to the Current Semester Track. Default 60 / 40."""
    try:
        return max(0, min(100, int(gm.user_prefs(db, user_id).get("current_share", 60))))
    except (TypeError, ValueError):
        return 60


def _balance(items: list[tuple[str, dict[str, Any]]], goal: int, share: int) -> list[tuple[str, dict[str, Any]]]:
    """Pick `goal` items. Overdue / due reviews always come first (whatever their track); the remaining slots are
    split between the tracks by `share` and back-filled from the other track when one runs out."""
    must = [x for x in items if x[0] in ("overdue", "due")][:goal]
    rest = [x for x in items if x not in must]
    slots = goal - len(must)
    if slots <= 0 or not rest:
        return must
    want_cur = round(slots * share / 100)
    cur = [x for x in rest if x[1].get("track") == tracks.CURRENT]
    fnd = [x for x in rest if x[1].get("track") != tracks.CURRENT]
    take_cur, take_fnd = cur[:want_cur], fnd[:slots - want_cur]
    short = slots - len(take_cur) - len(take_fnd)
    if short > 0:
        take_cur += cur[len(take_cur):len(take_cur) + short]
        short = slots - len(take_cur) - len(take_fnd)
    if short > 0:
        take_fnd += fnd[len(take_fnd):len(take_fnd) + short]
    picked = {id(x) for x in take_cur + take_fnd}
    return must + [x for x in rest if id(x) in picked]


def _candidates(db: sqlite3.Connection, user_id: int, today: date, rng: random.Random) -> list[tuple[str, dict[str, Any]]]:
    rows = dbm.q(db, """SELECT rs.*, t.title AS topic_title, t.chapter_id, t.skill_tags, c.title AS chapter_title, c.track AS track
                        FROM review_schedules rs JOIN topics t ON t.id = rs.topic_id JOIN chapters c ON c.id = t.chapter_id
                        JOIN subjects s ON s.id = c.subject_id WHERE rs.user_id = ? AND s.user_id = ?""", (user_id, user_id))
    by_topic = {r["topic_id"]: r for r in rows}
    ordered: list[tuple[str, dict[str, Any]]] = []
    seen: set[int] = set()

    def add(reason: str, topic: dict[str, Any]) -> None:
        if topic["topic_id"] not in seen:
            seen.add(topic["topic_id"])
            ordered.append((reason, topic))

    iso = today.isoformat()
    due = sorted([r for r in rows if r["next_review_date"] <= iso], key=lambda r: (r["next_review_date"], r["mastery_score"]))
    for r in due:
        add("overdue" if r["next_review_date"] < iso else "due", r)

    all_stats = mastery.all_topic_stats(db, user_id)
    weak = sorted([t for t in all_stats if t["is_weak"]], key=lambda t: t["mastery"])
    lapsing = [r for r in rows if r["lapses"] >= 2 and r["mastery_score"] < 0.8]
    for t in weak:
        add("misunderstood", {**by_topic.get(t["topic_id"], {}), "topic_id": t["topic_id"], "topic_title": t["title"],
                              "chapter_title": t["chapter_title"], "chapter_id": t["chapter_id"], "track": t["track"]})
    for r in lapsing:
        add("misunderstood", r)

    last_wrong = dbm.q(db, """SELECT a.topic_id, MAX(a.created_at) AS at FROM exercise_attempts a
                              WHERE a.user_id = ? AND a.is_correct = 0 AND a.context != 'assessment' AND a.created_at >= ?
                                AND a.created_at = (SELECT MAX(b.created_at) FROM exercise_attempts b WHERE b.user_id = a.user_id AND b.topic_id = a.topic_id)
                              GROUP BY a.topic_id ORDER BY at DESC""", (user_id, (clock.now() - timedelta(days=14)).isoformat(timespec="seconds")))
    info = {t["topic_id"]: t for t in all_stats}
    for w in last_wrong:
        t = info.get(w["topic_id"])
        if t:
            add("previous_incorrect", {**by_topic.get(t["topic_id"], {}), "topic_id": t["topic_id"], "topic_title": t["title"],
                                       "chapter_title": t["chapter_title"], "chapter_id": t["chapter_id"], "track": t["track"]})

    soon = (today + timedelta(days=3)).isoformat()
    for r in sorted([r for r in rows if iso < r["next_review_date"] <= soon], key=lambda r: r["next_review_date"]):
        add("upcoming", r)

    strong = [r for r in rows if r["mastery_score"] >= 0.85]
    rng.shuffle(strong)
    for r in strong:
        add("reinforcement", r)
    return ordered


def _difficulty_for(m: float, attempts: int) -> str:
    if attempts == 0 or m < 0.5:
        return "beginner"
    return "intermediate" if m < 0.8 else "advanced"


def _recent_fingerprints(db: sqlite3.Connection, user_id: int, topic_id: int) -> set[str]:
    rows = dbm.q(db, """SELECT e.fingerprint FROM exercises e JOIN exercise_attempts a ON a.exercise_id = e.id
                        WHERE a.user_id = ? AND e.topic_id = ? ORDER BY a.id DESC LIMIT 40""", (user_id, topic_id))
    return {r["fingerprint"] for r in rows}


def _question_for(db: sqlite3.Connection, user_id: int, topic_id: int, difficulty: str, category: str | None,
                  rng: random.Random) -> dict[str, Any] | None:
    topic = dbm.one(db, "SELECT * FROM topics WHERE id = ?", (topic_id,))
    tags = dbm.loads(topic["skill_tags"], [])
    avoid = _recent_fingerprints(db, user_id, topic_id)
    q = None
    if tags:
        for cat in ([category, None] if category else [None]):
            q = generators.generate_for_tags(tags, difficulty, rng.randrange(1, 10 ** 9), avoid=avoid, category=cat)
            if q is not None and q["type"] != "multi_step":
                break
            q = None
    if q is None:
        pool = [c for c in candidates_for_topic(db, topic_id, rng) if c["type"] != "proof" and c["fingerprint"] not in avoid]
        q = rng.choice(pool) if pool else None
    if q is not None:
        q["topic_id"] = topic_id
    return q


def _build(db: sqlite3.Connection, user_id: int, today: date) -> int:
    rng = random.Random(f"{user_id}:{today.isoformat()}")
    goal = daily_goal(db, user_id)
    chosen = _balance(_candidates(db, user_id, today, rng), goal, current_share(db, user_id))
    conceptual_at = None
    for idx in range(len(chosen) - 1, -1, -1):
        tags = dbm.loads(dbm.scalar(db, "SELECT skill_tags FROM topics WHERE id = ?", (chosen[idx][1]["topic_id"],)), [])
        if tags and generators.generators_for_tags(tags, category="conceptual"):
            conceptual_at = idx
            break
    created = 0
    for idx, (reason, t) in enumerate(chosen):
        stats = mastery.topic_stats(db, user_id, t["topic_id"])
        diff = _difficulty_for(stats["mastery"], stats["attempts"])
        q = _question_for(db, user_id, t["topic_id"], diff, "conceptual" if idx == conceptual_at else None, rng)
        if q is None:
            continue
        q["meta"] = {**q.get("meta", {}), "purpose": "review"}
        eid = insert_exercise(db, user_id, t["topic_id"], q, None, 0)
        snapshot = {"mastery": stats["mastery"], "interval_days": t.get("interval_days"), "next_review_date": t.get("next_review_date"),
                    "lapses": t.get("lapses"), "difficulty": diff}
        dbm.execute(db, """INSERT INTO review_items (user_id, review_date, topic_id, exercise_id, reason, snapshot) VALUES (?,?,?,?,?,?)""",
                    (user_id, today.isoformat(), t["topic_id"], eid, reason, dbm.dumps(snapshot)))
        created += 1
    if created:
        db.execute("INSERT OR IGNORE INTO review_sessions (user_id, review_date) VALUES (?,?)", (user_id, today.isoformat()))
    return created


def _item_view(db: sqlite3.Connection, user_id: int, row: dict[str, Any]) -> dict[str, Any]:
    _, q = load_exercise(db, user_id, row["exercise_id"])
    t = dbm.one(db, """SELECT t.title, c.title AS chapter_title, c.track AS track, w.week_number AS week_number
                       FROM topics t JOIN chapters c ON c.id = t.chapter_id LEFT JOIN weeks w ON w.id = c.week_id WHERE t.id = ?""",
                (row["topic_id"],))
    return {"id": row["id"], "topic_id": row["topic_id"], "topic_title": t["title"], "chapter_title": t["chapter_title"],
            "track": t["track"], "week_number": t["week_number"],
            "reason": row["reason"], "reason_label": REASON_LABELS.get(row["reason"], row["reason"]), "status": row["status"],
            "is_correct": None if row["is_correct"] is None else bool(row["is_correct"]), "question": view(q, row["exercise_id"]),
            "conceptual": q.get("category") == "conceptual"}


def get_plan(db: sqlite3.Connection, user_id: int) -> dict[str, Any]:
    today = gm.user_today(db, user_id)
    iso = today.isoformat()
    items = dbm.q(db, "SELECT * FROM review_items WHERE user_id = ? AND review_date = ? ORDER BY id", (user_id, iso))
    if not items:
        _build(db, user_id, today)
        items = dbm.q(db, "SELECT * FROM review_items WHERE user_id = ? AND review_date = ? ORDER BY id", (user_id, iso))
    views = [_item_view(db, user_id, r) for r in items]
    session = dbm.one(db, "SELECT * FROM review_sessions WHERE user_id = ? AND review_date = ?", (user_id, iso))
    answered = sum(1 for v in views if v["status"] == "answered")
    tasks = []
    for reason in TASK_ORDER:
        group = [v for v in views if v["reason"] == reason]
        if group:
            tasks.append({"key": reason, "label": f"{len(group)} × {REASON_LABELS[reason].lower()}", "total": len(group),
                          "done": sum(1 for v in group if v["status"] == "answered")})
    conceptual = [v for v in views if v["conceptual"]]
    if conceptual:
        tasks.append({"key": "conceptual", "label": "1 conceptual understanding question", "total": 1,
                      "done": 1 if any(v["status"] == "answered" for v in conceptual) else 0})
    frontier = None
    for track in (tracks.CURRENT, tracks.FOUNDATION):  # the current semester is the first priority for a new lesson
        frontier = tracks.frontier_chapter(db, user_id, track)
        if frontier:
            break
    new_lesson = None
    if frontier:
        prog = progress.chapter_progress(db, user_id, frontier["id"])
        if prog["next_lesson_id"]:
            lesson = dbm.one(db, "SELECT id, title FROM lessons WHERE id = ?", (prog["next_lesson_id"],))
            done_today = dbm.scalar(db, "SELECT COUNT(*) FROM learning_activities WHERE user_id = ? AND activity_date = ? AND activity_type LIKE 'lesson_%'",
                                    (user_id, iso))
            new_lesson = {"lesson_id": lesson["id"], "title": lesson["title"], "chapter_id": frontier["id"], "done": bool(done_today)}
            tasks.append({"key": "new_lesson", "label": f"1 new lesson: {lesson['title']}", "total": 1, "done": 1 if done_today else 0,
                          "lesson_id": lesson["id"]})
    counts = srs.due_counts(db, user_id, today)
    empty = None
    if not views:
        empty = ("Nothing to review yet. Pass a chapter's Mini ZH to put its topics into your spaced-repetition schedule."
                 if counts["enrolled"] == 0 else "No topics are due today. Come back tomorrow or practise a weak topic.")
    return {"date": iso, "goal": daily_goal(db, user_id), "items": views, "answered": answered, "total": len(views),
            "completed": bool(session and session["completed_at"]), "tasks": tasks, "new_lesson": new_lesson,
            "due": counts, "xp_reward": gm.XP_RULES["daily_review"], "empty_reason": empty}


def answer_item(db: sqlite3.Connection, user_id: int, item_id: int, submission: dict[str, Any], hints_used: int = 0,
                duration: int = 0) -> dict[str, Any]:
    item = dbm.one(db, "SELECT * FROM review_items WHERE id = ? AND user_id = ?", (item_id, user_id))
    if not item:
        raise not_found("Review item")
    if item["status"] == "answered":
        raise conflict("This review question was already answered.", "already_answered")
    row, q = load_exercise(db, user_id, item["exercise_id"])
    g = _grade(q, submission)
    before = gm.snapshot(db, user_id)
    today = gm.user_today(db, user_id)
    progress.record_attempt(db, user_id, item["topic_id"], row["id"], "review", item_id, submission, g.correct, g.score, hints_used,
                            False, q["difficulty"], duration)
    stats = mastery.topic_stats(db, user_id, item["topic_id"])
    easy = g.correct and hints_used == 0 and stats["mastery"] >= 0.85 and q["difficulty"] == "advanced"
    quality = srs.quality_from(g.correct, g.score, hints_used, False, easy)
    state = srs.apply_review(db, user_id, item["topic_id"], quality, today, stats["mastery"])
    db.execute("UPDATE review_items SET status = 'answered', is_correct = ?, answered_at = ? WHERE id = ?",
               (1 if g.correct else 0, clock.now_iso(), item_id))
    gm.record(db, user_id, "review_item", 0, ref_id=item_id, duration_seconds=min(duration or 0, 3600))
    remaining = dbm.scalar(db, "SELECT COUNT(*) FROM review_items WHERE user_id = ? AND review_date = ? AND status = 'pending'",
                           (user_id, item["review_date"]))
    completed = False
    if remaining == 0:
        db.execute("UPDATE review_sessions SET completed_at = ? WHERE user_id = ? AND review_date = ? AND completed_at IS NULL",
                   (clock.now_iso(), user_id, item["review_date"]))
        day_tracks = [r["track"] for r in dbm.q(db, """SELECT c.track FROM review_items ri JOIN topics t ON t.id = ri.topic_id
                                                      JOIN chapters c ON c.id = t.chapter_id WHERE ri.user_id = ? AND ri.review_date = ?""",
                                                (user_id, item["review_date"]))]
        main_track = max(set(day_tracks), key=day_tracks.count) if day_tracks else None
        gm.record(db, user_id, "daily_review", gm.XP_RULES["daily_review"], reward_key=f"review:{item['review_date']}", track=main_track)
        completed = True
    events = gm.finalize(db, user_id, before)
    return {"result": g.as_dict(), "solution": solution_payload(q), "schedule": {"next_review_date": state["next_review_date"],
            "interval_days": state["interval_days"], "ease_factor": state["ease_factor"], "quality": quality},
            "mastery": mastery.topic_stats(db, user_id, item["topic_id"]), "session_completed": completed, "remaining": remaining,
            "events": events}
