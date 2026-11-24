"""Import pipeline: upload -> text extraction -> structure detection -> chapters/topics/blocks -> generated lessons."""
from __future__ import annotations

import hashlib
import re
import sqlite3
from dataclasses import asdict
from pathlib import Path
from typing import Any

from .. import clock
from .. import db as dbm
from ..config import Settings
from ..errors import AppError, conflict, not_found, unprocessable
from . import content_builder, progress, source_exercises, tracks
from .ingestion import ExtractionError, extract_pages, parse_document

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_material"
ALLOWED_EXT = (".pdf", ".docx", ".txt", ".md", ".markdown")


def upload_dir(settings: Settings) -> Path:
    base = Path(settings.database_path).parent if settings.database_path != ":memory:" else Path.cwd()
    return base / "uploads"


def _link_concepts(db: sqlite3.Connection, subject_id: int, topic_id: int, chapter_id: int) -> None:
    """Record which earlier topics define terms that this topic uses (shown as 'Connections to earlier ideas')."""
    own_text = " ".join(b["body"] for b in dbm.q(db, "SELECT body FROM source_blocks WHERE topic_id = ?", (topic_id,)))
    if not own_text:
        return
    me = dbm.one(db, "SELECT c.order_index AS co, t.order_index AS tord FROM topics t JOIN chapters c ON c.id = t.chapter_id WHERE t.id = ?", (topic_id,))
    earlier = dbm.q(db, """SELECT sb.term, t.id AS topic_id FROM source_blocks sb JOIN topics t ON t.id = sb.topic_id
                           JOIN chapters c ON c.id = t.chapter_id
                           WHERE sb.block_type = 'definition' AND sb.term != '' AND c.subject_id = ? AND t.id != ?
                             AND (c.order_index < ? OR (c.order_index = ? AND t.order_index < ?))""",
                    (subject_id, topic_id, me["co"], me["co"], me["tord"]))
    seen: set[tuple[int, str]] = set()
    for e in earlier:
        term = e["term"].strip()
        if len(term) < 4 or (e["topic_id"], term.lower()) in seen:
            continue
        if re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", own_text, re.IGNORECASE):
            seen.add((e["topic_id"], term.lower()))
            db.execute("INSERT OR IGNORE INTO concept_links (topic_id, related_topic_id, term) VALUES (?,?,?)", (topic_id, e["topic_id"], term))


def import_document(db: sqlite3.Connection, settings: Settings, user_id: int, subject_id: int, filename: str, data: bytes,
                    is_sample: bool = False, split_mode: str = "document", track: str = tracks.FOUNDATION,
                    week_number: int | None = None, week_title: str | None = None) -> dict[str, Any]:
    """Import one lecture document into a learning track (and optionally a university week).

    Only adds rows: existing weeks, chapters and all learning progress are left untouched, and several documents can
    share one week.
    """
    tracks.check_track(track)
    filename = Path(filename).name[:200] or "lecture"
    if not filename.lower().endswith(ALLOWED_EXT):
        raise unprocessable("Unsupported file type. Please upload PDF, DOCX, TXT or Markdown.", "unsupported_type")
    if not data:
        raise unprocessable("The file is empty.", "empty_file")
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise AppError(413, "file_too_large", f"The file is larger than {settings.max_upload_mb} MB.")
    if not dbm.one(db, "SELECT id FROM subjects WHERE id = ? AND user_id = ?", (subject_id, user_id)):
        raise not_found("Subject")
    sha = hashlib.sha256(data).hexdigest()
    dup = dbm.one(db, "SELECT id, filename FROM documents WHERE user_id = ? AND sha256 = ?", (user_id, sha))
    if dup:
        raise conflict(f"This file was already imported as “{dup['filename']}”.", "duplicate_document")
    week = tracks.get_or_create_week(db, subject_id, track, week_number, week_title) if week_number else None
    try:
        pages, warnings = extract_pages(filename, data)
        parsed = parse_document(pages, filename, split_mode)
    except ExtractionError as exc:
        raise unprocessable(str(exc), "extraction_failed") from exc
    warnings = warnings + parsed.warnings
    week_id = week["id"] if week else None

    doc_id = dbm.execute(db, """INSERT INTO documents (user_id, subject_id, filename, mime, sha256, page_count, is_sample, status, split_mode,
                                warnings, uploaded_at, track, week_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                         (user_id, subject_id, filename, "", sha, len(pages), 1 if is_sample else 0, "imported", split_mode,
                          dbm.dumps(warnings), clock.now_iso(), track, week_id))
    for n, text in enumerate(pages, start=1):
        dbm.execute(db, "INSERT INTO document_pages (document_id, page_number, text) VALUES (?,?,?)", (doc_id, n, text))
    folder = upload_dir(settings) / str(user_id)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{sha}{Path(filename).suffix.lower()}").write_bytes(data)

    summary = {"chapters": [], "warnings": warnings}
    have_pages = len(pages) > 1
    for pc in parsed.chapters:
        order = int(dbm.scalar(db, "SELECT COALESCE(MAX(order_index), 0) FROM chapters WHERE subject_id = ?", (subject_id,))) + 1
        chapter_id = dbm.execute(db, """INSERT INTO chapters (subject_id, document_id, title, description, order_index, status, created_at,
                                        track, week_id) VALUES (?,?,?,?,?,?,?,?,?)""",
                                 (subject_id, doc_id, pc.title[:200], f"Imported from {filename}", order, "locked", clock.now_iso(),
                                  track, week_id))
        n_topics = n_blocks = 0
        for ti, pt in enumerate(pc.topics, start=1):
            blocks = [asdict(b) for b in pt.blocks]
            tags = content_builder.assign_tags(pc.title, pt.title, blocks)
            objectives = content_builder.objectives_for(blocks, tags)
            topic_id = dbm.execute(db, """INSERT INTO topics (chapter_id, title, description, learning_objectives, skill_tags, order_index)
                                          VALUES (?,?,?,?,?,?)""",
                                   (chapter_id, pt.title[:200], "", dbm.dumps(objectives), dbm.dumps(tags), ti))
            for bi, b in enumerate(pt.blocks, start=1):
                dbm.execute(db, """INSERT INTO source_blocks (document_id, chapter_id, topic_id, page_number, section, block_type, title, number,
                                   term, body, order_index, flagged, flag_reason) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                            (doc_id, chapter_id, topic_id, b.page if have_pages else None, b.section, b.block_type, b.title, b.number,
                             b.term, b.body, bi, 1 if b.flagged else 0, b.flag_reason))
                n_blocks += 1
            n_topics += 1
        for t in dbm.q(db, "SELECT id FROM topics WHERE chapter_id = ? ORDER BY order_index", (chapter_id,)):
            _link_concepts(db, subject_id, t["id"], chapter_id)
        counts = content_builder.build_chapter(db, user_id, chapter_id)
        summary["chapters"].append({"id": chapter_id, "title": pc.title, "topics": n_topics, "blocks": n_blocks, "lessons": counts})
    progress.refresh_chapter_statuses(db, user_id, subject_id)
    summary["document_id"] = doc_id
    summary["track"] = track
    summary["week_number"] = week["week_number"] if week else None
    return summary


def load_samples(db: sqlite3.Connection, settings: Settings, user_id: int, subject_id: int, track: str = tracks.FOUNDATION) -> list[dict[str, Any]]:
    out = []
    for f in sorted(SAMPLE_DIR.glob("*.md")):
        data = f.read_bytes()
        sha = hashlib.sha256(data).hexdigest()
        if dbm.scalar(db, "SELECT 1 FROM documents WHERE user_id = ? AND sha256 = ?", (user_id, sha)):
            continue
        out.append(import_document(db, settings, user_id, subject_id, f.name, data, is_sample=True, track=track))
    if not out:
        raise conflict("The sample lectures are already imported.", "duplicate_document")
    return out


def delete_document(db: sqlite3.Connection, settings: Settings, user_id: int, document_id: int) -> None:
    doc = dbm.one(db, "SELECT * FROM documents WHERE id = ? AND user_id = ?", (document_id, user_id))
    if not doc:
        raise not_found("Document")
    db.execute("DELETE FROM chapters WHERE document_id = ?", (document_id,))
    db.execute("DELETE FROM documents WHERE id = ?", (document_id,))
    for p in upload_dir(settings).glob(f"{user_id}/{doc['sha256']}*"):
        p.unlink(missing_ok=True)
    tracks.prune_empty_weeks(db, doc["subject_id"])
    ids = [r["id"] for r in dbm.q(db, "SELECT id FROM chapters WHERE subject_id = ? ORDER BY order_index, id", (doc["subject_id"],))]
    progress.renumber_chapters(db, doc["subject_id"], ids)
    progress.refresh_chapter_statuses(db, user_id, doc["subject_id"])


def document_summary(db: sqlite3.Connection, user_id: int, subject_id: int | None = None) -> list[dict[str, Any]]:
    sql = "SELECT * FROM documents WHERE user_id = ?"
    params: list[Any] = [user_id]
    if subject_id:
        sql += " AND subject_id = ?"
        params.append(subject_id)
    docs = dbm.q(db, sql + " ORDER BY uploaded_at DESC, id DESC", params)
    week_numbers = {w["id"]: w["week_number"] for w in dbm.q(db, "SELECT id, week_number FROM weeks")}
    for d in docs:
        d["week_number"] = week_numbers.get(d["week_id"])
        d["warnings"] = dbm.loads(d["warnings"], [])
        d["is_sample"] = bool(d["is_sample"])
        d["flagged_blocks"] = int(dbm.scalar(db, "SELECT COUNT(*) FROM source_blocks WHERE document_id = ? AND flagged = 1", (d["id"],)))
        d["block_count"] = int(dbm.scalar(db, "SELECT COUNT(*) FROM source_blocks WHERE document_id = ?", (d["id"],)))
        d["chapters"] = dbm.q(db, "SELECT id, title FROM chapters WHERE document_id = ? ORDER BY order_index", (d["id"],))
    return docs

