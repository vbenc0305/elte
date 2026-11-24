"""Mini ZH: composition, resumable attempts, grading, pass/fail logic and history.

Rules (see docs/ARCHITECTURE.md):
* 10 questions (configurable), difficulty mix 3 beginner / 4 intermediate / 3 advanced, topics covered round-robin.
* Unlocking requires all regular lessons of the chapter; after a failed attempt the 5 remedial lessons must be completed.
* A retake is composed from fresh questions: fingerprints of every earlier attempt of the chapter are avoided.
* score >= 80% passes: chapter completed, +50 XP (+25 for a perfect score), topics enter the SRS, next chapter unlocks.
* score < 80%: weak topics are analysed, exactly five remedial lessons are generated and the weak topics return to the
  short-term review queue.
"""
from __future__ import annotations

import random
import secrets
import sqlite3
from collections import Counter
from typing import Any

from .. import clock
from .. import db as dbm
from ..config import MINI_ZH_DIFFICULTY_MIX, MINI_ZH_QUESTION_COUNT, PASS_THRESHOLD
from ..errors import AppError, conflict, not_found, unprocessable
from . import gamification as gm
from . import generators, mastery, progress, remedial, srs, tracks
from .mathcheck import MathParseError
from .questions import NeedsClarification, answer_display, describe_submission, grade, public_view
from .source_exercises import candidates_for_topic

MIN_QUESTIONS = 5


# --- helpers ---------------------------------------------------------------------------------------

def _topics(db: sqlite3.Connection, chapter_id: int) -> list[dict[str, Any]]:
    return dbm.q(db, "SELECT * FROM topics WHERE chapter_id = ? ORDER BY order_index", (chapter_id,))


def _previous_fingerprints(db: sqlite3.Connection, user_id: int, chapter_id: int) -> set[str]:
    fps: set[str] = set()
    for r in dbm.q(db, "SELECT questions FROM assessments WHERE user_id = ? AND chapter_id = ?", (user_id, chapter_id)):
        fps.update(q["fingerprint"] for q in dbm.loads(r["questions"], []))
    return fps


# --- composition ---------------------------------------------------------------------------------

def compose(db: sqlite3.Connection, topics: list[dict[str, Any]], seed: int, avoid: set[str],
            count: int = MINI_ZH_QUESTION_COUNT, mix: dict[str, int] | None = None) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    mix = mix or MINI_ZH_DIFFICULTY_MIX
    total_mix = sum(mix.values())
    slots: list[str] = []
    for d in ("beginner", "intermediate", "advanced"):
        slots += [d] * round(mix[d] * count / total_mix)
    while len(slots) < count:
        slots.append("intermediate")
    slots = slots[:count]

    infos = []
    for t in topics:
        tags = dbm.loads(t["skill_tags"], [])
        src = candidates_for_topic(db, t["id"], random.Random(seed + t["id"]))
        if tags or src:
            infos.append({"topic": t, "tags": tags, "src": src})
    if not infos:
        raise unprocessable("This chapter has no material from which a Mini ZH can be composed.", "no_material")
    rng.shuffle(infos)

    used: set[str] = set(avoid)
    chosen: list[dict[str, Any]] = []
    type_count: Counter[str] = Counter()
    cat_count: Counter[str] = Counter()
    proofs = 0
    for k, diff in enumerate(slots):
        picked = None
        for strict in (True, False):  # first look for an exact difficulty match in any topic, then relax
            for shift in range(len(infos)):
                info = infos[(k + shift) % len(infos)]
                cands: list[dict[str, Any]] = []
                if info["tags"]:
                    for _ in range(8):
                        q = generators.generate_for_tags(info["tags"], diff, rng.randrange(1, 10 ** 9), avoid=used)
                        if q is not None and q["type"] != "multi_step":
                            cands.append(q)
                ok_difficulties = {"beginner": ("beginner",), "intermediate": ("beginner", "intermediate"),
                                   "advanced": ("intermediate", "advanced")}[diff]
                cands += [q for q in info["src"] if q["fingerprint"] not in used and q["difficulty"] in ok_difficulties]
                cands = [q for q in cands if not (q["type"] == "proof" and (proofs >= 1 or diff == "beginner"))]
                if strict:
                    cands = [q for q in cands if q["difficulty"] == diff]
                seen_fp: set[str] = set()
                uniq = []
                for q in cands:
                    if q["fingerprint"] not in seen_fp:
                        seen_fp.add(q["fingerprint"])
                        uniq.append(q)
                if not uniq:
                    continue
                rng.shuffle(uniq)
                uniq.sort(key=lambda q: (type_count[q["type"]] * 2 + cat_count[q["category"]] + (1 if q["difficulty"] != diff else 0)))
                picked = (info, uniq[0])
                break
            if picked:
                break
        if picked is None:
            continue
        info, q = picked
        q = {**q, "topic_id": info["topic"]["id"]}
        used.add(q["fingerprint"])
        type_count[q["type"]] += 1
        cat_count[q["category"]] += 1
        proofs += 1 if q["type"] == "proof" else 0
        chosen.append(q)
    if len(chosen) < MIN_QUESTIONS:
        raise unprocessable("Not enough exercisable material in this chapter to compose a Mini ZH (needs at least "
                            f"{MIN_QUESTIONS} questions). Import more detailed lecture notes.", "not_enough_material")
    return chosen


# --- state / eligibility ---------------------------------------------------------------------------

def _attempts(db: sqlite3.Connection, user_id: int, chapter_id: int) -> list[dict[str, Any]]:
    return dbm.q(db, "SELECT * FROM assessments WHERE user_id = ? AND chapter_id = ? ORDER BY attempt_number", (user_id, chapter_id))


def remedial_state(db: sqlite3.Connection, user_id: int, chapter_id: int) -> dict[str, Any] | None:
    """Remedial lessons belonging to the latest failed attempt (None if the last attempt did not fail)."""
    last = next((a for a in reversed(_attempts(db, user_id, chapter_id)) if a["status"] == "submitted"), None)
    if not last or last["passed"]:
        return None
    done = progress.completed_lesson_ids(db, user_id, chapter_id)
    lessons = dbm.q(db, "SELECT id, title, topic_id, order_index FROM lessons WHERE assessment_id = ? AND lesson_type = 'remedial' ORDER BY order_index",
                    (last["id"],))
    for l in lessons:
        l["completed"] = l["id"] in done
    return {"assessment_id": last["id"], "lessons": lessons, "done": sum(1 for l in lessons if l["completed"]), "total": len(lessons)}


def state(db: sqlite3.Connection, user_id: int, chapter_id: int) -> dict[str, Any]:
    chapter = progress.owned_chapter(db, user_id, chapter_id)
    week_number = dbm.scalar(db, "SELECT week_number FROM weeks WHERE id = ?", (chapter["week_id"],)) if chapter["week_id"] else None
    attempts = _attempts(db, user_id, chapter_id)
    reasons: list[str] = []
    if chapter["status"] == "locked":
        reasons.append("This chapter is locked: pass the previous chapter's Mini ZH first.")
    if chapter["status"] == "completed":
        reasons.append("This chapter is already completed.")
    regular = progress.chapter_lessons(db, user_id, chapter_id, include_remedial=False)
    missing = [l for l in regular if not l["completed"]]
    if missing:
        reasons.append(f"Complete all lessons first ({len(missing)} remaining).")
    rem = remedial_state(db, user_id, chapter_id)
    if rem and rem["done"] < rem["total"]:
        reasons.append(f"Complete the {rem['total']} remedial lessons first ({rem['total'] - rem['done']} remaining).")
    in_progress = next((a for a in attempts if a["status"] == "in_progress"), None)
    submitted = [a for a in attempts if a["status"] == "submitted"]
    return {"chapter_id": chapter_id, "chapter_title": chapter["title"], "chapter_status": chapter["status"],
            "track": chapter["track"], "week_number": week_number,
            "eligible": not reasons, "reasons": reasons, "in_progress_id": in_progress["id"] if in_progress else None,
            "attempt_count": len(submitted), "best_score": max((a["score"] for a in submitted), default=None),
            "last_score": submitted[-1]["score"] if submitted else None, "passed": any(a["passed"] for a in submitted),
            "remedial": rem, "pass_threshold": PASS_THRESHOLD, "question_count": MINI_ZH_QUESTION_COUNT}


# --- start / resume -------------------------------------------------------------------------------------

def _public(db: sqlite3.Connection, row: dict[str, Any]) -> dict[str, Any]:
    qs = dbm.loads(row["questions"], [])
    titles = {t["id"]: t["title"] for t in _topics(db, row["chapter_id"])}
    return {"id": row["id"], "chapter_id": row["chapter_id"], "attempt_number": row["attempt_number"], "status": row["status"],
            "created_at": row["created_at"], "pass_threshold": PASS_THRESHOLD,
            "answers": dbm.loads(row["answers"], {}),
            "questions": [{"index": i, "topic_id": q["topic_id"], "topic_title": titles.get(q["topic_id"], ""), **public_view(q)}
                          for i, q in enumerate(qs)]}


def start(db: sqlite3.Connection, user_id: int, chapter_id: int) -> dict[str, Any]:
    st = state(db, user_id, chapter_id)
    if st["in_progress_id"]:
        return _public(db, dbm.one(db, "SELECT * FROM assessments WHERE id = ?", (st["in_progress_id"],)))
    if not st["eligible"]:
        raise conflict(" ".join(st["reasons"]), "zh_not_available")
    seed = secrets.randbelow(10 ** 9)
    questions = compose(db, _topics(db, chapter_id), seed, _previous_fingerprints(db, user_id, chapter_id))
    number = st["attempt_count"] + 1
    aid = dbm.execute(db, """INSERT INTO assessments (user_id, chapter_id, attempt_number, status, seed, questions, created_at)
                             VALUES (?,?,?,?,?,?,?)""", (user_id, chapter_id, number, "in_progress", seed, dbm.dumps(questions), clock.now_iso()))
    return _public(db, dbm.one(db, "SELECT * FROM assessments WHERE id = ?", (aid,)))


def _owned(db: sqlite3.Connection, user_id: int, assessment_id: int) -> dict[str, Any]:
    row = dbm.one(db, "SELECT * FROM assessments WHERE id = ? AND user_id = ?", (assessment_id, user_id))
    if not row:
        raise not_found("Assessment")
    return row


def get_public(db: sqlite3.Connection, user_id: int, assessment_id: int) -> dict[str, Any]:
    row = _owned(db, user_id, assessment_id)
    if row["status"] == "submitted":
        return result(db, user_id, assessment_id)
    return _public(db, row)


def save_answers(db: sqlite3.Connection, user_id: int, assessment_id: int, answers: dict[str, Any]) -> None:
    row = _owned(db, user_id, assessment_id)
    if row["status"] != "in_progress":
        raise conflict("This attempt was already submitted.", "already_submitted")
    merged = {**dbm.loads(row["answers"], {}), **answers}
    db.execute("UPDATE assessments SET answers = ? WHERE id = ?", (dbm.dumps(merged), assessment_id))


def check_readable(db: sqlite3.Connection, user_id: int, assessment_id: int, index: int, submission: dict[str, Any]) -> dict[str, Any]:
    """Tell the student whether an answer can be read, without revealing whether it is correct."""
    row = _owned(db, user_id, assessment_id)
    qs = dbm.loads(row["questions"], [])
    if not 0 <= index < len(qs):
        raise not_found("Question")
    try:
        grade(qs[index], submission)
    except NeedsClarification as exc:
        return {"readable": False, "message": str(exc)}
    except MathParseError as exc:
        return {"readable": False, "message": str(exc)}
    return {"readable": True, "message": ""}


# --- submit -------------------------------------------------------------------------------------

def _is_blank(sub: Any) -> bool:
    if not isinstance(sub, dict) or not sub:
        return True
    return all(v is None or v == "" or v == [] for v in sub.values())


def submit(db: sqlite3.Connection, user_id: int, assessment_id: int, answers: dict[str, Any], force: bool = False,
           duration: int = 0) -> dict[str, Any]:
    row = _owned(db, user_id, assessment_id)
    if row["status"] != "in_progress":
        raise conflict("This attempt was already submitted.", "already_submitted")
    questions = dbm.loads(row["questions"], [])
    merged = {**dbm.loads(row["answers"], {}), **answers}
    titles = {t["id"]: t["title"] for t in _topics(db, row["chapter_id"])}

    graded: list[Any] = []
    unanswered, unreadable = [], []
    for i, q in enumerate(questions):
        sub = merged.get(str(i))
        if _is_blank(sub) or (q["type"] == "true_false" and sub.get("value") is None):
            unanswered.append(i)
            graded.append(None)
            continue
        try:
            graded.append(grade(q, sub))
        except (NeedsClarification, MathParseError) as exc:
            unreadable.append({"index": i, "message": str(exc)})
            graded.append(None)
    if (unanswered or unreadable) and not force:
        raise AppError(422, "needs_attention",
                       "Some answers are missing or could not be read. Fix them, or submit anyway to count them as wrong.",
                       {"unanswered": unanswered, "unreadable": unreadable})

    unreadable_idx = {u["index"] for u in unreadable}
    results = []
    total = 0.0
    before = gm.snapshot(db, user_id)
    for i, (q, g) in enumerate(zip(questions, graded)):
        sub = merged.get(str(i))
        score = g.score if g else 0.0
        correct = bool(g and g.correct)
        total += score
        results.append({"index": i, "topic_id": q["topic_id"], "topic_title": titles.get(q["topic_id"], ""), "difficulty": q["difficulty"],
                        "type": q["type"], "category": q.get("category"), "prompt": q["prompt"], "correct": correct, "score": round(score, 4),
                        "feedback": g.feedback if g else ("Could not be read." if i in unreadable_idx else "Not answered."),
                        "unreadable": i in unreadable_idx, "unanswered": i in unanswered,
                        "needs_review": bool(g and g.needs_review), "details": g.details if g else [],
                        "your_answer": describe_submission(q, sub), "answer": answer_display(q), "explanation": q.get("explanation", ""),
                        "source_reference": q.get("source_reference")})
        progress.record_attempt(db, user_id, q["topic_id"], None, "assessment", assessment_id, sub or {}, correct, score, 0, False,
                                q["difficulty"], 0)
    n = max(1, len(questions))
    final = round(total / n, 4)
    passed = final + 1e-9 >= PASS_THRESHOLD

    topic_scores: dict[int, list[float]] = {}
    for r in results:
        topic_scores.setdefault(r["topic_id"], []).append(r["score"])
    weak = []
    for tid, scores in topic_scores.items():
        frac = sum(scores) / len(scores)
        if frac < 0.75 or any(s < 0.5 for s in scores):
            weak.append({"topic_id": tid, "title": titles.get(tid, ""), "accuracy": round(frac, 3), "missed": sum(1 for s in scores if s < 0.5),
                         "asked": len(scores)})
    weak.sort(key=lambda w: (w["accuracy"], -w["missed"]))
    if not passed and not weak:  # failed overall but spread thin: take the weakest topic(s)
        for tid, scores in sorted(topic_scores.items(), key=lambda kv: sum(kv[1]) / len(kv[1]))[:2]:
            weak.append({"topic_id": tid, "title": titles.get(tid, ""), "accuracy": round(sum(scores) / len(scores), 3),
                         "missed": sum(1 for s in scores if s < 0.5), "asked": len(scores)})

    db.execute("""UPDATE assessments SET status = 'submitted', score = ?, passed = ?, results = ?, weak_topics = ?, answers = ?,
                  submitted_at = ? WHERE id = ?""",
               (final, 1 if passed else 0, dbm.dumps(results), dbm.dumps(weak), dbm.dumps(merged), clock.now_iso(), assessment_id))
    today = gm.user_today(db, user_id)
    chapter = progress.owned_chapter(db, user_id, row["chapter_id"])
    gm.record(db, user_id, "mini_zh", 0, ref_id=assessment_id, duration_seconds=min(duration or 0, 7200))
    extra: dict[str, Any] = {}
    if passed:
        db.execute("UPDATE chapters SET status = 'completed', completion_date = ? WHERE id = ?", (clock.now_iso(), chapter["id"]))
        gm.record(db, user_id, "mini_zh_pass", gm.XP_RULES["zh_pass"], reward_key=f"zh_pass:{chapter['id']}", ref_id=assessment_id)
        if final >= 0.999999:
            gm.record(db, user_id, "mini_zh_perfect", gm.XP_RULES["zh_perfect_bonus"], reward_key=f"zh_perfect:{chapter['id']}", ref_id=assessment_id)
        topic_ids = [t["id"] for t in _topics(db, chapter["id"])]
        srs.enroll_topics(db, user_id, topic_ids, today)
        for tid in topic_ids:
            mastery.sync_schedule(db, user_id, tid)
        progress.refresh_chapter_statuses(db, user_id, chapter["subject_id"])
        nxt = tracks.next_open_chapter(db, chapter["subject_id"], chapter["track"])  # the next chapter *of the same track*
        extra["next_chapter"] = {"id": nxt["id"], "title": nxt["title"], "status": nxt["status"]} if nxt else None
    else:
        srs.enroll_topics(db, user_id, [w["topic_id"] for w in weak], today, lapse=True)
        lessons = remedial.build(db, user_id, assessment_id, row["chapter_id"], results, weak)
        extra["remedial_lessons"] = lessons
        progress.refresh_chapter_statuses(db, user_id, chapter["subject_id"])
    events = gm.finalize(db, user_id, before)
    out = result(db, user_id, assessment_id)
    out["events"] = events
    out.update(extra)
    return out


# --- results / history ---------------------------------------------------------------------------

def result(db: sqlite3.Connection, user_id: int, assessment_id: int) -> dict[str, Any]:
    row = _owned(db, user_id, assessment_id)
    if row["status"] != "submitted":
        raise conflict("This attempt has not been submitted yet.", "not_submitted")
    history = [a for a in _attempts(db, user_id, row["chapter_id"]) if a["status"] == "submitted"]
    prev = next((a for a in reversed(history) if a["attempt_number"] < row["attempt_number"]), None)
    results = dbm.loads(row["results"], [])
    rem = None
    if not row["passed"]:
        lessons = dbm.q(db, "SELECT id, title, topic_id FROM lessons WHERE assessment_id = ? AND lesson_type = 'remedial' ORDER BY order_index", (assessment_id,))
        done = progress.completed_lesson_ids(db, user_id, row["chapter_id"])
        rem = [{**l, "completed": l["id"] in done} for l in lessons]
    return {"id": row["id"], "chapter_id": row["chapter_id"], "attempt_number": row["attempt_number"], "status": "submitted",
            "score": row["score"], "passed": bool(row["passed"]), "pass_threshold": PASS_THRESHOLD, "submitted_at": row["submitted_at"],
            "results": results, "weak_topics": dbm.loads(row["weak_topics"], []), "remedial_lessons": rem,
            "previous_score": prev["score"] if prev else None,
            "improvement": round(row["score"] - prev["score"], 4) if prev else None,
            "self_assessed_count": sum(1 for r in results if r["needs_review"]),
            "correct_count": sum(1 for r in results if r["correct"]), "question_count": len(results)}


def history(db: sqlite3.Connection, user_id: int, chapter_id: int | None = None, track: str | None = None) -> list[dict[str, Any]]:
    """Submitted Mini ZH attempts, optionally for one chapter or one learning track (each track has its own history)."""
    sql = """SELECT a.id, a.chapter_id, c.title AS chapter_title, c.track AS track, w.week_number AS week_number, a.attempt_number,
                    a.score, a.passed, a.submitted_at, a.weak_topics
             FROM assessments a JOIN chapters c ON c.id = a.chapter_id LEFT JOIN weeks w ON w.id = c.week_id
             WHERE a.user_id = ? AND a.status = 'submitted'"""
    params: list[Any] = [user_id]
    if chapter_id:
        sql += " AND a.chapter_id = ?"
        params.append(chapter_id)
    if track:
        sql += " AND c.track = ?"
        params.append(track)
    rows = dbm.q(db, sql + " ORDER BY c.track DESC, COALESCE(w.week_number, 0), c.order_index, a.attempt_number", params)
    prev: dict[int, float] = {}
    for r in rows:
        r["weak_topics"] = dbm.loads(r.pop("weak_topics"), [])
        r["passed"] = bool(r["passed"])
        r["improvement"] = round(r["score"] - prev[r["chapter_id"]], 4) if r["chapter_id"] in prev else None
        prev[r["chapter_id"]] = r["score"]
    return rows


def overview(db: sqlite3.Connection, user_id: int, subject_id: int | None = None, track: str | None = None) -> list[dict[str, Any]]:
    """One card per chapter for the Assessments page (Foundation chapters first, each track in learning order)."""
    sql = "SELECT c.id FROM chapters c JOIN subjects s ON s.id = c.subject_id LEFT JOIN weeks w ON w.id = c.week_id WHERE s.user_id = ?"
    params: list[Any] = [user_id]
    if subject_id:
        sql += " AND s.id = ?"
        params.append(subject_id)
    if track:
        sql += " AND c.track = ?"
        params.append(track)
    return [state(db, user_id, r["id"]) for r in dbm.q(db, sql + " ORDER BY c.track DESC, COALESCE(w.week_number, 0), c.order_index", params)]


