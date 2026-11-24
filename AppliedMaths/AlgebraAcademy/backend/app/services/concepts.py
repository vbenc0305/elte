"""Shared Concept Mastery Layer.

A mathematical *concept* (linear independence, eigenvalues, ...) can show up in several weeks and in both learning tracks.
Chapters, lessons, Mini ZH results and XP stay strictly per track, but concept mastery is computed across all topics that
teach the same concept, so the application can

* recognise that “Eigenvalues” in Week 4 (Foundation) and in Week 7 (Current Semester) are the same idea,
* warn when a weak foundation concept is a prerequisite of upcoming current-semester material and suggest a short
  revision lesson (``dependency_alerts``).

This layer is read-only advice. It never changes a chapter status, never completes a lesson and never unlocks anything.
"""
from __future__ import annotations

import re
import sqlite3
from typing import Any

from .. import db as dbm
from . import concept_bank, mastery, tracks

WEAK_BELOW = 0.70          # same threshold as topic weakness
STRONG_FROM = 0.85
MIN_ATTEMPTS = mastery.MIN_ATTEMPTS_FOR_WEAKNESS

# id, label, family (key in concept_bank.SUPPLEMENTS), skill tags that identify it, title pattern, prerequisites
CONCEPTS: list[dict[str, Any]] = [
    {"id": "vspace", "label": "Vector spaces", "family": "vspace", "tags": {"vspace"},
     "pattern": r"vector space|vektortér", "requires": []},
    {"id": "subspace", "label": "Subspaces", "family": "subspace", "tags": {"subspace"},
     "pattern": r"subspace|altér", "requires": ["vspace"]},
    {"id": "lincomb", "label": "Linear combinations", "family": "lincomb", "tags": {"lincomb"},
     "pattern": r"linear combination|lineáris kombináció", "requires": ["vspace"]},
    {"id": "span", "label": "Span", "family": "span", "tags": {"span"},
     "pattern": r"\bspan\b|generating|generált|kifeszít", "requires": ["lincomb"]},
    {"id": "linsys", "label": "Systems of linear equations", "family": None, "tags": set(),
     "pattern": r"linear system|system of linear|systems of linear|homogeneous|gauss|elimination|row.reduc|echelon|egyenletrendszer",
     "requires": []},
    {"id": "indep", "label": "Linear independence", "family": "indep", "tags": {"indep"},
     "pattern": r"independen|függetlens", "requires": ["lincomb", "linsys"]},
    {"id": "basis", "label": "Basis and dimension", "family": "basis", "tags": {"basis"},
     "pattern": r"\bbasis\b|\bbases\b|dimension|bázis|dimenzió", "requires": ["span", "indep"]},
    {"id": "coords", "label": "Coordinates and change of basis", "family": "basis", "tags": {"basis.coordinates"},
     "pattern": r"change of basis|coordinate|koordináta", "requires": ["basis"]},
    {"id": "rank", "label": "Rank", "family": "rank", "tags": {"rank"},
     "pattern": r"\brank\b|nullity|\brang\b", "requires": ["indep", "linsys"]},
    {"id": "linmap", "label": "Linear transformations", "family": "linmap", "tags": {"linmap"},
     "pattern": r"linear transformation|linear map|lineáris leképezés", "requires": ["vspace", "basis"]},
    {"id": "kernel_range", "label": "Kernel and range", "family": "linmap", "tags": set(),
     "pattern": r"kernel|\brange\b|\bimage\b|nullity|\bmag\b", "requires": ["linmap", "subspace", "linsys"]},
    {"id": "det", "label": "Determinants", "family": "det", "tags": {"det"},
     "pattern": r"determinant|determináns", "requires": ["linsys"]},
    {"id": "inverse", "label": "Matrix inverses", "family": "inverse", "tags": {"inverse"},
     "pattern": r"inverse|inverz|invertible|invertálható", "requires": ["det", "rank"]},
    {"id": "eigenvalues", "label": "Eigenvalues", "family": "eigen",
     "tags": {"eigen", "eigen.eigenvalues", "eigen.char_poly", "eigen.multiplicity"},
     "pattern": r"eigenvalue|characteristic polynomial|sajátérték", "requires": ["det", "linmap"]},
    {"id": "eigenvectors", "label": "Eigenvectors and eigenspaces", "family": "eigen",
     "tags": {"eigen.eigenvector", "eigen.multiplicity"},
     "pattern": r"eigenvector|eigenspace|sajátvektor|sajátaltér", "requires": ["eigenvalues", "linsys", "indep"]},
    {"id": "diagonalization", "label": "Diagonalization", "family": "eigen", "tags": {"eigen.diagonalizable"},
     "pattern": r"diagonali[sz]|diagonalizál", "requires": ["eigenvectors", "basis", "inverse"]},
]
BY_ID = {c["id"]: c for c in CONCEPTS}
_PATTERNS = {c["id"]: re.compile(c["pattern"], re.IGNORECASE) for c in CONCEPTS}
MAX_ALERT_CHAPTERS = 2


def get_concept(concept_id: str) -> dict[str, Any] | None:
    return BY_ID.get(concept_id)


def prerequisites(concept_id: str, _seen: set[str] | None = None) -> list[str]:
    """All direct and transitive prerequisites, nearest first."""
    seen = _seen if _seen is not None else set()
    out: list[str] = []
    for r in BY_ID[concept_id]["requires"]:
        if r not in seen:
            seen.add(r)
            out.append(r)
    for r in list(out):
        out += [x for x in prerequisites(r, seen) if x not in out]
    return out


def concepts_for_topic(title: str, skill_tags: list[str]) -> list[str]:
    tags = set(skill_tags)
    return [c["id"] for c in CONCEPTS if (tags & c["tags"]) or _PATTERNS[c["id"]].search(title)]


# --- aggregation -------------------------------------------------------------------------------------

def _indexed_topics(db: sqlite3.Connection, user_id: int, subject_id: int | None) -> list[dict[str, Any]]:
    out = []
    for t in mastery.all_topic_stats(db, user_id, subject_id):
        out.append({**t, "concepts": concepts_for_topic(t["title"], dbm.loads(t["skill_tags"], []))})
    return out


def _aggregate(topics: list[dict[str, Any]]) -> dict[str, Any]:
    """Attempt-weighted mean mastery over the practised topics. Topics without attempts carry no evidence."""
    practised = [t for t in topics if t["attempts"] > 0]
    attempts = sum(t["attempts"] for t in practised)
    m = round(sum(t["mastery"] * t["attempts"] for t in practised) / attempts, 4) if attempts else None
    weeks = sorted({t["week_number"] for t in topics if t["week_number"]})
    return {"topic_count": len(topics), "attempts": attempts, "mastery": m,
            "label": mastery.label_for(m, attempts) if m is not None else "New",
            "is_weak": bool(attempts >= MIN_ATTEMPTS and m is not None and m < WEAK_BELOW),
            "is_strong": bool(attempts >= MIN_ATTEMPTS and m is not None and m >= STRONG_FROM), "weeks": weeks}


def _topic_ref(t: dict[str, Any]) -> dict[str, Any]:
    return {"topic_id": t["topic_id"], "title": t["title"], "chapter_id": t["chapter_id"], "chapter_title": t["chapter_title"],
            "track": t["track"], "week_number": t["week_number"], "attempts": t["attempts"], "mastery": t["mastery"],
            "label": t["label"], "chapter_status": t["chapter_status"]}


def _concept_entry(c: dict[str, Any], indexed: list[dict[str, Any]]) -> dict[str, Any]:
    mine = [t for t in indexed if c["id"] in t["concepts"]]
    per_track = {tr: _aggregate([t for t in mine if t["track"] == tr]) for tr in tracks.TRACKS}
    return {"id": c["id"], "label": c["label"], "requires": c["requires"],
            "required_by": [o["id"] for o in CONCEPTS if c["id"] in o["requires"]],
            "tracks": per_track, "combined": _aggregate(mine),
            "shared": all(per_track[tr]["topic_count"] for tr in tracks.TRACKS)}


def overview(db: sqlite3.Connection, user_id: int, subject_id: int | None = None) -> list[dict[str, Any]]:
    """Every concept with its mastery per track and combined. Only concepts that occur in the material are listed."""
    indexed = _indexed_topics(db, user_id, subject_id)
    entries = [_concept_entry(c, indexed) for c in CONCEPTS]
    return [e for e in entries if e["combined"]["topic_count"]]


def detail(db: sqlite3.Connection, user_id: int, concept_id: str, subject_id: int | None = None) -> dict[str, Any] | None:
    c = get_concept(concept_id)
    if not c:
        return None
    indexed = _indexed_topics(db, user_id, subject_id)
    entry = _concept_entry(c, indexed)
    appears = [_topic_ref(t) for t in indexed if concept_id in t["concepts"]]
    appears.sort(key=lambda t: (t["track"] != tracks.FOUNDATION, t["week_number"] or 0, t["topic_id"]))
    supplement = concept_bank.SUPPLEMENTS.get(c["family"]) if c["family"] else None
    prereqs = []
    for pid in prerequisites(concept_id):
        pe = _concept_entry(BY_ID[pid], indexed)
        if pe["combined"]["topic_count"]:
            prereqs.append({"id": pid, "label": pe["label"], "combined": pe["combined"], "direct": pid in c["requires"]})
    needed_for = [{"id": o["id"], "label": o["label"]} for o in CONCEPTS if concept_id in o["requires"]]
    return {**entry, "appears_in": appears, "prerequisites": prereqs, "needed_for": needed_for, "supplement": supplement,
            "related_note": _related_note(c, entry)}


def _related_note(c: dict[str, Any], entry: dict[str, Any]) -> str | None:
    f, cur = entry["tracks"][tracks.FOUNDATION], entry["tracks"][tracks.CURRENT]
    if not (f["topic_count"] and cur["topic_count"]):
        return None
    fw = ", ".join(f"Week {w}" for w in f["weeks"]) or "the Foundation Track"
    cw = ", ".join(f"Week {w}" for w in cur["weeks"]) or "the Current Semester Track"
    return (f"“{c['label']}” appears in {fw} (Foundation) and again in {cw} (Current Semester). "
            f"You study and complete both independently; what you learn in one makes the other easier.")


# --- dependency alerts -----------------------------------------------------------------------------

def _upcoming_chapters(db: sqlite3.Connection, user_id: int, subject_id: int | None) -> list[dict[str, Any]]:
    sql = f"""SELECT c.*, w.week_number AS week_number FROM {tracks.CHAPTER_FROM} JOIN subjects s ON s.id = c.subject_id
              WHERE s.user_id = ? AND c.track = ? AND c.status != 'completed'"""
    params: list[Any] = [user_id, tracks.CURRENT]
    if subject_id:
        sql += " AND s.id = ?"
        params.append(subject_id)
    return dbm.q(db, sql + f" ORDER BY {tracks.CHAPTER_ORDER} LIMIT ?", params + [MAX_ALERT_CHAPTERS])


def _revision_for(db: sqlite3.Connection, foundation_topics: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The theory lesson of the weakest foundation topic that already has study material open."""
    for t in sorted(foundation_topics, key=lambda t: t["mastery"]):
        if t["attempts"] and t["chapter_status"] != "locked":
            exp = mastery.explanation_for(db, t["topic_id"])
            if exp:
                dur = dbm.scalar(db, "SELECT estimated_duration FROM lessons WHERE id = ?", (exp["lesson_id"],))
                return {"lesson_id": exp["lesson_id"], "title": exp["title"], "chapter_id": exp["chapter_id"],
                        "topic_id": t["topic_id"], "topic_title": t["title"], "week_number": t["week_number"],
                        "minutes": int(dur or 10)}
    return None


def dependency_alerts(db: sqlite3.Connection, user_id: int, subject_id: int | None = None) -> dict[str, Any]:
    """Weak Foundation concepts that upcoming Current Semester chapters rely on, plus concepts the student can skim.

    Evidence is always the foundation track's own practice; shared mastery only *advises* – it never marks anything done.
    """
    chapters = _upcoming_chapters(db, user_id, subject_id)
    indexed = _indexed_topics(db, user_id, subject_id)
    foundation = [t for t in indexed if t["track"] == tracks.FOUNDATION]
    alerts: dict[str, dict[str, Any]] = {}
    head_starts: dict[str, dict[str, Any]] = {}
    for ch in chapters:
        direct = {cid for t in indexed if t["chapter_id"] == ch["id"] for cid in t["concepts"]}
        needed: dict[str, tuple[bool, str]] = {cid: (True, cid) for cid in direct}
        for cid in sorted(direct):
            for p in prerequisites(cid):
                needed.setdefault(p, (False, cid))
        for cid, (is_direct, via) in needed.items():
            evidence = [t for t in foundation if cid in t["concepts"]]
            agg = _aggregate(evidence)
            if agg["is_strong"] and is_direct and cid not in head_starts:
                head_starts[cid] = {"concept_id": cid, "label": BY_ID[cid]["label"], "mastery": agg["mastery"],
                                    "foundation_weeks": agg["weeks"], "chapter_id": ch["id"], "chapter_title": ch["title"],
                                    "week_number": ch["week_number"]}
            if not agg["is_weak"]:
                continue
            prev = alerts.get(cid)
            if prev and (prev["direct"] or not is_direct):
                continue
            weak_topics = [t for t in evidence if t["attempts"] and t["mastery"] < WEAK_BELOW]
            alerts[cid] = {
                "concept_id": cid, "label": BY_ID[cid]["label"], "direct": is_direct, "mastery": agg["mastery"],
                "attempts": agg["attempts"], "foundation_weeks": agg["weeks"],
                "needed_by": {"chapter_id": ch["id"], "chapter_title": ch["title"], "week_number": ch["week_number"],
                              "via_concept": BY_ID[via]["label"]},
                "evidence": [_topic_ref(t) for t in sorted(weak_topics, key=lambda t: t["mastery"])[:3]],
                "revision": _revision_for(db, evidence),
                "practice_path": f"/practice?topic={min(weak_topics or evidence, key=lambda t: t['mastery'])['topic_id']}",
                "concept_path": f"/concepts/{cid}",
                "message": _alert_message(BY_ID[cid]["label"], agg["weeks"], ch, BY_ID[via]["label"], is_direct)}
    ordered = sorted(alerts.values(), key=lambda a: (not a["direct"], a["mastery"]))
    return {"alerts": ordered, "head_starts": list(head_starts.values()),
            "checked_chapters": [{"id": c["id"], "title": c["title"], "week_number": c["week_number"]} for c in chapters]}


def _alert_message(label: str, weeks: list[int], chapter: dict[str, Any], via: str, direct: bool) -> str:
    where = f" in Week {weeks[0]}" if len(weeks) == 1 else (f" in Weeks {weeks[0]}–{weeks[-1]}" if weeks else "")
    wk = f"Week {chapter['week_number']}: " if chapter.get("week_number") else ""
    need = f"“{chapter['title']}”" if direct else f"“{chapter['title']}” ({via} builds on it)"
    return (f"{label} felt shaky{where}. {wk}{need} relies on it, so a short revision lesson now will make the new material "
            f"smoother. Your Foundation chapters stay as they are.")
