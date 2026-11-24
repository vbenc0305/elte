"""Lecture material ingestion: text extraction and structure detection.

Pure functions (no database). The output is a `ParsedDocument` of chapters -> topics -> blocks where every
block keeps its page number and the verbatim source text. Nothing is invented: definitions, theorems,
examples and proofs are *located* in the text, never rewritten.
"""
from __future__ import annotations

import io
import re
import unicodedata
from dataclasses import dataclass, field

LABELS = {
    "definition": r"definition|def\.|definíció|értelmezés",
    "theorem": r"theorem|thm\.|tétel",
    "proposition": r"proposition|prop\.|állítás",
    "lemma": r"lemma|segédtétel",
    "corollary": r"corollary|következmény",
    "example": r"example|ex\.|példa|feladat",
    "remark": r"remark|note|megjegyzés|megj\.",
    "proof": r"proof|bizonyítás",
}
_LABEL_RE = re.compile(
    r"^\s*(?:>\s*)?(?:[*_]{1,3})?\s*(?P<label>" + "|".join(f"(?P<{k}>{v})" for k, v in LABELS.items()) + r")\b"
    r"\s*(?P<number>\d+(?:\.\d+)*)?\s*(?:\((?P<title>[^)]{1,120})\))?\s*(?:[*_]{1,3})?\s*[.:]?\s*(?:[*_]{1,3})?\s*(?P<rest>.*)$",
    re.IGNORECASE)
_MD_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
_NUM_HEADING = re.compile(r"^(\d+(?:\.\d+){0,3})[.)]?\s+([A-ZÁÉÍÓÖŐÚÜŰ][^\n]{2,90})$")
_NAMED_HEADING = re.compile(r"^(?:chapter|lecture|előadás|fejezet)\s+\d+\b[:.\s-]*(.*)$", re.IGNORECASE)
_PAGE_MARK = re.compile(r"^\s*(?:<!--\s*page\s*(\d+)\s*-->|-{3,}\s*page\s*(\d+)\s*-{3,})\s*$", re.IGNORECASE)
_PROOF_END = re.compile(r"(∎|□|■|\\blacksquare|\bQ\.?E\.?D\.?\b)")


class ExtractionError(ValueError):
    pass


@dataclass
class Block:
    block_type: str
    title: str
    term: str
    body: str
    page: int | None
    section: str
    flagged: bool = False
    flag_reason: str = ""
    number: str = ""


@dataclass
class ParsedTopic:
    title: str
    blocks: list[Block] = field(default_factory=list)


@dataclass
class ParsedChapter:
    title: str
    topics: list[ParsedTopic] = field(default_factory=list)


@dataclass
class ParsedDocument:
    pages: list[str]
    chapters: list[ParsedChapter]
    warnings: list[str]


# --- extraction -------------------------------------------------------------------------------

def _clean(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).replace("\x00", "").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+\n", "\n", text)
    return re.sub(r"\n{4,}", "\n\n\n", text).strip("\n")


def _decode(data: bytes) -> str:
    for enc in ("utf-8-sig", "cp1250", "latin-1"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def _split_marked_pages(text: str) -> list[str]:
    if "\f" in text:
        return [p for p in text.split("\f")]
    pages: list[list[str]] = [[]]
    for line in text.split("\n"):
        if _PAGE_MARK.match(line):
            pages.append([])
        else:
            pages[-1].append(line)
    if len(pages) > 1:
        # text before the first marker (title, preamble) belongs to the first marked page rather than forming its own page
        pages[1] = pages[0] + pages[1]
        pages = pages[1:]
    return ["\n".join(p) for p in pages]


def extract_pages(filename: str, data: bytes) -> tuple[list[str], list[str]]:
    """Return (pages, warnings) for pdf / docx / txt / md files."""
    name = filename.lower()
    warnings: list[str] = []
    if name.endswith((".txt", ".md", ".markdown", ".tex")):
        pages = _split_marked_pages(_decode(data))
        if len(pages) == 1:
            warnings.append("This file has no page markers; source references use section names instead of page numbers. "
                            "Insert lines like '<!-- page 3 -->' to enable page references.")
    elif name.endswith(".docx"):
        try:
            import docx  # python-docx
        except ImportError as exc:  # pragma: no cover
            raise ExtractionError("DOCX support requires the python-docx package.") from exc
        try:
            document = docx.Document(io.BytesIO(data))
        except Exception as exc:
            raise ExtractionError("The DOCX file could not be read (is it corrupted?).") from exc
        lines: list[str] = []
        for para in document.paragraphs:
            style = (para.style.name or "").lower() if para.style is not None else ""
            text = para.text.strip()
            if not text:
                lines.append("")
            elif style.startswith("heading") or style == "title":
                digits = re.findall(r"\d+", style)
                level = int(digits[0]) if digits else 1
                lines.append("#" * min(level, 6) + " " + text)
            else:
                lines.append(text)
        for table in document.tables:
            for row in table.rows:
                lines.append(" | ".join(c.text.strip() for c in row.cells))
        pages = ["\n".join(lines)]
        warnings.append("DOCX files do not contain page numbers; source references use section names. Equations stored as "
                        "Word objects may not be extracted: check flagged passages.")
    elif name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
        except ImportError as exc:  # pragma: no cover
            raise ExtractionError("PDF support requires the pypdf package.") from exc
        try:
            reader = PdfReader(io.BytesIO(data))
            pages = [(p.extract_text() or "") for p in reader.pages]
        except Exception as exc:
            raise ExtractionError("The PDF could not be read (is it encrypted or corrupted?).") from exc
        empty = [i + 1 for i, p in enumerate(pages) if len(p.strip()) < 20]
        if empty and len(empty) == len(pages):
            raise ExtractionError("No selectable text found. This looks like a scanned PDF; OCR is not supported. "
                                  "Please upload a text-based PDF or paste the text manually.")
        if empty:
            warnings.append(f"No extractable text on page(s) {', '.join(map(str, empty[:10]))} (scanned images or figures).")
        warnings.append("PDF text extraction loses mathematical layout (fractions, matrices, subscripts). "
                        "Compare generated content with the original page using the source viewer.")
    else:
        raise ExtractionError("Unsupported file type. Please upload PDF, DOCX, TXT or Markdown.")
    pages = [_clean(p) for p in pages]
    if not any(p.strip() for p in pages):
        raise ExtractionError("The file contains no text.")
    return pages, warnings


# --- structure detection ----------------------------------------------------------------------

@dataclass
class _Line:
    text: str
    page: int


def _heading(line: str) -> tuple[int, str] | None:
    s = line.strip()
    m = _MD_HEADING.match(s)
    if m:
        return len(m.group(1)), re.sub(r"[*_`]+", "", m.group(2)).strip()
    m = _NAMED_HEADING.match(s)
    if m and len(s) < 100:
        return 0, s
    if _LABEL_RE.match(s) and not s.isupper():
        return None
    m = _NUM_HEADING.match(s)
    if m and not s.endswith((".", ",", ";", ":")) and len(s) < 100 and not re.search(r"[=<>]", s):
        return m.group(1).count(".") + 1, f"{m.group(1)} {m.group(2)}".strip()
    return None


def _is_label(line: str) -> re.Match | None:
    s = line.strip()
    if not s or _MD_HEADING.match(s):
        return None
    m = _LABEL_RE.match(s)
    if not m:
        return None
    # require that the label is followed by punctuation / number / parenthesis / end, to avoid 'Example of a ...' prose
    after = s[m.end("label"):].lstrip("*_ ")
    if not after or after[0] in ".:(" or after[0].isdigit() or m.group("title"):
        return m
    if m.group("rest") and s.split()[0].lower().strip("*_.:") in ("proof", "bizonyítás"):
        return m
    return None


def _kind(m: re.Match) -> str:
    for k in LABELS:
        if m.group(k):
            return k
    return "text"


def _term_of(kind: str, title: str, body: str) -> str:
    if kind != "definition":
        return ""
    if title and len(title) <= 60:
        return title.strip()
    for pat in (r"\*\*([^*\n]{2,60})\*\*", r"(?<![*\w])\*([^*\n]{2,60})\*(?![*\w])", r"(?<![_\w])_([^_\n]{2,60})_(?![_\w])",
                r"\\emph\{([^}]{2,60})\}", r"\\textbf\{([^}]{2,60})\}",
                r"(?:is|are) called (?:an? |the )?([a-zA-Z][\w\s-]{2,50}?)(?:[,.;]| if| provided| when|$)",
                r"(?:we say|say) that .{3,80}? is (?:an? )?([a-zA-Z][\w\s-]{2,40}?)(?:[,.;]| if| provided|$)",
                r"nevezzük (?:az? )?([\wáéíóöőúüű\s-]{2,50}?)(?:[,.;]|$)"):
        m = re.search(pat, body, re.IGNORECASE)
        if m:
            return m.group(1).strip(" *_.,;")
    return ""


def _weird_ratio(s: str) -> float:
    if not s:
        return 0.0
    ok = sum(1 for ch in s if ch.isalnum() or ch.isspace() or ch in ".,;:!?()[]{}+-*/=<>^_|\\$%&'\"–−·×÷≤≥≠≈∈∉⊂⊆∪∩∀∃→⇒⇔∑∏√∞λμπσθαβγδεφψωΔΣΩ")
    return 1 - ok / len(s)


def _quality_flag(kind: str, body: str) -> tuple[bool, str]:
    reasons = []
    if "\ufffd" in body or _weird_ratio(body) > 0.30:
        reasons.append("contains characters that were not extracted cleanly (garbled maths?)")
    if len(body.strip()) < 25 and kind != "text":
        reasons.append("very short: the passage may be incomplete")
    if body.count("$") % 2 == 1:
        reasons.append("unbalanced $ math delimiters")
    if body.count("(") != body.count(")"):
        reasons.append("unbalanced brackets: possibly cut across a page break")
    return bool(reasons), "; ".join(reasons)


def parse_document(pages: list[str], filename: str, split_mode: str = "document") -> ParsedDocument:
    warnings: list[str] = []
    lines: list[_Line] = []
    for pno, text in enumerate(pages, start=1):
        for ln in text.split("\n"):
            lines.append(_Line(ln, pno))
    have_pages = len(pages) > 1

    # 1. headings
    heads = [(i, *h) for i, l in enumerate(lines) if (h := _heading(l.text))]
    levels = sorted({lvl for _, lvl, _ in heads})
    base = re.sub(r"\.[A-Za-z0-9]+$", "", filename).replace("_", " ").strip() or "Lecture"

    # 2. chapter boundaries
    chapter_level = levels[0] if levels else None
    top = [h for h in heads if h[1] == chapter_level] if chapter_level is not None else []
    chapters_raw: list[tuple[str, int, int]] = []  # (title, start_line, end_line)
    if split_mode == "headings" and len(top) >= 2:
        for idx, (i, _, title) in enumerate(top):
            end = top[idx + 1][0] if idx + 1 < len(top) else len(lines)
            chapters_raw.append((title, i + 1, end))
    else:
        title = base
        start = 0
        if top and (len(top) == 1 or levels and top[0][0] <= 3) and (len(top) == 1 or len(levels) > 1):
            # single top-level heading (or a title followed by deeper headings) names the chapter
            title, start = top[0][2], top[0][0] + 1
        chapters_raw.append((title, start, len(lines)))

    chapters: list[ParsedChapter] = []
    for ctitle, s, e in chapters_raw:
        sub = lines[s:e]
        sub_heads = [(i, *h) for i, l in enumerate(sub) if (h := _heading(l.text))]
        sub_levels = sorted({lvl for _, lvl, _ in sub_heads})
        # topic level = shallowest heading level inside the chapter that is deeper than the chapter heading
        topic_level = None
        for lvl in sub_levels:
            if chapter_level is None or lvl > chapter_level or len(chapters_raw) == 1:
                topic_level = lvl
                break
        topic_heads = [h for h in sub_heads if h[1] == topic_level] if topic_level is not None else []
        chapter = ParsedChapter(title=ctitle)
        segments: list[tuple[str, list[_Line]]] = []
        if topic_heads:
            if topic_heads[0][0] > 0 and any(l.text.strip() for l in sub[:topic_heads[0][0]]):
                segments.append(("Introduction", sub[:topic_heads[0][0]]))
            for idx, (i, _, ttitle) in enumerate(topic_heads):
                end = topic_heads[idx + 1][0] if idx + 1 < len(topic_heads) else len(sub)
                segments.append((ttitle, sub[i + 1:end]))
        else:
            segments.append((ctitle, sub))
        for ttitle, seg in segments:
            blocks = _blocks_from_lines(seg, ttitle, have_pages)
            if blocks:
                chapter.topics.append(ParsedTopic(title=re.sub(r"^\d+(?:\.\d+)*[.)]?\s+", "", ttitle), blocks=blocks))
        # no headings: derive topics from definitions
        if len(chapter.topics) == 1 and not topic_heads:
            chapter.topics = _topics_from_blocks(chapter.title, chapter.topics[0].blocks)
        if chapter.topics:
            chapters.append(chapter)
    if not chapters:
        raise ExtractionError("No structured content could be found in the document.")
    n_blocks = sum(len(t.blocks) for c in chapters for t in c.topics)
    n_special = sum(1 for c in chapters for t in c.topics for b in t.blocks if b.block_type != "text")
    if n_special == 0:
        warnings.append("No definitions, theorems or examples were recognised. Label them like 'Definition 1.' / 'Theorem 2 (Name).' "
                        "(English or Hungarian keywords are supported); the text was imported as plain reading material.")
    flagged = sum(1 for c in chapters for t in c.topics for b in t.blocks if b.flagged)
    if flagged:
        warnings.append(f"{flagged} passage(s) were flagged as possibly incomplete or garbled. Review them next to the source.")
    return ParsedDocument(pages=pages, chapters=chapters, warnings=warnings)


def _topics_from_blocks(chapter_title: str, blocks: list[Block]) -> list[ParsedTopic]:
    """No headings: start a new topic at every definition (or at the first block)."""
    topics: list[ParsedTopic] = []
    for b in blocks:
        if b.block_type == "definition" and (not topics or any(x.block_type == "definition" for x in topics[-1].blocks)):
            topics.append(ParsedTopic(title=b.term or b.title or f"Concept {len(topics) + 1}"))
        elif not topics:
            topics.append(ParsedTopic(title=chapter_title))
        topics[-1].blocks.append(b)
    return topics or [ParsedTopic(title=chapter_title, blocks=blocks)]


def _blocks_from_lines(seg: list[_Line], section: str, have_pages: bool) -> list[Block]:
    blocks: list[Block] = []
    cur: dict | None = None
    text_buf: list[_Line] = []

    def flush_text():
        nonlocal text_buf
        text = "\n".join(l.text for l in text_buf).strip()
        if len(text) >= 30:
            flagged, reason = _quality_flag("text", text)
            blocks.append(Block("text", "", "", text, text_buf[0].page if have_pages else None, section, flagged, reason))
        text_buf = []

    def flush_cur():
        nonlocal cur
        if cur is None:
            return
        body = "\n".join(cur["lines"]).strip()
        body = _trim_trailing(body, cur["kind"])
        if cur["kind"] == "proof":
            body = _PROOF_END.sub("", body).strip()
        flagged, reason = _quality_flag(cur["kind"], body)
        title = (cur["title"] or "").strip()
        blocks.append(Block(cur["kind"], title, _term_of(cur["kind"], title, body), body, cur["page"] if have_pages else None,
                            section, flagged, reason, cur["number"] or ""))
        cur = None

    blank_run = 0
    for l in seg:
        m = _is_label(l.text)
        if m:
            flush_cur()
            flush_text()
            kind = _kind(m)
            rest = m.group("rest") or ""
            cur = {"kind": kind, "title": m.group("title") or "", "number": m.group("number"), "page": l.page,
                   "lines": [rest] if rest.strip() else []}
            blank_run = 0
            continue
        if cur is not None:
            if not l.text.strip():
                blank_run += 1
                cur["lines"].append("")
                if cur["kind"] in ("definition", "theorem", "proposition", "lemma", "corollary", "remark") and blank_run >= 2:
                    flush_cur()
                continue
            if cur["kind"] == "proof" and any(_PROOF_END.search(x) for x in cur["lines"][-1:]):
                flush_cur()
                text_buf.append(l)
                continue
            blank_run = 0
            cur["lines"].append(l.text)
        else:
            text_buf.append(l)
    flush_cur()
    flush_text()
    return blocks


def _trim_trailing(body: str, kind: str) -> str:
    """Statements (definition/theorem/...) end after their first paragraph(s); trailing prose is not part of them."""
    if kind in ("example", "proof", "remark"):
        return body[:4000].strip()
    paras = re.split(r"\n\s*\n", body)
    keep = [paras[0]]
    for p in paras[1:]:
        s = p.strip()
        if s and (s[0].islower() or s.startswith(("$$", "\\[", "-", "*", "•", "\\begin")) or re.match(r"^\d+[.)]\s", s)
                  or re.match(r"^(where|then|i\.e\.|that is|hence|és|azaz|ekkor)\b", s, re.IGNORECASE)):
            keep.append(p)
        else:
            break
    return "\n\n".join(keep).strip()[:3000]
