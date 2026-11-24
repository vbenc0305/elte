"""End-to-end test of the Definition-of-Done workflow of the product specification (section 16)."""
from __future__ import annotations

import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import clock
from app import db as dbm
from app.main import create_app
from app.services.exercise_store import row_to_question
from app.services.questions import reference_submission

from .helpers import wrong_submission


class Student:
    def __init__(self, client: TestClient, settings):
        self.c, self.settings = client, settings

    def db(self) -> sqlite3.Connection:
        return dbm.connect(self.settings.database_path)

    def exercise_question(self, exercise_id: int):
        with self.db() as conn:
            return row_to_question(dbm.one(conn, "SELECT * FROM exercises WHERE id = ?", (exercise_id,)))

    def do_lesson(self, lesson_id: int, correct: bool = True) -> dict:
        lesson = self.c.get(f"/api/lessons/{lesson_id}").json()
        if lesson["completes_by"] == "reading":
            r = self.c.post(f"/api/lessons/{lesson_id}/complete", json={"seconds": 60})
            assert r.status_code == 200, r.text
            return lesson
        for e in lesson["exercises"]:
            q = self.exercise_question(e["id"])
            sub = reference_submission(q) if correct else wrong_submission(q)
            r = self.c.post(f"/api/exercises/{e['id']}/attempt", json={"submission": sub, "duration_seconds": 20})
            assert r.status_code == 200, r.text
            assert r.json()["result"]["correct"] is correct, (q["type"], q["prompt"][:80], r.json())
        return lesson

    def finish_chapter_lessons(self, chapter_id: int) -> None:
        ch = self.c.get(f"/api/chapters/{chapter_id}").json()
        for l in ch["lessons"]:
            if l["lesson_type"] != "remedial" and not l["completed"]:
                self.do_lesson(l["id"])

    def take_zh(self, chapter_id: int, correct_count: int | None = None) -> dict:
        r = self.c.post(f"/api/chapters/{chapter_id}/assessment/start")
        assert r.status_code == 200, r.text
        a = r.json()["assessment"]
        with self.db() as conn:
            qs = dbm.loads(dbm.scalar(conn, "SELECT questions FROM assessments WHERE id = ?", (a["id"],)))
        n_correct = len(qs) if correct_count is None else correct_count
        answers = {}
        for i, q in enumerate(qs):
            answers[str(i)] = reference_submission(q) if i < n_correct else wrong_submission(q)
        r = self.c.post(f"/api/assessments/{a['id']}/submit", json={"answers": answers, "force": False})
        assert r.status_code == 200, r.text
        out = r.json()
        out["_questions"] = qs
        return out


@pytest.fixture
def student(client, settings):
    r = client.post("/api/auth/register", json={"username": "ada", "email": "ada@example.com", "password": "correct-horse-1"})
    assert r.status_code == 201
    return Student(client, settings)


def path(student: Student) -> list[dict]:
    return student.c.get("/api/path").json()["chapters"]


def test_full_learning_workflow(student: Student, settings):
    c = student.c

    # 1-3. open the app, import lecture material, review the generated chapters
    imported = c.post("/api/materials/samples", json={})
    assert imported.status_code == 201, imported.text
    chapters = path(student)
    assert len(chapters) == 4
    assert [ch["status"] for ch in chapters] == ["available", "locked", "locked", "locked"]
    ch1, ch2 = chapters[0], chapters[1]
    docs = c.get("/api/materials").json()["documents"]
    assert all(d["is_sample"] for d in docs) and len(docs) == 4

    # a locked chapter cannot be studied or examined
    locked_lesson = c.get(f"/api/chapters/{ch2['id']}").json()["lessons"][0]["id"]
    assert c.get(f"/api/lessons/{locked_lesson}").status_code == 409
    assert c.post(f"/api/chapters/{ch2['id']}/assessment/start").status_code == 409
    # the Mini ZH is also unavailable before all lessons are done
    assert c.post(f"/api/chapters/{ch1['id']}/assessment/start").status_code == 409

    # 5-7. theory, guided and independent practice
    detail = c.get(f"/api/chapters/{ch1['id']}").json()
    types = [l["lesson_type"] for l in detail["lessons"]]
    assert types.count("theory") >= 4 and types.count("guided") >= 1 and types.count("practice") == 3 and types.count("summary") == 1
    first_theory = next(l for l in detail["lessons"] if l["lesson_type"] == "theory")
    theory = c.get(f"/api/lessons/{first_theory['id']}").json()
    assert any(s["kind"] == "source" and s["source_reference"]["page"] for s in theory["content"]["sections"])
    assert any(s["kind"] == "supplement" for s in theory["content"]["sections"])  # supplementary material is labelled
    xp0 = c.get("/api/gamification").json()["level"]["xp"]
    student.do_lesson(first_theory["id"])
    assert c.get("/api/gamification").json()["level"]["xp"] == xp0 + 10 + 10  # 10 XP lesson + 10 XP First Steps achievement
    again = c.post(f"/api/lessons/{first_theory['id']}/complete", json={"seconds": 5}).json()["events"]
    assert again["xp_gained"] == 0  # no XP farming
    student.finish_chapter_lessons(ch1["id"])
    assert c.get(f"/api/chapters/{ch1['id']}").json()["progress"]["percent"] == 100

    # 8-9. first Mini ZH: fail with 6/10 -> five remedial lessons, chapter 2 stays locked
    fail = student.take_zh(ch1["id"], correct_count=6)
    assert fail["passed"] is False and abs(fail["score"] - 0.6) < 1e-6
    assert len(fail["remedial_lessons"]) == 5
    assert fail["weak_topics"]
    assert path(student)[1]["status"] == "locked"
    st = c.get(f"/api/chapters/{ch1['id']}/assessment").json()["state"]
    assert st["eligible"] is False and st["remedial"]["total"] == 5
    assert c.post(f"/api/chapters/{ch1['id']}/assessment/start").status_code == 409
    # weak topics entered the review system with a one-day interval
    with student.db() as conn:
        assert dbm.scalar(conn, "SELECT COUNT(*) FROM review_schedules") >= 1

    # remedial lessons: each has an own angle; completing all five pays 30 XP once
    xp_before = c.get("/api/gamification").json()["level"]["xp"]
    angles = set()
    for l in fail["remedial_lessons"]:
        lesson = student.do_lesson(l["id"], correct=True)
        angles.add(lesson["content"]["angle"])
        assert lesson["content"]["weakness"]["topic"]
    assert angles == {"concept", "worked", "misconceptions", "practice", "mixed"}
    xp_after = c.get("/api/gamification").json()["level"]["xp"]
    assert xp_after - xp_before >= 30

    # 10-12. retake: different questions, same difficulty mix; pass -> chapter completed, next unlocked
    retake = student.take_zh(ch1["id"])
    assert retake["attempt_number"] == 2 and retake["passed"] is True and retake["score"] == 1.0
    fp1 = {q["fingerprint"] for q in fail["_questions"]}
    fp2 = {q["fingerprint"] for q in retake["_questions"]}
    assert not (fp1 & fp2), "retake must not reuse questions"
    mix = lambda qs: sorted(q["difficulty"] for q in qs)
    assert mix(fail["_questions"]) == mix(retake["_questions"])
    assert retake["improvement"] == pytest.approx(0.4)
    chapters = path(student)
    assert chapters[0]["status"] == "completed" and chapters[1]["status"] == "available"
    names = {a["name"] for a in c.get("/api/gamification").json()["achievements"] if a["unlocked_at"]}
    assert {"First Steps", "Mathematician", "Perfectionist", "Comeback"} <= names
    hist = c.get("/api/assessments/history").json()["attempts"]
    assert [h["attempt_number"] for h in hist] == [1, 2] and [h["passed"] for h in hist] == [False, True]

    # 13. completed material entered the spaced repetition schedule
    with student.db() as conn:
        topic_count = dbm.scalar(conn, "SELECT COUNT(*) FROM topics WHERE chapter_id = ?", (ch1["id"],))
        enrolled = dbm.scalar(conn, "SELECT COUNT(*) FROM review_schedules rs JOIN topics t ON t.id = rs.topic_id WHERE t.chapter_id = ?", (ch1["id"],))
    assert enrolled == topic_count

    # nothing is *due* on the day of enrolment, but tomorrow there is a personalised review
    today_plan = c.get("/api/review/today").json()
    assert not [i for i in today_plan["items"] if i["reason"] in ("overdue", "due")]
    assert today_plan["due"]["due"] == 0 and today_plan["due"]["enrolled"] == enrolled
    clock.advance(days=1)
    plan = c.get("/api/review/today").json()
    assert plan["total"] > 0 and plan["empty_reason"] is None
    assert any(i["conceptual"] for i in plan["items"])
    assert all(i["reason"] in ("overdue", "due", "misunderstood", "previous_incorrect", "upcoming", "reinforcement") for i in plan["items"])
    assert c.get("/api/review/today").json()["items"][0]["id"] == plan["items"][0]["id"]  # plan is persisted, not re-rolled
    xp_before = c.get("/api/gamification").json()["level"]["xp"]
    for item in plan["items"]:
        with student.db() as conn:
            q = row_to_question(dbm.one(conn, "SELECT * FROM exercises WHERE id = ?", (item["question"]["id"],)))
        r = c.post(f"/api/review/items/{item['id']}/answer", json={"submission": reference_submission(q)})
        assert r.status_code == 200, r.text
        assert r.json()["result"]["correct"] is True
        assert r.json()["schedule"]["interval_days"] >= 1
    done = c.get("/api/review/today").json()
    assert done["completed"] is True and done["answered"] == done["total"]
    assert c.get("/api/gamification").json()["level"]["xp"] - xp_before == 20
    # a topic answered correctly is rescheduled further out (3 days after the first successful review)
    with student.db() as conn:
        row = dbm.one(conn, "SELECT interval_days, repetition_count FROM review_schedules WHERE topic_id = ?", (plan["items"][0]["topic_id"],))
    assert row["repetition_count"] == 1 and row["interval_days"] >= 2
    assert c.get("/api/gamification").json()["streak"]["current"] == 2

    # 15. persistence: a brand-new application instance on the same database sees everything
    token = c.cookies.get("aa_session")
    before = c.get("/api/dashboard").json()
    app2 = create_app(settings)
    with TestClient(app2) as c2:
        c2.cookies.set("aa_session", token)
        after = c2.get("/api/dashboard").json()
        assert after["level"]["xp"] == before["level"]["xp"]
        assert after["streak"]["current"] == 2
        assert [ch["status"] for ch in c2.get("/api/path").json()["chapters"]][:2] == ["completed", "available"]
        assert c2.get("/api/review/today").json()["completed"] is True


