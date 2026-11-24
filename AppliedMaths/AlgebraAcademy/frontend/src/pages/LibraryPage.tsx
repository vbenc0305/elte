import { FormEvent, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { api, errorMessage } from '../api';
import { Badge, EmptyState, Loadable, Notice, PageHeader, TrackBadge } from '../components/ui';
import { useAsync, useDocumentTitle } from '../hooks';
import { plural, shortDate, TRACK_LABEL } from '../lib/format';
import { useToasts } from '../state';
import { TRACK_IDS } from '../types';
import type { AiStatus, DocumentSummary, TrackId, WeekSuggestion } from '../types';

interface ImportResult {
  document_id: number;
  chapters: Array<{ id: number; title: string }>;
  warnings: string[];
  track?: TrackId;
  week_number?: number | null;
}

export function LibraryPage() {
  useDocumentTitle('Material Library');
  const docs = useAsync((s) => api.get<{ documents: DocumentSummary[] }>('/materials', s), []);
  const ai = useAsync((s) => api.get<AiStatus>('/ai/status', s), []);
  const { push } = useToasts();
  const [track, setTrack] = useState<TrackId>('current');
  const [weekInput, setWeekInput] = useState<string | null>(null); // null = use the suggested week
  const [weekTitle, setWeekTitle] = useState('');
  const suggestion = useAsync((s) => api.get<WeekSuggestion>(`/weeks/suggest?track=${track}`, s), [track]);
  const week = weekInput ?? (suggestion.data ? String(suggestion.data.week_number) : '');
  const [busy, setBusy] = useState<string | null>(null);
  const [splitMode, setSplitMode] = useState<'document' | 'headings'>('document');
  const [title, setTitle] = useState('');
  const [text, setText] = useState('');
  const [last, setLast] = useState<ImportResult[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  const done = (results: ImportResult[]) => {
    setLast(results);
    docs.reload();
    setWeekInput(null);
    suggestion.reload();
    push({ kind: 'info', title: `Imported ${plural(results.reduce((n, r) => n + r.chapters.length, 0), 'chapter')}`, detail: 'Review them in the Learning Path.' });
  };

  const changeTrack = (t: TrackId) => {
    setTrack(t);
    setWeekInput(null);
  };

  const assignment = () => ({ track, week_number: week ? Number(week) : null, week_title: weekTitle.trim() });

  const upload = async (e: FormEvent) => {
    e.preventDefault();
    const file = fileRef.current?.files?.[0];
    if (!file) return;
    setBusy('upload');
    setError(null);
    try {
      const fd = new FormData();
      fd.append('file', file);
      fd.append('split_mode', splitMode);
      const a = assignment();
      fd.append('track', a.track);
      if (a.week_number) fd.append('week_number', String(a.week_number));
      fd.append('week_title', a.week_title);
      done([await api.post<ImportResult>('/materials/upload', fd)]);
      if (fileRef.current) fileRef.current.value = '';
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(null);
    }
  };

  const paste = async (e: FormEvent) => {
    e.preventDefault();
    setBusy('text');
    setError(null);
    try {
      done([await api.post<ImportResult>('/materials/text', { title, text, split_mode: splitMode, ...assignment() })]);
      setTitle('');
      setText('');
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(null);
    }
  };

  const samples = async () => {
    setBusy('samples');
    setError(null);
    try {
      const r = await api.post<{ imported: ImportResult[] }>('/materials/samples', { track });
      done(r.imported);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(null);
    }
  };

  const remove = async (d: DocumentSummary) => {
    if (!window.confirm(`Delete “${d.filename}”?\n\nIts chapters, lessons, exercises and the progress attached to them are removed too.`)) return;
    try {
      await api.del(`/materials/${d.id}`);
      docs.reload();
    } catch (err) {
      push({ kind: 'error', title: 'Could not delete', detail: errorMessage(err) });
    }
  };

  return (
    <>
      <PageHeader title="Material Library" subtitle="Your lecture documents are the single source of truth. Every definition and theorem shown in lessons links back to the page it came from." />

      <section className={`card track-${track}`} aria-labelledby="assign-h">
        <h2 id="assign-h">Where does the next lecture belong?</h2>
        <div className="grid grid-2">
          <div className="field">
            <label htmlFor="track">Learning track</label>
            <select id="track" value={track} onChange={(e) => changeTrack(e.target.value as TrackId)}>
              {TRACK_IDS.map((t) => (
                <option key={t} value={t}>
                  {TRACK_LABEL[t]}
                  {t === 'foundation' ? ' – catch up on earlier weeks' : ' – stay current with the lectures'}
                </option>
              ))}
            </select>
          </div>
          <div className="row">
            <div className="field">
              <label htmlFor="week">University week</label>
              <input id="week" type="number" min={1} max={60} value={week} onChange={(e) => setWeekInput(e.target.value)} />
            </div>
            <div className="field">
              <label htmlFor="week-title">Week title (optional)</label>
              <input id="week-title" value={weekTitle} maxLength={120} onChange={(e) => setWeekTitle(e.target.value)} placeholder="e.g. Eigenvalues" />
            </div>
          </div>
        </div>
        <p className="muted small">
          {suggestion.data ? `Suggested: Week ${suggestion.data.week_number}. ${suggestion.data.reason}` : 'Looking for the next week…'} Several documents can belong to the same week. Importing never
          changes existing weeks or your progress.
        </p>
      </section>

      <div className="grid grid-2">
        <form className="card" onSubmit={(e) => void upload(e)} aria-labelledby="up-h">
          <h2 id="up-h">Upload a lecture</h2>
          <div className="field">
            <label htmlFor="file">PDF, DOCX, TXT or Markdown</label>
            <input id="file" ref={fileRef} type="file" accept=".pdf,.docx,.txt,.md,.markdown" required />
          </div>
          <div className="field">
            <label htmlFor="split">How to build chapters</label>
            <select id="split" value={splitMode} onChange={(e) => setSplitMode(e.target.value as typeof splitMode)}>
              <option value="document">One chapter per document (one lecture = one chapter)</option>
              <option value="headings">Split a long document at its top-level headings</option>
            </select>
          </div>
          <button className="btn btn-primary" disabled={busy !== null}>
            {busy === 'upload' ? 'Importing…' : 'Import lecture'}
          </button>
          <p className="muted small">Text is extracted locally. Scanned PDFs without a text layer cannot be read (no OCR); you will be warned if that happens.</p>
        </form>

        <form className="card" onSubmit={(e) => void paste(e)} aria-labelledby="paste-h">
          <h2 id="paste-h">Paste lecture text</h2>
          <div className="field">
            <label htmlFor="title">Title</label>
            <input id="title" value={title} onChange={(e) => setTitle(e.target.value)} required maxLength={120} placeholder="e.g. Lecture 4: Determinants" />
          </div>
          <div className="field">
            <label htmlFor="text">Text (Markdown and $LaTeX$ supported)</label>
            <textarea id="text" rows={6} value={text} onChange={(e) => setText(e.target.value)} required minLength={20} placeholder={'## 1. Vector spaces\n**Definition 1.** Let $F$ be a field …'} />
          </div>
          <button className="btn btn-secondary" disabled={busy !== null}>
            {busy === 'text' ? 'Importing…' : 'Import text'}
          </button>
          <p className="muted small">This manual workflow needs no AI. Keep “Definition”, “Theorem”, “Example” labels in your text so they are recognised.</p>
        </form>
      </div>

      {error && <Notice tone="bad">{error}</Notice>}
      {last && (
        <Notice tone="good" title="Import finished">
          {last.map((r) => (
            <div key={r.document_id}>
              {r.track && <TrackBadge track={r.track} week={r.week_number} />} {plural(r.chapters.length, 'chapter')} created:{' '}
              {r.chapters.map((c) => <Link key={c.id} to={`/chapters/${c.id}`}>{c.title} </Link>)}
              {r.warnings.map((w, i) => (
                <p key={i} className="small">⚠ {w}</p>
              ))}
            </div>
          ))}
        </Notice>
      )}

      <section aria-labelledby="docs-h" className="stack">
        <div className="path-head">
          <h2 id="docs-h">Your documents</h2>
          <button className="btn btn-ghost" onClick={() => void samples()} disabled={busy !== null}>
            {busy === 'samples' ? 'Loading…' : 'Load sample lectures'}
          </button>
        </div>
        <Loadable state={docs} label="Loading documents">
          {(d) =>
            d.documents.length === 0 ? (
              <EmptyState title="No documents yet">
                Upload a lecture above. Want to explore first? “Load sample lectures” adds short demonstration lectures to the selected track, clearly marked as samples, which you can delete at any time.
              </EmptyState>
            ) : (
              <ul className="doc-list">
                {d.documents.map((doc) => (
                  <li key={doc.id} className="card">
                    <div className="path-head">
                      <div>
                        <h3>
                          <Link to={`/library/${doc.id}`}>{doc.filename}</Link> {doc.is_sample && <Badge tone="warn">Sample</Badge>}{' '}
                          <TrackBadge track={doc.track} week={doc.week_number} />
                        </h3>
                        <p className="muted small">
                          {plural(doc.page_count, 'page')} · {plural(doc.block_count, 'passage')} recognised · uploaded {shortDate(doc.uploaded_at)}
                          {doc.flagged_blocks > 0 && ` · ${doc.flagged_blocks} flagged`}
                        </p>
                      </div>
                      <div className="row">
                        <Link className="btn btn-secondary small" to={`/library/${doc.id}`}>
                          Open
                        </Link>
                        <button className="btn btn-ghost small" onClick={() => void remove(doc)}>
                          Delete
                        </button>
                      </div>
                    </div>
                    {doc.chapters.length > 0 && (
                      <p className="small">
                        Chapters:{' '}
                        {doc.chapters.map((c) => (
                          <Link key={c.id} to={`/chapters/${c.id}`} className="chip">
                            {c.title}
                          </Link>
                        ))}
                      </p>
                    )}
                    {doc.warnings.map((w, i) => (
                      <p key={i} className="small text-warn">⚠ {w}</p>
                    ))}
                    <AssignControl doc={doc} onDone={() => docs.reload()} />
                  </li>
                ))}
              </ul>
            )
          }
        </Loadable>
      </section>

      <Loadable state={ai}>
        {(a) => (
          <section className="card" aria-labelledby="ai-h">
            <h2 id="ai-h">AI assistance: {a.configured ? `enabled (${a.provider})` : 'not configured'}</h2>
            <div className="grid grid-2">
              <div>
                <h3>Works without AI</h3>
                <ul>{a.works_without_ai.map((x) => <li key={x}>{x}</li>)}</ul>
              </div>
              <div>
                <h3>{a.configured ? 'Uses AI' : 'Needs AI configuration'}</h3>
                <ul>{a.requires_ai.map((x) => <li key={x}>{x}</li>)}</ul>
              </div>
            </div>
            {!a.configured && <p className="muted small">{a.setup}</p>}
          </section>
        )}
      </Loadable>
    </>
  );
}

/** Move a document (and its chapters) to another track / week without touching any progress. */
function AssignControl({ doc, onDone }: { doc: DocumentSummary; onDone: () => void }) {
  const { push } = useToasts();
  const [open, setOpen] = useState(false);
  const [track, setTrack] = useState<TrackId>(doc.track);
  const [week, setWeek] = useState(doc.week_number ? String(doc.week_number) : '');
  const [busy, setBusy] = useState(false);

  const apply = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    try {
      await api.patch(`/materials/${doc.id}/assignment`, { track, week_number: week ? Number(week) : null });
      push({ kind: 'info', title: 'Assignment updated', detail: 'Chapter progress was kept.' });
      setOpen(false);
      onDone();
    } catch (err) {
      push({ kind: 'error', title: 'Could not change the assignment', detail: errorMessage(err) });
    } finally {
      setBusy(false);
    }
  };

  if (!open) {
    return (
      <p>
        <button className="btn btn-ghost small" onClick={() => setOpen(true)}>
          Change track or week
        </button>
      </p>
    );
  }
  return (
    <form className={`row track-${track}`} onSubmit={(e) => void apply(e)} aria-label={`Assign ${doc.filename}`}>
      <div className="field">
        <label htmlFor={`as-track-${doc.id}`}>Track</label>
        <select id={`as-track-${doc.id}`} value={track} onChange={(e) => setTrack(e.target.value as TrackId)}>
          {TRACK_IDS.map((t) => (
            <option key={t} value={t}>
              {TRACK_LABEL[t]}
            </option>
          ))}
        </select>
      </div>
      <div className="field">
        <label htmlFor={`as-week-${doc.id}`}>Week</label>
        <input id={`as-week-${doc.id}`} type="number" min={1} max={60} value={week} onChange={(e) => setWeek(e.target.value)} />
      </div>
      <button className="btn btn-primary small" disabled={busy}>
        Apply
      </button>
      <button type="button" className="btn btn-ghost small" onClick={() => setOpen(false)}>
        Cancel
      </button>
      <span className="muted small">Your chapter progress is not changed.</span>
    </form>
  );
}
