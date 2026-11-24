import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { api, errorMessage } from '../api';
import { ScoreChart } from '../components/Charts';
import { Badge, EmptyState, Loadable, Notice, PageHeader, ProgressBar, TrackBadge } from '../components/ui';
import { useAsync, useDocumentTitle } from '../hooks';
import { CHAPTER_STATUS_LABEL, pct, shortDate } from '../lib/format';
import { useToasts } from '../state';
import type { HistoryEntry, ZhState } from '../types';

export function AssessmentsPage() {
  useDocumentTitle('Assessments');
  const overview = useAsync((s) => api.get<{ chapters: ZhState[] }>('/assessments', s), []);
  const history = useAsync((s) => api.get<{ attempts: HistoryEntry[] }>('/assessments/history', s), []);
  const nav = useNavigate();
  const { push } = useToasts();
  const [busy, setBusy] = useState<number | null>(null);

  const start = async (c: ZhState) => {
    setBusy(c.chapter_id);
    try {
      if (c.in_progress_id) return nav(`/assessments/${c.in_progress_id}`);
      const r = await api.post<{ assessment: { id: number } }>(`/chapters/${c.chapter_id}/assessment/start`);
      nav(`/assessments/${r.assessment.id}`);
    } catch (e) {
      push({ kind: 'error', title: 'Mini ZH not available', detail: errorMessage(e) });
    } finally {
      setBusy(null);
    }
  };

  return (
    <>
      <PageHeader title="Assessments" subtitle="Every chapter ends with a Mini ZH. Pass it with at least 80% to complete the chapter and unlock the next." />
      <Loadable state={overview} label="Loading assessments">
        {(o) =>
          o.chapters.length === 0 ? (
            <EmptyState title="No chapters yet">Import lecture material to generate chapters and their Mini ZH.</EmptyState>
          ) : (
            <div className="stack">
              {o.chapters.map((c) => {
                const attempts = (history.data?.attempts ?? []).filter((a) => a.chapter_id === c.chapter_id);
                return (
                  <section key={c.chapter_id} className="card" aria-labelledby={`zh-${c.chapter_id}`}>
                    <div className="path-head">
                      <div>
                        <h2 id={`zh-${c.chapter_id}`}>{c.chapter_title}</h2>
                        <p>
                          <TrackBadge track={c.track} week={c.week_number} />
                        </p>
                        <p className="muted small">
                          {c.question_count} questions · pass mark {Math.round(c.pass_threshold * 100)}% · {CHAPTER_STATUS_LABEL[c.chapter_status]}
                        </p>
                      </div>
                      {c.passed ? <Badge tone="good">Passed · best {pct(c.best_score)}</Badge> : c.attempt_count > 0 ? <Badge tone="warn">Best {pct(c.best_score)}</Badge> : <Badge tone="muted">Not taken</Badge>}
                    </div>

                    {c.chapter_status === 'locked' && <p className="muted">Locked until the previous chapter is completed.</p>}
                    {!c.passed && c.chapter_status !== 'locked' && !c.eligible && c.reasons.length > 0 && <Notice tone="warn">{c.reasons.join(' ')}</Notice>}

                    {c.remedial && !c.passed && (
                      <div>
                        <h3>
                          Remedial lessons ({c.remedial.done}/{c.remedial.total})
                        </h3>
                        <ProgressBar value={c.remedial.done / c.remedial.total} label="Remedial lessons completed" tone="warn" height={6} />
                        <ol className="lesson-list">
                          {c.remedial.lessons.map((l) => (
                            <li key={l.id} className={l.completed ? 'done' : ''}>
                              <Link to={`/lessons/${l.id}`}>
                                <span className="lesson-check" aria-hidden="true">
                                  {l.completed ? '✓' : ''}
                                </span>
                                <span className="lesson-title">{l.title}</span>
                              </Link>
                            </li>
                          ))}
                        </ol>
                        <p className="muted small">After all five, a new Mini ZH with different questions unlocks.</p>
                      </div>
                    )}

                    {attempts.length > 0 && (
                      <div className="grid grid-2-1">
                        <div className="table-wrap">
                          <table>
                            <caption className="sr-only">Attempt history for {c.chapter_title}</caption>
                            <thead>
                              <tr>
                                <th>Attempt</th>
                                <th>Date</th>
                                <th className="num">Score</th>
                                <th>Change</th>
                                <th>Result</th>
                                <th />
                              </tr>
                            </thead>
                            <tbody>
                              {attempts.map((a) => (
                                <tr key={a.id}>
                                  <td>#{a.attempt_number}</td>
                                  <td>{shortDate(a.submitted_at)}</td>
                                  <td className="num">{pct(a.score)}</td>
                                  <td className={a.improvement === null ? '' : a.improvement >= 0 ? 'text-good' : 'text-bad'}>
                                    {a.improvement === null ? '–' : `${a.improvement >= 0 ? '+' : ''}${Math.round(a.improvement * 100)} pts`}
                                  </td>
                                  <td>{a.passed ? <Badge tone="good">Passed</Badge> : <Badge tone="warn">Below 80%</Badge>}</td>
                                  <td>
                                    <Link to={`/assessments/${a.id}`}>Review</Link>
                                  </td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                        <ScoreChart points={attempts.map((a) => ({ label: `Attempt ${a.attempt_number}`, value: a.score }))} threshold={c.pass_threshold} ariaLabel={`Score trend for ${c.chapter_title}`} />
                      </div>
                    )}

                    {!c.passed && c.chapter_status !== 'locked' && (
                      <div className="row">
                        <button className="btn btn-primary" disabled={(!c.eligible && !c.in_progress_id) || busy === c.chapter_id} onClick={() => void start(c)}>
                          {c.in_progress_id ? 'Resume Mini ZH' : c.attempt_count > 0 ? `Start attempt #${c.attempt_count + 1} (new questions)` : 'Start Mini ZH'}
                        </button>
                      </div>
                    )}
                  </section>
                );
              })}
            </div>
          )
        }
      </Loadable>
    </>
  );
}
