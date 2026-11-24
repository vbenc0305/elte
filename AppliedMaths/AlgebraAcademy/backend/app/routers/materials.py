"""Material library (import, source viewer, flags) and AI endpoints."""
from __future__ import annotations

import re
import sqlite3
from typing import Any, Literal

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from .. import db as dbm
from ..config import Settings
from ..deps import current_user, get_ai, get_db, get_settings
from ..errors import not_found, unprocessable
from ..services import ai, importer, tracks
from .content import resolve_subject

router = APIRouter(prefix="/api", tags=["materials"])

TrackName = Literal["foundation", "current"]


@router.get("/materials")
def list_materials(subject_id: int | None = None, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return {"documents": importer.document_summary(db, user["id"], subject_id)}


@router.post("/materials/upload", status_code=201)
def upload(file: UploadFile = File(...), subject_id: int | None = Form(None), split_mode: Literal["document", "headings"] = Form("document"),
           track: TrackName = Form("foundation"), week_number: int | None = Form(None, ge=1, le=tracks.MAX_WEEK),
           week_title: str = Form("", max_length=120),
           user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db), settings: Settings = Depends(get_settings)) -> dict[str, Any]:
    """Import a lecture document into a learning track (and week). Existing weeks and progress are never changed."""
    subject = resolve_subject(db, user["id"], subject_id)
    data = file.file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    return importer.import_document(db, settings, user["id"], subject["id"], file.filename or "lecture", data, split_mode=split_mode,
                                    track=track, week_number=week_number, week_title=week_title)


class TextImportIn(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    text: str = Field(min_length=20, max_length=2_000_000)
    subject_id: int | None = None
    split_mode: Literal["document", "headings"] = "document"
    track: TrackName = "foundation"
    week_number: int | None = Field(default=None, ge=1, le=tracks.MAX_WEEK)
    week_title: str = Field(default="", max_length=120)


@router.post("/materials/text", status_code=201)
def import_text(body: TextImportIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db),
                settings: Settings = Depends(get_settings)) -> dict[str, Any]:
    """Manual import: paste lecture text (works without any AI)."""
    subject = resolve_subject(db, user["id"], body.subject_id)
    name = re.sub(r"[^\w\- ]+", "", body.title).strip() or "lecture"
    return importer.import_document(db, settings, user["id"], subject["id"], f"{name}.md", body.text.encode("utf-8"), split_mode=body.split_mode,
                                    track=body.track, week_number=body.week_number, week_title=body.week_title)


class SamplesIn(BaseModel):
    subject_id: int | None = None
    track: TrackName = "foundation"


@router.post("/materials/samples", status_code=201)
def load_samples(body: SamplesIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db),
                 settings: Settings = Depends(get_settings)) -> dict[str, Any]:
    subject = resolve_subject(db, user["id"], body.subject_id)
    return {"imported": importer.load_samples(db, settings, user["id"], subject["id"], body.track)}


class AssignmentIn(BaseModel):
    track: TrackName
    week_number: int | None = Field(default=None, ge=1, le=tracks.MAX_WEEK)
    week_title: str = Field(default="", max_length=120)


@router.patch("/materials/{document_id}/assignment")
def assign_material(document_id: int, body: AssignmentIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    """Move a document (and its chapters) to another track / week. Chapter progress is keyed by chapter and is kept."""
    return tracks.assign_document(db, user["id"], document_id, body.track, body.week_number, body.week_title)


def _doc(db: sqlite3.Connection, user_id: int, document_id: int) -> dict[str, Any]:
    d = dbm.one(db, "SELECT * FROM documents WHERE id = ? AND user_id = ?", (document_id, user_id))
    if not d:
        raise not_found("Document")
    return d


@router.get("/materials/{document_id}")
def material_detail(document_id: int, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    d = _doc(db, user["id"], document_id)
    d["warnings"] = dbm.loads(d["warnings"], [])
    d["is_sample"] = bool(d["is_sample"])
    d["week_number"] = dbm.scalar(db, "SELECT week_number FROM weeks WHERE id = ?", (d["week_id"],)) if d["week_id"] else None

    blocks = dbm.q(db, """SELECT sb.id, sb.page_number, sb.section, sb.block_type, sb.title, sb.number, sb.term, sb.flagged, sb.flag_reason,
                          substr(sb.body, 1, 160) AS preview, sb.topic_id, t.title AS topic_title
                          FROM source_blocks sb LEFT JOIN topics t ON t.id = sb.topic_id WHERE sb.document_id = ? ORDER BY sb.id""", (document_id,))
    return {"document": d, "blocks": blocks, "pages": d["page_count"],
            "chapters": dbm.q(db, "SELECT id, title FROM chapters WHERE document_id = ? ORDER BY order_index", (document_id,))}


@router.get("/materials/{document_id}/pages/{page}")
def material_page(document_id: int, page: int, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    _doc(db, user["id"], document_id)
    row = dbm.one(db, "SELECT page_number, text FROM document_pages WHERE document_id = ? AND page_number = ?", (document_id, page))
    if not row:
        raise not_found("Page")
    return {"page": row["page_number"], "text": row["text"],
            "blocks": dbm.q(db, "SELECT id, block_type, title, term, flagged FROM source_blocks WHERE document_id = ? AND page_number = ?", (document_id, page))}


@router.get("/materials/{document_id}/file")
def material_file(document_id: int, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db),
                  settings: Settings = Depends(get_settings)) -> FileResponse:
    d = _doc(db, user["id"], document_id)
    matches = list(importer.upload_dir(settings).glob(f"{user['id']}/{d['sha256']}*"))
    if not matches:
        raise not_found("Original file")
    return FileResponse(matches[0], filename=d["filename"], headers={"X-Content-Type-Options": "nosniff"})


@router.delete("/materials/{document_id}")
def delete_material(document_id: int, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db),
                    settings: Settings = Depends(get_settings)) -> dict[str, bool]:
    importer.delete_document(db, settings, user["id"], document_id)
    return {"ok": True}


def _block(db: sqlite3.Connection, user_id: int, block_id: int) -> dict[str, Any]:
    b = dbm.one(db, """SELECT sb.*, d.filename, d.user_id FROM source_blocks sb JOIN documents d ON d.id = sb.document_id
                       WHERE sb.id = ? AND d.user_id = ?""", (block_id, user_id))
    if not b:
        raise not_found("Source passage")
    return b


@router.get("/sources/blocks/{block_id}")
def source_block(block_id: int, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    """The original passage plus the full source page, so the student can inspect it next to generated content."""
    b = _block(db, user["id"], block_id)
    page = None
    if b["page_number"]:
        page = dbm.one(db, "SELECT page_number, text FROM document_pages WHERE document_id = ? AND page_number = ?", (b["document_id"], b["page_number"]))
    return {"block": {k: b[k] for k in ("id", "document_id", "filename", "page_number", "section", "block_type", "title", "number", "term",
                                        "body", "flagged", "flag_reason")}, "page": page}


class FlagIn(BaseModel):
    flagged: bool
    reason: str = Field(default="", max_length=300)


@router.patch("/sources/blocks/{block_id}")
def flag_block(block_id: int, body: FlagIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    _block(db, user["id"], block_id)
    reason = body.reason.strip() or ("Marked by you as unclear or incomplete." if body.flagged else "")
    db.execute("UPDATE source_blocks SET flagged = ?, flag_reason = ? WHERE id = ?", (1 if body.flagged else 0, reason if body.flagged else "", block_id))
    return {"id": block_id, "flagged": body.flagged, "flag_reason": reason if body.flagged else ""}


# --- AI ------------------------------------------------------------------------------------------------

@router.get("/ai/status")
def ai_status(user: dict = Depends(current_user), provider=Depends(get_ai)) -> dict[str, Any]:
    return ai.status(provider)


class AskIn(BaseModel):
    question: str = Field(min_length=3, max_length=1500)
    topic_id: int | None = None


@router.post("/ai/ask")
def ai_ask(body: AskIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db), provider=Depends(get_ai)) -> dict[str, Any]:
    return ai.explain(db, provider, user["id"], body.question, body.topic_id)


class AiExercisesIn(BaseModel):
    topic_id: int
    count: int = Field(default=3, ge=1, le=6)


@router.post("/ai/exercises")
def ai_exercises(body: AiExercisesIn, user: dict = Depends(current_user), db: sqlite3.Connection = Depends(get_db), provider=Depends(get_ai)) -> dict[str, Any]:
    return {"exercises": ai.generate_exercises(db, provider, user["id"], body.topic_id, body.count)}
