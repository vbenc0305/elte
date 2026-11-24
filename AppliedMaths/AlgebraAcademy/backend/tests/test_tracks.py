"""Dual learning path system: independent tracks, weeks, the daily planner and the shared concept layer."""
from __future__ import annotations

from pathlib import Path

import pytest

from app import clock
from app import db as dbm

from .test_e2e_workflow import Student

SAMPLES = Path(__file__).resolve().parents[1] / "app" / "sample_material"
VECTOR_SPACES = "lecture_01_vector_spaces.md"
TRANSFORMATIONS = "lecture_02_linear_transformations.md"
EIGEN = "lecture_03_determinants_eigenvalues.md"


def sample_text(name: str, suffix: str = "") -> str:
    return (SAMPLES / name).read_text(encoding="utf-8") + suffix


def import_text(c, title: str, text: str, track: str, week: int | None, week_title: str = ""):
    return c.post("/api/materials/text", json={"title": title, "text": text, "track": track, "week_number": week, "week_title": week_title})


def mini_lecture(title: str, topics: list[str]) -> str:
    parts = [f"# {title}", ""]
    for i, name in enumerate(topics, start=1):
        parts += [f"## {i}. {name}", "",
                  f"**Definition {i} ({name}).** The notion of **{name.lower()}** is used throughout this short test lecture on linear algebra.", "",
                  f"**Example {i}.** Consider the matrix $A = \\begin{{pmatrix}} 1 & 2 \\\\ 0 & 1 \\end{{pmatrix}}$ and discuss {name.lower()} for it.", ""]
    return "\n".join(parts)


@pytest.fixture
def student(client, settings, user):
    return Student(client, settings)


def path(c, track: str | None = None) -> list[dict]:
    return c.get("/api/path", params={"track": track} if track else None).json()["chapters"]


def add_attempts(st: Student, topic_id: int, n: int, correct: bool) -> None:
    with st.db() as conn:
        uid = dbm.scalar(conn, "SELECT id FROM users LIMIT 1")
        for _ in range(n):
            conn.execute("""INSERT INTO exercise_attempts (user_id, exercise_id, topic_id, context, submitted_answer, is_correct, score,
                            hints_used, revealed, difficulty, duration_seconds, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                         (uid, None, topic_id, "practice", "{}", 1 if correct else 0, 1.0 if correct else 0.0, 0, 0, "intermediate", 5,
                          clock.now_iso()))


def topic_id(st: Student, title_like: str) -> int:
    with st.db() as conn:
        return int(dbm.scalar(conn, "SELECT id FROM topics WHERE title LIKE ?", (f"%{title_like}%",)))


def pass_chapter(st: Student, chapter_id: int) -> None:
    st.finish_chapter_lessons(chapter_id)
    assert st.take_zh(chapter_id)["passed"] is True


# --- weeks and import ----------------------------------------------------------------------------

def test_week_suggestions_follow_the_semester(client, user):
    first = client.get("/api/weeks/suggest", params={"track": "current"}).json()
    assert first["week_number"] == 7 and first["exists"] is False
    assert client.get("/api/weeks/suggest", params={"track": "foundation"}).json()["week_number"] == 1

    assert import_text(client, "Week seven", mini_lecture("Week 7", ["Eigenvectors"]), "current", 7).status_code == 201
    assert client.get("/api/weeks/suggest", params={"track": "current"}).json()["week_number"] == 8
    assert import_text(client, "Week eight", mini_lecture("Week 8", ["Diagonalization"]), "current", 8).status_code == 201
    assert client.get("/api/weeks/suggest", params={"track": "current"}).json()["week_number"] == 9  # not hardcoded: it keeps growing
    assert import_text(client, "Week one", mini_lecture("Week 1", ["Vector spaces"]), "foundation", 1).status_code == 201
    assert client.get("/api/weeks/suggest", params={"track": "foundation"}).json()["week_number"] == 2
    assert client.get("/api/weeks/suggest", params={"track": "nonsense"}).status_code == 400

    # the end of the foundation range is configurable
    assert client.patch("/api/settings", json={"foundation_until_week": 4}).status_code == 200
    ws = {w["week_number"]: w["track"] for w in client.get("/api/weeks").json()["weeks"]}
    assert ws == {1: "foundation", 7: "current", 8: "current"}


def test_a_week_belongs_to_one_track_and_holds_many_documents(client, user):
    assert import_text(client, "Lecture A", mini_lecture("A", ["Eigenvectors"]), "current", 7, "Eigen week").status_code == 201
    assert import_text(client, "Lecture B", mini_lecture("B", ["Diagonalization"]), "current", 7).status_code == 201  # second document, same week
    conflict = import_text(client, "Lecture C", mini_lecture("C", ["Determinants"]), "foundation", 7)
    assert conflict.status_code == 409 and conflict.json()["error"]["code"] == "week_track_conflict"

    data = client.get("/api/path").json()
    week7 = next(w for w in data["weeks"] if w["week_number"] == 7)
    assert week7["chapter_count"] == 2 and week7["document_count"] == 2 and week7["title"] == "Eigen week"
    assert [c["week_number"] for c in data["chapters"]] == [7, 7] and {c["track"] for c in data["chapters"]} == {"current"}
    assert path(client, "foundation") == []


def test_import_never_touches_existing_progress(client, student):
    assert import_text(client, "Week three", sample_text(VECTOR_SPACES), "foundation", 3).status_code == 201
    w3 = next(ch for ch in path(client, "foundation") if ch["week_number"] == 3)
    lesson = client.get(f"/api/chapters/{w3['id']}").json()["lessons"][0]["id"]
    student.do_lesson(lesson)
    before = client.get(f"/api/chapters/{w3['id']}").json()["progress"]
    assert before["lessons_done"] == 1

    # import an *earlier* foundation week and a current-semester week afterwards
    assert import_text(client, "Week two", mini_lecture("Week 2", ["Subspaces"]), "foundation", 2).status_code == 201
    assert import_text(client, "Week seven", mini_lecture("Week 7", ["Eigenvectors"]), "current", 7).status_code == 201
    after = client.get(f"/api/chapters/{w3['id']}").json()
    assert after["progress"] == before and after["status"] != "locked"  # a touched chapter is never re-locked
    assert client.get("/api/gamification").json()["level"]["xp"] >= 10
    assert [(c["week_number"], c["track"]) for c in path(client)] == [(2, "foundation"), (3, "foundation"), (7, "current")]


def test_assign_document_keeps_progress(client, student):
    import_text(client, "Lecture", sample_text(VECTOR_SPACES), "foundation", 1)
    doc = client.get("/api/materials").json()["documents"][0]
    ch = path(client)[0]
    student.do_lesson(client.get(f"/api/chapters/{ch['id']}").json()["lessons"][0]["id"])
    r = client.patch(f"/api/materials/{doc['id']}/assignment", json={"track": "current", "week_number": 9})
    assert r.status_code == 200
    moved = client.get(f"/api/chapters/{ch['id']}").json()
    assert moved["track"] == "current" and moved["week_number"] == 9 and moved["progress"]["lessons_done"] == 1
    assert client.get("/api/materials").json()["documents"][0]["week_number"] == 9
    assert [w["week_number"] for w in client.get("/api/weeks").json()["weeks"]] == [9]  # the emptied week 1 was removed
    import_text(client, "Other", mini_lecture("O", ["Determinants"]), "foundation", 2)
    other = next(d for d in client.get("/api/materials").json()["documents"] if d["filename"].startswith("Other"))
    assert client.patch(f"/api/materials/{other['id']}/assignment", json={"track": "foundation", "week_number": 9}).status_code == 409


def test_upload_accepts_track_and_week(client, user):
    r = client.post("/api/materials/upload", files={"file": ("w7.md", sample_text(TRANSFORMATIONS).encode(), "text/markdown")},
                    data={"track": "current", "week_number": "7", "week_title": "Maps"})
    assert r.status_code == 201 and r.json()["track"] == "current" and r.json()["week_number"] == 7
    assert client.post("/api/materials/upload", files={"file": ("x.md", b"# X\n\ntext text text text text text", "text/markdown")},
                       data={"track": "bogus"}).status_code == 422


# --- independence --------------------------------------------------------------------------------------

def test_tracks_progress_independently(client, student):
    import_text(client, "Week one", sample_text(VECTOR_SPACES), "foundation", 1)
    import_text(client, "Week seven", sample_text(TRANSFORMATIONS), "current", 7)
    f, cur = path(client, "foundation")[0], path(client, "current")[0]
    assert f["status"] == "available" and cur["status"] == "available"  # the current track is never blocked by the foundation track

    pass_chapter(student, cur["id"])
    statuses = {c["track"]: c["status"] for c in path(client)}
    assert statuses == {"foundation": "available", "current": "completed"}
    tr = client.get("/api/tracks").json()["tracks"]
    assert tr["current"]["progress"]["percent"] == 100 and tr["foundation"]["progress"]["percent"] == 0
    assert tr["foundation"]["progress"]["lessons_done"] == 0

    # separate Mini ZH histories, XP and statistics
    assert len(client.get("/api/assessments/history", params={"track": "current"}).json()["attempts"]) == 1
    assert client.get("/api/assessments/history", params={"track": "foundation"}).json()["attempts"] == []
    assert tr["current"]["xp"] > 0 and tr["foundation"]["xp"] == 0
    assert tr["current"]["mini_zh"]["attempts"] == 1 and tr["foundation"]["mini_zh"]["attempts"] == 0
    stats = client.get("/api/stats/tracks").json()
    assert stats["tracks"]["current"]["exercises_attempted"] > 0 and stats["tracks"]["foundation"]["exercises_attempted"] == 0
    assert stats["combined"]["tracks"]["current"]["percent"] == 100 and stats["combined"]["tracks"]["foundation"]["percent"] == 0
    assert "percent" not in stats["combined"]  # no merged completion percentage
    assert [a["track"] for a in client.get("/api/assessments", params={"track": "foundation"}).json()["chapters"]] == ["foundation"]


def test_dashboard_has_two_distinct_panels(client, student):
    import_text(client, "Week one", sample_text(VECTOR_SPACES), "foundation", 1)
    import_text(client, "Week seven", sample_text(TRANSFORMATIONS), "current", 7)
    d = client.get("/api/dashboard").json()
    assert "progress" not in d
    f, cur = d["tracks"]["foundation"], d["tracks"]["current"]
    assert f["label"] == "Foundation Track" and cur["label"] == "Current Semester Track"
    assert f["range"] == "Weeks 1–6" and cur["range"] == "Week 7 onwards"
    assert cur["current_week"] == 7 and cur["latest_material"][0]["week_number"] == 7
    assert f["weeks"][0]["week_number"] == 1 and f["recommended"]["kind"] == "lesson"
    assert f["remaining_chapters"] and cur["upcoming_lessons"] and f["pending_assessments"] and "weakest_topics" in f
    assert all(a["path"] == f"/chapters/{a['chapter_id']}" for a in f["pending_assessments"])  # the chapter page starts the Mini ZH
    assert d["planner"]["allocation"]["current_share"] == 60


# --- planner ----------------------------------------------------------------------------------------------

def test_planner_splits_time_between_the_tracks(client, student):
    import_text(client, "Week one", sample_text(VECTOR_SPACES), "foundation", 1)
    import_text(client, "Week seven", sample_text(TRANSFORMATIONS), "current", 7)
    plan = client.get("/api/planner/today").json()
    assert plan["allocation"] == {"current_share": 60, "foundation_share": 40, "daily_minutes": 60, "foundation_until_week": 6,
                                  "current_minutes": 36, "foundation_minutes": 24}
    cur, fnd = plan["tracks"]["current"], plan["tracks"]["foundation"]
    assert cur["tasks"] and fnd["tasks"], "both tracks are studied on the same day"
    assert {t["priority"] for t in cur["tasks"] if t["kind"] == "lesson"} == {2}      # current semester material
    assert {t["priority"] for t in fnd["tasks"] if t["kind"] == "lesson"} == {3}      # foundation weaknesses / catch-up
    assert [t["priority"] for t in plan["tasks"]] == sorted(t["priority"] for t in plan["tasks"])
    assert cur["planned_minutes"] > fnd["planned_minutes"]

    # the allocation is configurable and validated
    assert client.patch("/api/settings", json={"current_share": 101}).status_code == 422
    assert client.patch("/api/settings", json={"current_share": 20, "daily_minutes": 100}).status_code == 200
    plan = client.get("/api/planner/today").json()
    assert plan["allocation"]["current_minutes"] == 20 and plan["allocation"]["foundation_minutes"] == 80
    assert plan["tracks"]["foundation"]["planned_minutes"] > plan["tracks"]["current"]["planned_minutes"]
    assert plan["tracks"]["current"]["tasks"], "the smaller share still gets its first task"
    assert client.get("/api/settings").json()["settings"]["current_share"] == 20


def test_planner_shows_work_done_today_and_lends_unused_time(client, student):
    import_text(client, "Week seven", sample_text(TRANSFORMATIONS), "current", 7)
    plan = client.get("/api/planner/today").json()
    assert plan["tracks"]["foundation"]["tasks"] == [] and plan["tracks"]["foundation"]["has_material"] is False
    assert plan["tracks"]["current"]["planned_minutes"] > plan["allocation"]["current_minutes"] * 0.5  # nothing is padded or wasted
    lesson = next(t for t in plan["tasks"] if t["kind"] == "lesson")
    student.do_lesson(lesson["lesson_id"])
    after = client.get("/api/planner/today").json()
    done = next(t for t in after["tasks"] if t.get("lesson_id") == lesson["lesson_id"])
    assert done["done"] is True and after["done"] >= 1
    assert "behind" not in after["message"].lower()


def test_overdue_reviews_come_first_in_the_plan(client, student):
    import_text(client, "Week one", sample_text(VECTOR_SPACES), "foundation", 1)
    import_text(client, "Week seven", sample_text(TRANSFORMATIONS), "current", 7)
    pass_chapter(student, path(client, "foundation")[0]["id"])
    clock.advance(days=1)
    plan = client.get("/api/planner/today").json()
    assert plan["tasks"][0]["priority"] == 1 and plan["tasks"][0]["kind"] == "review_due"
    assert plan["tasks"][0]["track"] == "foundation" and plan["tasks"][0]["path"] == "/review"
    review = client.get("/api/review/today").json()
    assert review["items"] and all(i["track"] == "foundation" for i in review["items"])


# --- shared concept layer -------------------------------------------------------------------------------------

def test_dependency_alert_recommends_short_revision(client, student):
    """Weak homogeneous systems in Week 3 -> the Week 7 eigenvector chapter should get a revision recommendation."""
    import_text(client, "Week three", mini_lecture("Week 3: Systems", ["Homogeneous systems of linear equations"]), "foundation", 3)
    import_text(client, "Week seven", mini_lecture("Week 7: Eigenvectors", ["Eigenvectors and eigenspaces"]), "current", 7)
    assert client.get("/api/concepts/alerts").json()["alerts"] == []  # no evidence yet: no alert
    tid = topic_id(student, "Homogeneous")
    add_attempts(student, tid, 4, correct=False)

    alerts = client.get("/api/concepts/alerts").json()["alerts"]
    a = next(x for x in alerts if x["concept_id"] == "linsys")
    assert a["needed_by"]["week_number"] == 7 and a["foundation_weeks"] == [3] and a["mastery"] < 0.7
    assert a["revision"]["lesson_id"] and a["revision"]["week_number"] == 3
    assert a["practice_path"] == f"/practice?topic={tid}" and "Week 3" in a["message"]

    plan = client.get("/api/planner/today").json()
    task = next(t for t in plan["tracks"]["current"]["tasks"] if t["kind"] == "prerequisite_revision")
    assert task["lesson_id"] == a["revision"]["lesson_id"] and task["priority"] == 2 and task["cross_track"] is True
    assert plan["tracks"]["current"]["tasks"][0]["id"] == task["id"]

    # advice only: nothing was completed or unlocked in either track
    statuses = {c["track"]: c["status"] for c in path(client)}
    assert statuses["foundation"] in ("available", "in_progress") and statuses["current"] == "available"
    tr = client.get("/api/tracks").json()["tracks"]
    assert tr["foundation"]["progress"]["percent"] == 0 and tr["current"]["progress"]["percent"] == 0


def test_concepts_link_weeks_across_tracks_without_completing_anything(client, student):
    import_text(client, "Week four", sample_text(EIGEN), "foundation", 4)
    import_text(client, "Week seven", sample_text(EIGEN, "\n"), "current", 7)
    eig = next(t for t in client.get("/api/concepts").json()["concepts"] if t["id"] == "eigenvalues")
    assert eig["shared"] is True and eig["tracks"]["foundation"]["weeks"] == [4] and eig["tracks"]["current"]["weeks"] == [7]
    detail = client.get("/api/concepts/eigenvalues").json()
    assert "Week 4" in detail["related_note"] and "Week 7" in detail["related_note"]
    assert {c["id"] for c in detail["needed_for"]} >= {"eigenvectors"}
    assert {a["track"] for a in detail["appears_in"]} == {"foundation", "current"} and detail["supplement"]["intuition"]
    assert client.get("/api/concepts/not-a-concept").status_code == 404

    # strong foundation mastery: the student gets a head start, but the current chapter is still to be studied and examined
    with student.db() as conn:
        foundation_topics = [r["id"] for r in dbm.q(conn, """SELECT t.id FROM topics t JOIN chapters c ON c.id = t.chapter_id
                                                             WHERE c.track = 'foundation'""")]
    for tid in foundation_topics:
        add_attempts(student, tid, 8, correct=True)
    alerts = client.get("/api/concepts/alerts").json()
    assert alerts["alerts"] == [] and any(h["concept_id"] == "eigenvalues" for h in alerts["head_starts"])
    cur = path(client, "current")[0]
    detail = client.get(f"/api/chapters/{cur['id']}").json()
    assert detail["status"] == "available" and detail["progress"]["percent"] == 0 and detail["zh"]["attempts"] == 0
    assert client.post(f"/api/chapters/{cur['id']}/assessment/start").status_code == 409  # still needs its own lessons first
