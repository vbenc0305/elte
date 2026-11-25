from __future__ import annotations

import json

from fastapi.testclient import TestClient

from app.main import create_app

from .test_services import LECTURE


class FakeProvider:
    name, available = "fake", True

    def __init__(self, reply: str):
        self.reply, self.prompts = reply, []

    def complete(self, system: str, user: str, max_tokens: int = 900) -> str:
        self.prompts.append(user)
        return self.reply


def make_client(settings, reply):
    provider = FakeProvider(reply)
    return TestClient(create_app(settings, ai_provider=provider)), provider


def test_ai_not_configured_is_explained(offline_client):
    from .conftest import register
    client = offline_client
    register(client)
    st = client.get("/api/ai/status").json()
    assert st["configured"] is False and st["requires_ai"] and st["works_without_ai"]
    r = client.post("/api/ai/ask", json={"question": "What is a vector space?"})
    assert r.status_code == 503 and r.json()["error"]["code"] == "ai_not_configured"


def _practice_lessons(c):
    chapter = c.get("/api/path").json()["chapters"][0]
    return [l for l in c.get(f"/api/chapters/{chapter['id']}").json()["lessons"] if l["lesson_type"] == "practice"]


def test_practice_lessons_and_sets_are_generated_by_code_without_ai(offline_client):
    from .conftest import register
    c = offline_client
    register(c)
    c.post("/api/materials/samples", json={})
    lessons = _practice_lessons(c)
    assert len(lessons) == 3
    for lesson in lessons:
        full = c.get(f"/api/lessons/{lesson['id']}").json()
        assert len(full["exercises"]) == 6 and all(e["origin"] == "generated" for e in full["exercises"])
        assert all(e["difficulty"] in ("beginner", "intermediate", "advanced") for e in full["exercises"])
        again = c.get(f"/api/lessons/{lesson['id']}").json()  # built once, stable across visits
        assert [e["id"] for e in again["exercises"]] == [e["id"] for e in full["exercises"]]
    r = c.post("/api/practice/sets", json={"mode": "mixed", "difficulty": "advanced", "count": 3})
    assert r.status_code == 200 and r.json()["exercises"] and all(e["origin"] == "generated" for e in r.json()["exercises"])


def test_regenerate_replaces_practice_exercises_with_different_ones(client, user):
    client.post("/api/materials/samples", json={})
    lesson = _practice_lessons(client)[0]
    before = client.get(f"/api/lessons/{lesson['id']}").json()
    r = client.post(f"/api/lessons/{lesson['id']}/regenerate")
    assert r.status_code == 200, r.text
    after = r.json()
    assert len(after["exercises"]) == len(before["exercises"]) and not {e["id"] for e in after["exercises"]} & {e["id"] for e in before["exercises"]}
    assert not {e["prompt"] for e in after["exercises"]} & {e["prompt"] for e in before["exercises"]}
    assert [e["id"] for e in client.get(f"/api/lessons/{lesson['id']}").json()["exercises"]] == [e["id"] for e in after["exercises"]]
    guided = next(l for l in client.get(f"/api/chapters/{client.get('/api/path').json()['chapters'][0]['id']}").json()["lessons"]
                  if l["lesson_type"] == "guided")
    assert client.post(f"/api/lessons/{guided['id']}/regenerate").status_code == 400


def test_regenerate_is_scoped_to_the_owner(client, user):
    from .conftest import register
    client.post("/api/materials/samples", json={})
    lesson = _practice_lessons(client)[0]
    client.post("/api/auth/logout")
    register(client, "mallory")
    assert client.post(f"/api/lessons/{lesson['id']}/regenerate").status_code == 404


def test_reset_removes_ai_exercises_from_unfinished_practice_lessons(client, settings, user):
    from app import db as dbm
    from app.services import content_builder
    from app.services.exercise_store import insert_exercise
    from app.services.questions import make_question
    client.post("/api/materials/samples", json={})
    lesson = _practice_lessons(client)[0]
    client.get(f"/api/lessons/{lesson['id']}")  # code-generated exercises are in place
    conn = dbm.connect(settings.database_path)
    tid = dbm.scalar(conn, "SELECT t.id FROM lessons l JOIN topics t ON t.chapter_id = l.chapter_id WHERE l.id = ? LIMIT 1", (lesson["id"],))
    q = make_question(type="true_false", prompt="AI-written.", answer={"value": True}, skill="ai.generated", origin="ai", difficulty="beginner")
    insert_exercise(conn, 1, tid, q, lesson["id"], 99)
    conn.commit()
    assert content_builder.reset_ai_practice_lessons(conn) == 1
    assert content_builder.reset_ai_practice_lessons(conn) == 0
    assert dbm.scalar(conn, "SELECT COUNT(*) FROM exercises WHERE lesson_id = ? AND origin = 'generated'", (lesson["id"],)) == 6
    conn.close()


def test_ai_answers_are_grounded_and_citations_verified(settings):
    c, provider = make_client(settings, "A vector space has addition and scalar multiplication [S1].")
    with c:
        c.post("/api/auth/register", json={"username": "ann", "email": "ann@example.com", "password": "password-123"})
        c.post("/api/materials/text", json={"title": "lec", "text": LECTURE})
        r = c.post("/api/ai/ask", json={"question": "What is a vector space?"}).json()
        assert r["grounded"] is True and r["sources"][0]["page"] == 1
        assert "Definition 1" in provider.prompts[0] or "vector space" in provider.prompts[0].lower()
        provider.reply = "Vector spaces are everywhere [S9]."
        bad = c.post("/api/ai/ask", json={"question": "What is a vector space?"}).json()
        assert bad["grounded"] is False and bad["warnings"]
        provider.reply = "No citation here."
        assert c.post("/api/ai/ask", json={"question": "What is a vector space?"}).json()["grounded"] is False
        none = c.post("/api/ai/ask", json={"question": "zebra giraffe"}).json()
        assert none["sources"] == [] and none["grounded"] is False


def test_ai_exercises_are_validated_and_labelled(settings):
    good = {"type": "multiple_choice", "prompt": "What does a vector space need?", "choices": ["Addition", "Only a norm", "A metric", "A basis"],
            "answer": 0, "explanation": "See Definition 1.", "source": "S1"}
    bad = {"type": "numeric", "prompt": "x", "answer": "banana ??", "source": "S1"}
    cited_missing = {"type": "true_false", "prompt": "T?", "answer": True, "source": "S99"}
    c, _ = make_client(settings, "Here: " + json.dumps([good, bad, cited_missing]))
    with c:
        c.post("/api/auth/register", json={"username": "ann", "email": "ann@example.com", "password": "password-123"})
        c.post("/api/materials/text", json={"title": "lec", "text": LECTURE})
        topic = c.get("/api/chapters/1").json()["topics"][0]
        r = c.post("/api/ai/exercises", json={"topic_id": topic["topic_id"], "count": 3})
        assert r.status_code == 200, r.text
        ex = r.json()["exercises"]
        assert len(ex) == 1 and ex[0]["origin"] == "ai" and ex[0]["source_reference"]["page"] == 1


# --- Bob Shell provider ----------------------------------------------------------------------------

def _bob(monkeypatch, *, which="/usr/bin/bob", key="k", run=None):
    import subprocess
    from app.services import ai
    monkeypatch.setattr(ai.shutil, "which", lambda cmd: which)
    if key:
        monkeypatch.setenv("BOB_API_KEY", key)
    else:
        monkeypatch.delenv("BOB_API_KEY", raising=False)
    calls = []

    def fake_run(argv, **kw):
        calls.append((argv, kw))
        if isinstance(run, Exception):
            raise run
        return run

    monkeypatch.setattr(ai.subprocess, "run", fake_run)
    return calls, subprocess


def _done(stdout, stderr="", code=0):
    import subprocess
    return subprocess.CompletedProcess([], code, stdout, stderr)


def test_bob_shell_runs_toolless_and_returns_last_message(monkeypatch):
    from app.services.ai import BobShellProvider
    reply = json.dumps({"type": "result", "status": "success", "stats": {"session_costs": 0.01}, "last_message": "[{\"x\": 1}]"})
    calls, _ = _bob(monkeypatch, run=_done("banner\n" + reply + "\n"))
    out = BobShellProvider(max_cost="0.3", team_id="team-1").complete("SYS", "USER")
    assert out == '[{"x": 1}]'
    argv, kw = calls[0]
    assert argv[:2] == ["/usr/bin/bob", "run"] and argv[argv.index("--max-cost") + 1] == "0.3"
    assert argv[argv.index("--format") + 1] == "json" and argv[argv.index("--team-id") + 1] == "team-1"
    assert "--disable-mcp" in argv and "--disable-subagents" in argv and argv[argv.index("--disable-tool-groups") + 1] == "edit,execute,mcp"
    assert "SYS" in kw["input"] and "USER" in kw["input"] and kw["timeout"] == 180


def test_bob_shell_needs_cli_and_key(monkeypatch):
    import pytest
    from app.errors import AppError
    from app.services.ai import BobShellProvider
    _bob(monkeypatch, which=None)
    with pytest.raises(AppError) as e:
        BobShellProvider().complete("s", "u")
    assert e.value.status == 503 and "not found" in e.value.message
    _bob(monkeypatch, key="")
    with pytest.raises(AppError) as e:
        BobShellProvider().complete("s", "u")
    assert e.value.status == 503 and "BOB_API_KEY" in e.value.message


def test_bob_shell_failures_are_explained(monkeypatch):
    import pytest
    import subprocess
    from app.errors import AppError
    from app.services.ai import BobShellProvider
    _bob(monkeypatch, run=_done("", "Error: invalid API key", 1))
    with pytest.raises(AppError) as e:
        BobShellProvider().complete("s", "u")
    assert e.value.status == 502 and "invalid API key" in e.value.message
    _bob(monkeypatch, run=_done(json.dumps({"type": "result", "status": "error", "last_message": "x"})))
    with pytest.raises(AppError):
        BobShellProvider().complete("s", "u")
    _bob(monkeypatch, run=subprocess.TimeoutExpired("bob", 1))
    with pytest.raises(AppError) as e:
        BobShellProvider().complete("s", "u")
    assert e.value.status == 502 and "did not answer" in e.value.message


def test_bob_provider_is_selected_by_setting(settings):
    from app.services.ai import BobShellProvider, get_provider
    from dataclasses import replace
    assert isinstance(get_provider(replace(settings, ai_provider="bob")), BobShellProvider)



def test_generated_problems_are_self_contained_practice_not_lecture_recall(settings):
    recall = {"type": "true_false", "prompt": "According to the lecture, similar matrices have the same eigenvalues.", "answer": True, "source": "S1"}
    cites = {"type": "numeric", "prompt": "Using the passage S1, compute $2+2$.", "answer": "4", "source": "S1"}
    problem = {"type": "numeric", "prompt": "Find the trace of the matrix with rows (1, 2) and (3, 4).", "answer": "5",
               "explanation": "1+4=5.", "hint": "Add the diagonal.", "source": "S1"}
    c, provider = make_client(settings, json.dumps([recall, cites, problem]))
    with c:
        c.post("/api/auth/register", json={"username": "ann", "email": "ann@example.com", "password": "password-123"})
        c.post("/api/materials/text", json={"title": "lec", "text": LECTURE})
        topic = c.get("/api/chapters/1").json()["topics"][0]
        r = c.post("/api/ai/exercises", json={"topic_id": topic["topic_id"], "count": 3})
        assert r.status_code == 200, r.text
        assert [e["prompt"] for e in r.json()["exercises"]] == ["Find the trace of the matrix with rows (1, 2) and (3, 4)."]
        assert "practice problems" in provider.prompts[0]


def test_truncated_model_reply_keeps_the_complete_problems():
    from app.services.ai import _json_items
    one = json.dumps({"type": "numeric", "prompt": "Find $\\det A$ for $A=[[1,2],[3,4]]$.", "answer": "-2", "source": "S1"})
    cut = '```json\n[' + one + ', ' + one + ', {"type": "numeric", "prompt": "Cut off here'
    assert len(_json_items(cut)) == 2
    assert len(_json_items("```json\n[" + one + "]\n```")) == 1 and _json_items("no json") == []
