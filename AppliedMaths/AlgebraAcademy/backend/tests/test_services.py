"""Unit tests for scheduling, mastery, gamification, ingestion and security-relevant behaviour."""
from __future__ import annotations

from datetime import date, timedelta

import pytest

from app import clock
from app import db as dbm
from app.services import gamification as gm
from app.services import mastery, srs
from app.services.ingestion import ExtractionError, extract_pages, parse_document

from .helpers import wrong_submission
from .test_e2e_workflow import Student


# --- SRS ------------------------------------------------------------------------------------------

def fresh_state(next_date: date) -> dict:
    return {"interval_days": 1, "ease_factor": 2.5, "repetition_count": 0, "lapses": 0, "reviews_total": 0, "reviews_correct": 0,
            "next_review_date": next_date.isoformat()}


def test_srs_follows_the_ladder_when_answers_are_good():
    today = date(2030, 1, 2)
    state = fresh_state(today)
    seen = []
    for _ in range(4):
        new = srs.next_state(state, 4, today, mastery=0.8)
        seen.append(new["interval_days"])
        state = {**state, **new, "next_review_date": today.isoformat()}
    assert seen == [3, 7, 14, 30]


def test_srs_incorrect_returns_to_short_term_queue():
    today = date(2030, 1, 2)
    state = {**fresh_state(today), "interval_days": 14, "repetition_count": 3, "ease_factor": 2.5}
    new = srs.next_state(state, 1, today, 0.4)
    assert new["interval_days"] == 1 and new["repetition_count"] == 0 and new["lapses"] == 1
    assert new["ease_factor"] == pytest.approx(2.3)
    assert new["next_review_date"] == "2030-01-03"


def test_srs_is_adaptive_easy_longer_hard_shorter():
    today = date(2030, 1, 2)
    base = {**fresh_state(today), "interval_days": 7, "repetition_count": 2}
    easy = srs.next_state(base, 5, today, 0.8)["interval_days"]
    good = srs.next_state(base, 4, today, 0.8)["interval_days"]
    hard = srs.next_state(base, 3, today, 0.8)["interval_days"]
    assert hard < good < easy


def test_srs_bounds():
    today = date(2030, 1, 2)
    state = {**fresh_state(today), "interval_days": 170, "repetition_count": 9, "ease_factor": 3.0}
    assert srs.next_state(state, 5, today, 0.95)["interval_days"] == srs.MAX_INTERVAL
    low = {**fresh_state(today), "ease_factor": 1.3}
    assert srs.next_state(low, 1, today, 0.2)["ease_factor"] == srs.MIN_EASE


def test_srs_overdue_correct_answer_earns_credit():
    today = date(2030, 2, 1)
    state = {**fresh_state(date(2030, 1, 1)), "interval_days": 3, "repetition_count": 1}
    on_time = srs.next_state({**state, "next_review_date": today.isoformat()}, 4, today, 0.8)["interval_days"]
    late = srs.next_state(state, 4, today, 0.8)["interval_days"]
    assert late > on_time


# --- mastery ---------------------------------------------------------------------------------------

def attempt(score, difficulty="intermediate", hints=0):
    return {"score": score, "difficulty": difficulty, "hints_used": hints}


def test_mastery_single_wrong_answer_is_not_critical_alone():
    m = mastery.compute([attempt(0.0)])
    assert m > 0.1  # shrunk towards the prior; one answer never fully defines mastery
    assert mastery.label_for(mastery.compute([attempt(0.0)] * 6), 6) == "Critical"


def test_mastery_labels_and_recency():
    assert mastery.label_for(0.95, 10) == "Strong"
    assert mastery.label_for(0.85, 10) == "Good"
    assert mastery.label_for(0.55, 10) == "Weak"
    assert mastery.label_for(0.40, 10) == "Critical"
    assert mastery.label_for(0.0, 0) == "New"
    recovering = [attempt(1.0)] * 4 + [attempt(0.0)] * 4   # newest first: recent successes
    declining = [attempt(0.0)] * 4 + [attempt(1.0)] * 4
    assert mastery.compute(recovering) > mastery.compute(declining)


# --- gamification ----------------------------------------------------------------------------------

def test_levels_are_monotonic():
    assert gm.level_info(0)["level"] == 1
    assert gm.level_info(99)["level"] == 1 and gm.level_info(100)["level"] == 2
    prev = 0
    for lvl in range(1, 20):
        assert gm.xp_for_level(lvl) >= prev
        prev = gm.xp_for_level(lvl)


def test_xp_reward_key_is_idempotent_and_streak_counts_only_meaningful_days(client, settings, user):
    conn = dbm.connect(settings.database_path)
    uid = user["id"]
    assert gm.record(conn, uid, "x", 10, reward_key="k1") == 10
    assert gm.record(conn, uid, "x", 10, reward_key="k1") == 0
    assert gm.total_xp(conn, uid) == 10
    for back in (0, 1, 2):                                   # three consecutive meaningful days
        clock.advance(days=-back if back else 0)
        gm.record(conn, uid, "lesson_theory", 0)
        clock.advance(days=back)
    clock.advance(days=-5)
    gm.record(conn, uid, "login_like", 0, meaningful=False)  # not meaningful: must not count
    clock.advance(days=5)
    info = gm.streak_info(conn, uid)
    assert info["current"] == 3 and info["longest"] == 3
    clock.advance(days=2)                                    # two idle days: streak is broken
    assert gm.streak_info(conn, uid)["current"] == 0
    assert gm.streak_info(conn, uid)["longest"] == 3
    conn.close()


# --- ingestion ------------------------------------------------------------------------------------

LECTURE = """# Lecture 9: Test material

<!-- page 1 -->
## 1. Vector spaces

**Definition 1 (Vector space).** A **vector space** is a set with addition and scalar multiplication satisfying the axioms.

**Theorem 1.** Every vector space contains a unique zero vector.

**Proof.** Suppose $0$ and $0'$ are zero vectors. Then $0 = 0 + 0' = 0'$. $\\blacksquare$

<!-- page 2 -->
## 2. Rank

**Example 1.** Find the rank of $A$.

**Solution.** Row reduce $A$ and count the pivots.
"""


def test_parse_document_keeps_structure_pages_and_types():
    pages, warnings = extract_pages("lec.md", LECTURE.encode())
    assert len(pages) == 2 and not warnings
    doc = parse_document(pages, "lec.md")
    assert len(doc.chapters) == 1 and doc.chapters[0].title == "Lecture 9: Test material"
    topics = doc.chapters[0].topics
    assert [t.title for t in topics] == ["Vector spaces", "Rank"]
    kinds = [b.block_type for b in topics[0].blocks]
    assert kinds[:3] == ["definition", "theorem", "proof"]
    d = topics[0].blocks[0]
    assert d.term == "Vector space" and d.page == 1
    assert topics[1].blocks[0].page == 2


def test_extraction_errors_are_explained():
    with pytest.raises(ExtractionError):
        extract_pages("notes.exe", b"abc")
    with pytest.raises(ExtractionError):
        extract_pages("notes.txt", b"   \n  ")


# --- API behaviour --------------------------------------------------------------------------------

def test_import_text_duplicate_and_validation(client, user):
    r = client.post("/api/materials/text", json={"title": "My lecture", "text": LECTURE})
    assert r.status_code == 201, r.text
    assert r.json()["chapters"][0]["topics"] == 2
    again = client.post("/api/materials/text", json={"title": "My lecture", "text": LECTURE})
    assert again.status_code == 409 and again.json()["error"]["code"] == "duplicate_document"
    bad = client.post("/api/materials/upload", files={"file": ("virus.exe", b"MZ....")})
    assert bad.status_code == 422 and bad.json()["error"]["code"] == "unsupported_type"
    empty = client.post("/api/materials/upload", files={"file": ("empty.md", b"")})
    assert empty.status_code == 422


def test_source_viewer_and_flagging(client, user):
    client.post("/api/materials/text", json={"title": "My lecture", "text": LECTURE})
    doc = client.get("/api/materials").json()["documents"][0]
    detail = client.get(f"/api/materials/{doc['id']}").json()
    block = next(b for b in detail["blocks"] if b["block_type"] == "definition")
    src = client.get(f"/api/sources/blocks/{block['id']}").json()
    assert src["block"]["page_number"] == 1 and "vector space" in src["block"]["body"].lower()
    assert "Definition 1" in src["page"]["text"]
    r = client.patch(f"/api/sources/blocks/{block['id']}", json={"flagged": True, "reason": "check the axioms"})
    assert r.json()["flagged"] is True
    assert client.get(f"/api/materials/{doc['id']}/file").status_code == 200


def test_users_cannot_see_each_others_data(client, settings):
    client.post("/api/auth/register", json={"username": "alice", "email": "a@example.com", "password": "password-123"})
    client.post("/api/materials/text", json={"title": "Alice lecture", "text": LECTURE})
    alice_chapter = client.get("/api/path").json()["chapters"][0]["id"]
    alice_doc = client.get("/api/materials").json()["documents"][0]["id"]
    client.post("/api/auth/logout")
    client.post("/api/auth/register", json={"username": "bob", "email": "b@example.com", "password": "password-123"})
    assert client.get("/api/path").json()["chapters"] == []
    assert client.get(f"/api/chapters/{alice_chapter}").status_code == 404
    assert client.get(f"/api/materials/{alice_doc}").status_code == 404
    assert client.post(f"/api/chapters/{alice_chapter}/assessment/start").status_code == 404
    assert client.delete(f"/api/materials/{alice_doc}").status_code == 404


def test_chapter_edit_and_reorder_keep_linear_unlock(client, user):
    client.post("/api/materials/samples", json={})
    chapters = client.get("/api/path").json()["chapters"]
    ids = [c["id"] for c in chapters]
    sid = client.get("/api/path").json()["subject"]["id"]
    r = client.patch(f"/api/chapters/{ids[1]}", json={"title": "Renamed chapter"})
    assert r.json()["chapter"]["title"] == "Renamed chapter"
    order = [ids[2], ids[0], ids[1], ids[3]]
    new = client.post(f"/api/subjects/{sid}/chapters/reorder", json={"order": order}).json()["chapters"]
    assert [c["id"] for c in new] == order
    assert [c["status"] for c in new] == ["available", "locked", "locked", "locked"]
    assert client.post(f"/api/subjects/{sid}/chapters/reorder", json={"order": [ids[0]]}).status_code == 400


def test_math_answers_are_validated_symbolically(client, settings, user):
    """Equivalent expressions are accepted; unreadable input is a 422 that does not count as an attempt."""
    client.post("/api/materials/samples", json={})
    s = Student(client, settings)
    ch = client.get("/api/path").json()["chapters"][0]
    lessons = client.get(f"/api/chapters/{ch['id']}").json()["lessons"]
    practice = next(l for l in lessons if l["lesson_type"] == "practice")
    lesson = client.get(f"/api/lessons/{practice['id']}").json()
    numeric = next((e for e in lesson["exercises"] if e["type"] == "numeric"), None)
    if numeric is None:
        pytest.skip("no numeric exercise in this generated lesson")
    q = s.exercise_question(numeric["id"])
    bad = client.post(f"/api/exercises/{numeric['id']}/attempt", json={"submission": {"text": "2 +* banana"}})
    assert bad.status_code == 422 and bad.json()["error"]["code"] == "unreadable_math"
    with s.db() as conn:
        assert dbm.scalar(conn, "SELECT COUNT(*) FROM exercise_attempts WHERE exercise_id = ?", (numeric["id"],)) == 0
    ok = client.post(f"/api/exercises/{numeric['id']}/attempt", json={"submission": {"text": str(q["answer"]["value"])}})
    assert ok.json()["result"]["correct"] is True


def test_reveal_counts_as_unsuccessful_attempt(client, settings, user):
    client.post("/api/materials/samples", json={})
    s = Student(client, settings)
    ch = client.get("/api/path").json()["chapters"][0]
    guided = next(l for l in client.get(f"/api/chapters/{ch['id']}").json()["lessons"] if l["lesson_type"] == "guided")
    lesson = client.get(f"/api/lessons/{guided['id']}").json()
    eid = lesson["exercises"][0]["id"]
    assert "answer" not in str(lesson["exercises"][0]).lower().replace("answered", "")  # no solutions leak in the public view
    hint = client.get(f"/api/exercises/{eid}/hint?n=0").json()
    assert hint["hint"]
    r = client.post(f"/api/exercises/{eid}/reveal", json={"hints_used": 1}).json()
    assert r["solution"]["explanation"] or r["solution"]["answer"]
    with s.db() as conn:
        row = dbm.one(conn, "SELECT is_correct, revealed FROM exercise_attempts WHERE exercise_id = ?", (eid,))
    assert row == {"is_correct": 0, "revealed": 1}
    # revealing does not complete a guided lesson
    assert client.get(f"/api/lessons/{guided['id']}").json()["completed"] is False


def test_zh_requires_clarification_for_unreadable_answers(client, settings, user):
    client.post("/api/materials/samples", json={})
    s = Student(client, settings)
    ch = client.get("/api/path").json()["chapters"][0]
    s.finish_chapter_lessons(ch["id"])
    a = client.post(f"/api/chapters/{ch['id']}/assessment/start").json()["assessment"]
    # resume returns the same attempt, and saved drafts persist
    assert client.post(f"/api/chapters/{ch['id']}/assessment/start").json()["assessment"]["id"] == a["id"]
    assert client.put(f"/api/assessments/{a['id']}/answers", json={"answers": {"0": {"text": "1"}}}).status_code == 200
    assert client.get(f"/api/assessments/{a['id']}").json()["assessment"]["answers"]["0"] == {"text": "1"}
    r = client.post(f"/api/assessments/{a['id']}/submit", json={"answers": {}})
    assert r.status_code == 422 and r.json()["error"]["code"] == "needs_attention"
    assert r.json()["error"]["details"]["unanswered"]
    # public view never contains the answers
    assert all("answer" not in q for q in a["questions"])
    forced = client.post(f"/api/assessments/{a['id']}/submit", json={"answers": {}, "force": True})
    assert forced.status_code == 200 and forced.json()["passed"] is False
    assert len(forced.json()["remedial_lessons"]) == 5
    assert client.post(f"/api/assessments/{a['id']}/submit", json={"answers": {}, "force": True}).status_code == 409


def test_zh_never_contains_self_assessed_or_proof_tasks(client, settings, user):
    client.post("/api/materials/samples", json={})
    s = Student(client, settings)
    ch = client.get("/api/path").json()["chapters"][0]
    s.finish_chapter_lessons(ch["id"])
    a = client.post(f"/api/chapters/{ch['id']}/assessment/start").json()["assessment"]
    with s.db() as conn:
        qs = dbm.loads(dbm.scalar(conn, "SELECT questions FROM assessments WHERE id = ?", (a["id"],)))
    assert len(qs) >= 5
    for q in qs:
        assert q["type"] != "proof"
        assert q.get("category") != "proof"
        assert not q.get("self_assessed")
