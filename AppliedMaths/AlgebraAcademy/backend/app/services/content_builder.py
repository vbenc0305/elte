"""Builds the learning structure of a chapter (lessons + exercises) from imported source blocks.

Lecture text is always shown verbatim and labelled as such. Anything added by the app (intuition, common mistakes,
worked examples computed with SymPy, generated exercises) is labelled "supplementary" so that the student can always
tell the lecturer's material from the app's explanations.
"""
from __future__ import annotations

import random
import re
import sqlite3
from typing import Any

from .. import clock
from .. import db as dbm
from . import concept_bank, generators
from .exercise_store import insert_exercise
from .source_exercises import concept_links_for_topic, source_reference, topic_blocks

PRACTICE_SIZE = 6
GUIDED_PER_TOPIC = 2
DIFFS = ("beginner", "intermediate", "advanced")


# --- topic metadata ---------------------------------------------------------------------------

def _match(text: str) -> list[str]:
    found: list[str] = []
    for pattern, tag in concept_bank.TAG_KEYWORDS:
        if re.search(pattern, text, re.IGNORECASE) and tag not in found:
            found.append(tag)
    # drop a generic tag when a specific one of the same family is present
    return [t for t in found if not (("." not in t) and any(o.startswith(t + ".") for o in found))][:4]


def assign_tags(chapter_title: str, topic_title: str, blocks: list[dict[str, Any]]) -> list[str]:
    own = topic_title + " " + " ".join(b.get("term") or b.get("title") or "" for b in blocks if b["block_type"] != "text")
    tags = _match(own)
    if not tags:
        tags = _match(chapter_title + " " + topic_title)
    if not tags:
        body = " ".join(b["body"][:600] for b in blocks if b["block_type"] in ("definition", "theorem"))
        scored = []
        for pattern, tag in concept_bank.TAG_KEYWORDS:
            n = len(re.findall(pattern, body, re.IGNORECASE))
            if n >= 2:
                scored.append((n, tag))
        tags = [t for _, t in sorted(scored, reverse=True)][:2]
    return tags


def objectives_for(blocks: list[dict[str, Any]], tags: list[str]) -> list[str]:
    obj: list[str] = []
    for b in blocks:
        if b["block_type"] == "definition" and b["term"]:
            obj.append(f"State the definition of **{b['term']}** and recognise examples and non-examples.")
        elif b["block_type"] in ("theorem", "proposition", "lemma", "corollary"):
            name = b["title"] or f"{b['block_type'].capitalize()} {b['number']}".strip()
            obj.append(f"State **{name}** and know when it can be applied.")
    if any(b["block_type"] == "example" for b in blocks):
        obj.append("Reproduce the worked examples from the lecture and explain each step.")
    if generators.generators_for_tags(tags, category="computational"):
        obj.append("Carry out the typical calculations of this topic accurately.")
    return obj[:8] or ["Read and understand the lecture material of this topic."]


# --- lessons -----------------------------------------------------------------------------------

def _add_lesson(db: sqlite3.Connection, chapter_id: int, topic_id: int | None, title: str, content: dict, ltype: str,
                difficulty: str, minutes: int, order: int, assessment_id: int | None = None) -> int:
    return dbm.execute(db, """INSERT INTO lessons (chapter_id, topic_id, title, content, lesson_type, difficulty, estimated_duration,
                              order_index, assessment_id, created_at) VALUES (?,?,?,?,?,?,?,?,?,?)""",
                       (chapter_id, topic_id, title, dbm.dumps(content), ltype, difficulty, minutes, order, assessment_id, clock.now_iso()))


def _source_section(b: dict[str, Any]) -> dict[str, Any]:
    num = f" {b['number']}" if b.get("number") else ""
    ttl = f" ({b['title']})" if b.get("title") else ""
    heading = {"text": "Lecture text"}.get(b["block_type"], f"{b['block_type'].capitalize()}{num}{ttl}")
    return {"kind": "source", "block_type": b["block_type"], "heading": heading, "body": b["body"],
            "source_reference": source_reference(b), "flagged": bool(b["flagged"]), "flag_reason": b["flag_reason"]}


def theory_content(db: sqlite3.Connection, topic: dict[str, Any], blocks: list[dict[str, Any]], tags: list[str], seed: int) -> dict:
    sections: list[dict[str, Any]] = []
    supplements = concept_bank.supplement_for(tags)
    if supplements:
        fam, sup = supplements[0]
        sections.append({"kind": "supplement", "heading": "Intuition", "body": sup["intuition"],
                         "note": "Supplementary explanation. It is not taken from your lecture notes."})
    for b in blocks:
        sections.append(_source_section(b))
    ex = generators.generate_for_tags(tags, "beginner", seed, category="computational") if tags else None
    if ex is not None and ex["type"] != "multi_step":
        from .questions import answer_display
        body = f"{ex['prompt']}\n\n**Solution.** {ex['explanation']}\n\n**Answer:** {answer_display(ex)}"
        sections.append({"kind": "worked_example", "heading": "Worked example (generated, verified with SymPy)", "body": body,
                         "note": "Supplementary example created by the app; the numbers are different from your lecture."})
    for fam, sup in supplements:
        if sup.get("mistakes"):
            sections.append({"kind": "mistakes", "heading": "Common mistakes", "items": sup["mistakes"],
                             "note": "Supplementary: typical errors with this concept."})
            break
    conn = [{"text": sup["connections"], "family": fam} for fam, sup in supplements if sup.get("connections")]
    links = concept_links_for_topic(db, topic["id"])
    if conn or links:
        sections.append({"kind": "connections", "heading": "Connections to earlier ideas", "items": [c["text"] for c in conn],
                         "links": [{"topic_id": l["topic_id"], "title": l["topic_title"], "chapter": l["chapter_title"], "term": l["term"]}
                                   for l in links],
                         "note": "Links to earlier topics are detected from the terms used in your lecture."})
    if not any(s["kind"] == "source" for s in sections):
        sections.append({"kind": "notice", "heading": "No lecture content", "body": "This topic has no imported lecture text."})
    return {"objectives": dbm.loads(topic["learning_objectives"], []), "sections": sections}


def practice_questions(db: sqlite3.Connection, topics: list[dict[str, Any]], difficulty: str, count: int, seed: int) -> list[dict[str, Any]]:
    """Practice = generated, auto-checkable problems only (no proofs, no lecture recall/restate questions)."""
    rng = random.Random(seed)
    seen: set[str] = set()
    out: list[dict[str, Any]] = []
    rounds = 0
    while len(out) < count and rounds < count * 4 and topics:
        t = topics[rounds % len(topics)]
        tags = dbm.loads(t["skill_tags"], [])
        q = None
        if tags:
            q = generators.generate_for_tags(tags, difficulty, rng.randrange(1, 10 ** 9), avoid=seen, exclude_category="proof")
            if q is not None and q["type"] == "multi_step":
                q = None
        rounds += 1
        if q is None:
            continue
        q["topic_id"] = t["id"]
        seen.add(q["fingerprint"])
        out.append(q)
    return out


def reset_non_ai_practice_lessons(db: sqlite3.Connection) -> int:
    """Empty 'Independent practice' lessons that still hold template/bank exercises so the AI writes them when opened.

    Only lessons the student has not completed are touched. Attempt history is kept (attempts only lose their exercise link).
    Idempotent: returns the number of exercises removed.
    """
    stale = dbm.q(db, """SELECT e.id FROM exercises e JOIN lessons l ON l.id = e.lesson_id
                         WHERE l.lesson_type = 'practice' AND e.origin != 'ai'
                           AND NOT EXISTS (SELECT 1 FROM lesson_progress lp WHERE lp.lesson_id = l.id)""")
    for row in stale:
        db.execute("DELETE FROM exercises WHERE id = ?", (row["id"],))
    db.commit()
    return len(stale)


def build_chapter(db: sqlite3.Connection, user_id: int, chapter_id: int) -> dict[str, int]:
    """Create theory, guided, practice and summary lessons for a freshly imported chapter."""
    chapter = dbm.one(db, "SELECT * FROM chapters WHERE id = ?", (chapter_id,))
    topics = dbm.q(db, "SELECT * FROM topics WHERE chapter_id = ? ORDER BY order_index", (chapter_id,))
    order = 0
    counts = {"theory": 0, "guided": 0, "practice": 0, "summary": 0, "exercises": 0}
    all_tags: list[str] = []
    for topic in topics:
        tags = dbm.loads(topic["skill_tags"], [])
        all_tags += [t for t in tags if t not in all_tags]
        blocks = topic_blocks(db, topic["id"])
        seed = topic["id"] * 7919
        content = theory_content(db, topic, blocks, tags, seed)
        order += 1
        _add_lesson(db, chapter_id, topic["id"], f"Theory: {topic['title']}", content, "theory", "beginner",
                    max(5, 3 + 2 * len(blocks)), order)
        counts["theory"] += 1
        g_questions = []
        for k in range(GUIDED_PER_TOPIC):
            q = generators.generate_guided(tags, seed + k + 1)
            if q and all(q["fingerprint"] != x["fingerprint"] for x in g_questions):
                g_questions.append(q)
        if g_questions:
            order += 1
            lid = _add_lesson(db, chapter_id, topic["id"], f"Guided practice: {topic['title']}",
                              {"intro": "Work through each problem in five stages: understand, identify the concept, choose a method, calculate, interpret. "
                                        "Hints are available at every step."}, "guided", "beginner", 10, order)
            for i, q in enumerate(g_questions):
                insert_exercise(db, user_id, topic["id"], q, lid, i)
                counts["exercises"] += 1
            counts["guided"] += 1
    for d in DIFFS if topics else ():
        # Practice exercises are written by the AI from the chapter's lecture text the first time the lesson is opened.
        order += 1
        _add_lesson(db, chapter_id, None, f"Independent practice: {d.capitalize()}",
                    {"intro": f"{d.capitalize()} exercises across all topics of this chapter, written by AI from your lecture material. "
                              "No hints on the first try is the best retrieval practice."},
                    "practice", d, 5 + 3 * PRACTICE_SIZE, order)
        counts["practice"] += 1
    order += 1
    _add_lesson(db, chapter_id, None, "Chapter summary", summary_content(db, chapter, topics, all_tags), "summary", "beginner", 10, order)
    counts["summary"] += 1
    return counts


def summary_content(db: sqlite3.Connection, chapter: dict[str, Any], topics: list[dict[str, Any]], tags: list[str]) -> dict:
    defs, theorems, formulas, objectives = [], [], [], []
    for t in topics:
        for b in topic_blocks(db, t["id"]):
            if b["block_type"] == "definition":
                defs.append({"title": b["term"] or b["title"] or f"Definition {b['number']}".strip(), "body": b["body"],
                             "source_reference": source_reference(b), "topic": t["title"]})
            elif b["block_type"] in ("theorem", "proposition", "lemma", "corollary"):
                theorems.append({"title": b["title"] or f"{b['block_type'].capitalize()} {b['number']}".strip(), "body": b["body"],
                                 "source_reference": source_reference(b), "topic": t["title"]})
            for m in re.finditer(r"\$\$(.+?)\$\$", b["body"], re.DOTALL):
                f = m.group(1).strip()
                if f and f not in [x["tex"] for x in formulas] and len(f) < 200:
                    formulas.append({"tex": f, "source_reference": source_reference(b)})
        objectives += dbm.loads(t["learning_objectives"], [])
    sups = concept_bank.supplement_for(tags)
    algos: list[str] = []
    for fam, _ in sups:
        algos += concept_bank.ALGORITHMS.get(fam, [])
    mistakes = [m for _, s in sups for m in s.get("mistakes", [])]
    revision = [o.replace("**", "") for o in objectives][:14]
    return {"definitions": defs, "theorems": theorems, "formulas": formulas[:12], "algorithms": algos, "mistakes": mistakes,
            "revision": revision}
