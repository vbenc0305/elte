import { FormEvent, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { api, errorMessage } from '../api';
import { Badge, EmptyState, Loadable, LinkButton, Notice, PageHeader, ProgressBar } from '../components/ui';
import { useAsync, useDocumentTitle } from '../hooks';
import { CHAPTER_STATUS_LABEL, pct, TRACK_LABEL, weekLabel } from '../lib/format';
import { useToasts } from '../state';
import { TRACK_IDS } from '../types';
import type { ChapterCard, Subject, TrackId, WeekRecord } from '../types';

interface PathData {
  subject: Subject;
  chapters: ChapterCard[];
  weeks: WeekRecord[];
}

const TONE = { locked: 'muted', available: 'accent', in_progress: 'warn', completed: 'good' } as const;
const PURPOSE: Record<TrackId, string> = {
  foundation: 'Catch up and consolidate the material of the weeks already covered.',
  current: 'Stay up to date with the ongoing university lectures. New weeks appear here as you import them.',
};

function parseTrack(value: string | null): TrackId | null {
  return value === 'foundation' || value === 'current' ? value : null;
}

export function LearningPath() {
  useDocumentTitle('Learning Path');
  const path = useAsync((s) => api.get<PathData>('/path', s), []);
  const { push } = useToasts();
  const [params, setParams] = useSearchParams();
  const [editing, setEditing] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);

  const move = async (data: PathData, chapter: ChapterCard, delta: number) => {
    const order = data.chapters.map((c) => c.id);
    const i = order.indexOf(chapter.id);
    const j = i + delta;
    const other = data.chapters[j];
    if (!other || other.track !== chapter.track || other.week_number !== chapter.week_number) return;
    [order[i], order[j]] = [order[j], order[i]];
    setBusy(true);
    try {
      const r = await api.post<PathData>(`/subjects/${data.subject.id}/chapters/reorder`, { order });
      path.setData(r);
    } catch (e) {
      push({ kind: 'error', title: 'Could not reorder', detail: errorMessage(e) });
    } finally {
      setBusy(false);
    }
  };

  const save = async (e: FormEvent, c: ChapterCard, title: string, description: string) => {
    e.preventDefault();
    try {
      await api.patch(`/chapters/${c.id}`, { title, description });
      setEditing(null);
      path.reload();
    } catch (err) {
      push({ kind: 'error', title: 'Could not save', detail: errorMessage(err) });
    }
  };

  return (
    <>
      <PageHeader
        title="Learning Path"
        subtitle="Two independent tracks. Within each track, pass a chapter's Mini ZH with at least 80% to unlock the next one."
        actions={
          <LinkButton to="/library" variant="secondary">
            Import material
          </LinkButton>
        }
      />
      <Loadable state={path} label="Loading the path">
        {(d) => {
          const counts = Object.fromEntries(
            TRACK_IDS.map((t) => {
              const mine = d.chapters.filter((c) => c.track === t);
              return [t, { total: mine.length, done: mine.filter((c) => c.status === 'completed').length }];
            }),
          ) as Record<TrackId, { total: number; done: number }>;
          const track: TrackId = parseTrack(params.get('track')) ?? (counts.current.total ? 'current' : 'foundation');
          const chapters = d.chapters.filter((c) => c.track === track);
          const groups: Array<{ week: number | null; title: string; items: ChapterCard[] }> = [];
          for (const c of chapters) {
            const last = groups[groups.length - 1];
            if (last && last.week === c.week_number) last.items.push(c);
            else groups.push({ week: c.week_number, title: c.week_title ?? '', items: [c] });
          }
          return (
            <>
              <div className="track-tabs" role="tablist" aria-label="Learning track">
                {TRACK_IDS.map((t) => (
                  <button
                    key={t}
                    role="tab"
                    aria-selected={track === t}
                    className={`track-tab track-${t} ${track === t ? 'active' : ''}`}
                    onClick={() => setParams({ track: t }, { replace: true })}
                  >
                    {TRACK_LABEL[t]} · {counts[t].done}/{counts[t].total} chapters
                  </button>
                ))}
              </div>
              <p className="muted">
                {d.subject.name} · {PURPOSE[track]}
              </p>
              {chapters.length === 0 ? (
                <EmptyState title={`No material in the ${TRACK_LABEL[track]} yet`} action={<LinkButton to="/library">Import a lecture</LinkButton>}>
                  {track === 'foundation'
                    ? 'Import the lectures of the weeks you want to catch up on and assign them to the Foundation Track.'
                    : 'Import the latest lecture and assign it to the Current Semester Track. The next university week is suggested for you.'}
                </EmptyState>
              ) : (
                <div className={`track-${track}`}>
                  {groups.map((g) => (
                    <section key={g.week ?? 'none'} aria-label={weekLabel(g.week)}>
                      <div className="week-group">
                        <h2>{weekLabel(g.week)}</h2>
                        {g.title && <span className="muted">{g.title}</span>}
                        <span className="muted small">
                          {g.items.filter((c) => c.status === 'completed').length}/{g.items.length} chapters
                        </span>
                      </div>
                      <ol className="path">
                        {g.items.map((c, i) => (
                          <li key={c.id} className={`path-node status-${c.status}`}>
                            <div className="path-marker" aria-hidden="true">
                              {c.status === 'completed' ? '✓' : c.status === 'locked' ? '–' : i + 1}
                            </div>
                            <div className="card path-card">
                              {editing === c.id ? (
                                <EditForm chapter={c} onCancel={() => setEditing(null)} onSave={(e, t, desc) => void save(e, c, t, desc)} />
                              ) : (
                                <>
                                  <div className="path-head">
                                    <div>
                                      <h3>{c.title}</h3>
                                      <p className="muted small">{c.description}</p>
                                    </div>
                                    <Badge tone={TONE[c.status]}>{CHAPTER_STATUS_LABEL[c.status]}</Badge>
                                  </div>
                                  {c.status === 'locked' ? (
                                    <p className="muted">Locked: complete the Mini ZH of the previous chapter in this track first.</p>
                                  ) : (
                                    <>
                                      <ProgressBar value={c.progress.percent / 100} label={`${c.title} progress`} tone={c.status === 'completed' ? 'good' : 'accent'} />
                                      <div className="meta-row">
                                        <span>
                                          {c.progress.lessons_done}/{c.progress.lessons_total} lessons
                                        </span>
                                        <span>{c.topic_count} topics</span>
                                        <span>Mini ZH: {c.zh.attempts === 0 ? 'not taken' : `best ${pct(c.zh.best_score)} · ${c.zh.attempts} ${c.zh.attempts === 1 ? 'attempt' : 'attempts'}`}</span>
                                        {c.mastery !== null && <span>Mastery {pct(c.mastery)}</span>}
                                        {c.weak_topics > 0 && <span className="text-bad">{c.weak_topics} weak {c.weak_topics === 1 ? 'topic' : 'topics'}</span>}
                                      </div>
                                      {c.status !== 'completed' && c.zh.reasons.length > 0 && <p className="muted small">Mini ZH: {c.zh.reasons.join(' ')}</p>}
                                    </>
                                  )}
                                  <div className="row">
                                    {c.status !== 'locked' && (
                                      <>
                                        {c.progress.next_lesson_id && c.status !== 'completed' && <LinkButton to={`/lessons/${c.progress.next_lesson_id}`}>{c.progress.lessons_done === 0 ? 'Start' : 'Continue'}</LinkButton>}
                                        {c.zh.eligible && c.status !== 'completed' && <LinkButton to="/assessments">Take the Mini ZH</LinkButton>}
                                        <Link className="btn btn-secondary" to={`/chapters/${c.id}`}>
                                          Open chapter
                                        </Link>
                                      </>
                                    )}
                                    <span className="spacer" />
                                    <button className="btn btn-ghost small" onClick={() => void move(d, c, -1)} disabled={busy || i === 0} aria-label={`Move ${c.title} up`}>
                                      Move up
                                    </button>
                                    <button className="btn btn-ghost small" onClick={() => void move(d, c, 1)} disabled={busy || i === g.items.length - 1} aria-label={`Move ${c.title} down`}>
                                      Move down
                                    </button>
                                    <button className="btn btn-ghost small" onClick={() => setEditing(c.id)}>
                                      Edit
                                    </button>
                                  </div>
                                </>
                              )}
                            </div>
                          </li>
                        ))}
                      </ol>
                    </section>
                  ))}
                </div>
              )}
              <Notice title="Two tracks, measured separately">
                Finishing a chapter here never marks the matching chapter in the other track as done, even when they cover the same concepts. Chapters can be reordered only within
                their own week, and a chapter you have already started never gets locked again.
              </Notice>
            </>
          );
        }}
      </Loadable>
    </>
  );
}

function EditForm({ chapter, onSave, onCancel }: { chapter: ChapterCard; onSave: (e: FormEvent, title: string, description: string) => void; onCancel: () => void }) {
  const [title, setTitle] = useState(chapter.title);
  const [description, setDescription] = useState(chapter.description);
  return (
    <form onSubmit={(e) => onSave(e, title, description)} className="stack">
      <div className="field">
        <label htmlFor={`t${chapter.id}`}>Chapter title</label>
        <input id={`t${chapter.id}`} value={title} onChange={(e) => setTitle(e.target.value)} required maxLength={200} />
      </div>
      <div className="field">
        <label htmlFor={`d${chapter.id}`}>Description</label>
        <textarea id={`d${chapter.id}`} rows={2} value={description} onChange={(e) => setDescription(e.target.value)} maxLength={2000} />
      </div>
      <div className="row">
        <button className="btn btn-primary" disabled={!title.trim()}>
          Save
        </button>
        <button type="button" className="btn btn-ghost" onClick={onCancel}>
          Cancel
        </button>
      </div>
    </form>
  );
}
