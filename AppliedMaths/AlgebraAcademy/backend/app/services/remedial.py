"""Remedial lessons: exactly five targeted lessons are generated after a failed Mini ZH.

Each lesson targets one concrete weakness (a weak topic found by the analysis of the failed attempt) and has its own
angle, so that the five lessons are not five copies of the same thing:

    1 concept review      the lecturer's own definitions/theorems of the weak topic + an analysis of the missed questions
    2 worked examples     lecture examples and generated, SymPy-verified worked examples + short exercises
    3 misconceptions      typical errors for the concept + conceptual (true/false, multiple choice) questions
    4 targeted practice   graded series of fresh exercises on the weak topic
    5 mixed retrieval     fresh exercises across all weak topics, mixed difficulty

Exercises never repeat a question of the failed Mini ZH.
"""
from __future__ import annotations

import random
import sqlite3
from typing import Any

from .. import clock
from .. import db as dbm
from ..config import REMEDIAL_LESSON_COUNT
from . import concept_bank, generators
from .content_builder import _add_lesson, _source_section, practice_questions
from .exercise_store import insert_exercise
from .questions import answer_display
from .source_exercises import candidates_for_topic, topic_blocks

ANGLES = ["concept", "worked", "misconceptions", "practice", "mixed"]
TITLES = {"concept": "Concept review", "worked": "Worked examples", "misconceptions": "Common misconceptions",
          "practice": "Targeted practice", "mixed": "Mixed retrieval"}


def _missed_for(results: list[dict[str, Any]], topic_id: int) -> list[dict[str, Any]]:
    return [{"prompt": r["prompt"], "your_answer": r["your_answer"], "correct_answer": r["answer"], "explanation": r["explanation"],
             "feedback": r["feedback"], "difficulty": r["difficulty"]}
            for r in results if r["topic_id"] == topic_id and r["score"] < 0.999]


def _fresh(tags: list[str], difficulty: str, rng: random.Random, avoid: set[str], category: str | None = None):
    for cat in ([category, None] if category else [None]):
        q = generators.generate_for_tags(tags, difficulty, rng.randrange(1, 10 ** 9), avoid=avoid, category=cat)
        if q is not None and q["type"] != "multi_step":
            return q
    return None


def _source_pick(db: sqlite3.Connection, topic_id: int, rng: random.Random, avoid: set[str], difficulties: tuple[str, ...],
                 allow_proof: bool = False):
    pool = [q for q in candidates_for_topic(db, topic_id, rng) if q["fingerprint"] not in avoid and q["difficulty"] in difficulties
            and (allow_proof or q["type"] != "proof")]
    return rng.choice(pool) if pool else None


def _exercises(db: sqlite3.Connection, topic: dict[str, Any], plan: list[tuple[str, str | None]], rng: random.Random,
               avoid: set[str]) -> list[dict[str, Any]]:
    tags = dbm.loads(topic["skill_tags"], [])
    out = []
    for difficulty, category in plan:
        q = _fresh(tags, difficulty, rng, avoid, category) if tags else None
        if q is None:
            q = _source_pick(db, topic["id"], rng, avoid, (difficulty, "intermediate", "beginner"))
        if q is None:
            continue
        q["topic_id"] = topic["id"]
        avoid.add(q["fingerprint"])
        out.append(q)
    return out


def _worked_examples(tags: list[str], rng: random.Random, avoid: set[str], n: int = 2) -> list[dict[str, Any]]:
    sections = []
    for diff in ("beginner", "intermediate")[:n]:
        q = _fresh(tags, diff, rng, avoid, "computational") if tags else None
        if q is None:
            continue
        avoid.add(q["fingerprint"])
        sections.append({"kind": "worked_example", "heading": f"Worked example ({diff}, generated and verified with SymPy)",
                         "body": f"{q['prompt']}\n\n**Solution.** {q['explanation']}\n\n**Answer:** {answer_display(q)}",
                         "note": "Supplementary example created by the app; it is not from your lecture."})
    return sections


def build(db: sqlite3.Connection, user_id: int, assessment_id: int, chapter_id: int, results: list[dict[str, Any]],
          weak: list[dict[str, Any]]) -> list[dict[str, Any]]:
    topics_by_id = {t["id"]: t for t in dbm.q(db, "SELECT * FROM topics WHERE chapter_id = ? ORDER BY order_index", (chapter_id,))}
    weak_topics = [topics_by_id[w["topic_id"]] for w in weak if w["topic_id"] in topics_by_id] or list(topics_by_id.values())[:1]
    weak_info = {w["topic_id"]: w for w in weak}
    row = dbm.one(db, "SELECT seed, questions FROM assessments WHERE id = ?", (assessment_id,))
    avoid: set[str] = {q["fingerprint"] for q in dbm.loads(row["questions"], [])}
    rng = random.Random(row["seed"] + 17)
    order = dbm.scalar(db, "SELECT COALESCE(MAX(order_index), 0) FROM lessons WHERE chapter_id = ?", (chapter_id,))
    created = []
    for i, angle in enumerate(ANGLES[:REMEDIAL_LESSON_COUNT]):
        topic = weak_topics[i % len(weak_topics)] if angle != "mixed" else weak_topics[0]
        tags = dbm.loads(topic["skill_tags"], [])
        info = weak_info.get(topic["id"], {})
        missed = _missed_for(results, topic["id"])
        blocks = [b for b in topic_blocks(db, topic["id"])]
        sups = concept_bank.supplement_for(tags)
        sections: list[dict[str, Any]] = []
        plan: list[tuple[str, str | None]]
        if angle == "concept":
            sections += [_source_section(b) for b in blocks if b["block_type"] in ("definition", "theorem", "proposition", "lemma", "corollary")]
            if sups:
                sections.insert(0, {"kind": "supplement", "heading": "Intuition", "body": sups[0][1]["intuition"],
                                    "note": "Supplementary explanation. It is not taken from your lecture notes."})
            plan = [("beginner", "recall"), ("beginner", None), ("intermediate", "conceptual")]
        elif angle == "worked":
            sections += [_source_section(b) for b in blocks if b["block_type"] in ("example", "proof")][:3]
            sections += _worked_examples(tags, rng, avoid)
            plan = [("beginner", "computational"), ("intermediate", "computational"), ("intermediate", None), ("advanced", None)]
        elif angle == "misconceptions":
            mistakes = [m for _, s in sups for m in s.get("mistakes", [])]
            if mistakes:
                sections.append({"kind": "mistakes", "heading": "Common mistakes", "items": mistakes,
                                 "note": "Supplementary: typical errors with this concept."})
            plan = [("beginner", "conceptual"), ("intermediate", "conceptual"), ("intermediate", "conceptual"), ("advanced", "conceptual")]
        elif angle == "practice":
            plan = [("beginner", "computational"), ("intermediate", "computational"), ("intermediate", "computational"), ("advanced", "computational")]
        else:
            plan = []
        if not sections and angle in ("concept", "worked", "misconceptions"):
            sections.append({"kind": "notice", "heading": "Review the lecture", "body":
                             f"Reread the lecture material for **{topic['title']}** in the theory lesson before the exercises below."})
        if angle == "mixed":
            exs = practice_questions(db, weak_topics, "intermediate", 5, seed=row["seed"] + 99)
            exs = [q for q in exs if q["fingerprint"] not in avoid]
            for q in exs:
                avoid.add(q["fingerprint"])
        else:
            exs = _exercises(db, topic, plan, rng, avoid)
        title_topic = topic["title"] if angle != "mixed" else "weak topics of this chapter"
        title = f"Remedial {i + 1}/{REMEDIAL_LESSON_COUNT} · {TITLES[angle]}: {title_topic}"
        content = {
            "intro": {"concept": "Go back to the definitions and ideas behind the questions you missed.",
                      "worked": "Study how the method is carried out step by step, then try it yourself.",
                      "misconceptions": "Many errors on this topic come from a few typical misunderstandings. Test your concepts.",
                      "practice": "Practise the calculation until it feels routine. Use hints sparingly.",
                      "mixed": "Retrieve everything together: questions across all of your weak topics."}[angle],
            "angle": angle,
            "weakness": {"topic_id": topic["id"], "topic": topic["title"], "accuracy": info.get("accuracy"),
                         "summary": (f"Mini ZH attempt: {info.get('missed', 0)} of {info.get('asked', 0)} question(s) on this topic were not answered correctly."
                                     if info else "This topic is a focus area."),
                         "missed": missed[:4]},
            "sections": sections,
        }
        order += 1
        lid = _add_lesson(db, chapter_id, topic["id"] if angle != "mixed" else None, title, content, "remedial", "intermediate",
                          8 + 3 * len(exs), order, assessment_id)
        for k, q in enumerate(exs):
            q["meta"] = {**q.get("meta", {}), "purpose": "lesson"}
            insert_exercise(db, user_id, q["topic_id"], q, lid, k)
        created.append({"id": lid, "title": title, "topic_id": topic["id"], "exercise_count": len(exs)})
    return created
