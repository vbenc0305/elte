import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { api, errorMessage } from '../api';
import { MasteryBar } from '../components/Charts';
import { Badge, Loadable, MasteryBadge, Notice, PageHeader, ProgressBar, TrackBadge } from '../components/ui';
import { useAsync, useDocumentTitle } from '../hooks';
import { CHAPTER_STATUS_LABEL, LESSON_TYPE_LABEL, pct } from '../lib/format';
import { useToasts } from '../state';
import type { ChapterDetail, LessonBrief } from '../types';

export function ChapterPage() {
  const { id } = useParams();
  const chapter = useAsync((s) => api.get<ChapterDetail>(`/chapters/${id}`, s), [id]);
  useDocumentTitle(chapter.data?.title ?? 'Chapter');
  const nav = useNavigate();
  const { push } = useToasts();
  const [starting, setStarting] = useState(false);
  const [renaming, setRenaming] = useState<number | null>(null);
  const [name, setName] = useState('');

  const startZh = async () => {
    setStarting(true);
    try {
      const r = await api.post<{ assessment: { id: number } }>(`/chapters/${id}/assessment/start`);
      nav(`/assessments/${r.assessment.id}`);
    } catch (e) {
      push({ kind: 'error', title: 'Mini ZH not available', detail: errorMessage(e) });
    } finally {
      setStarting(false);
    }
  };

  const rename = async (topicId: number) => {
    try {
      await api.patch(`/topics/${topicId}`, { title: name });
      setRenaming(null);
      chapter.reload();
    } catch (e) {
      push({ kind: 'error', title: 'Could not rename the topic', detail: errorMessage(e) });
    }
  };

  return (
    <Loadable state={chapter} label="Loading the chapter">
      {(c) => {
        const regular = c.lessons.filter((l) => l.lesson_type !== 'remedial');
        const remedial = c.lessons.filter((l) => l.lesson_type === 'remedial');
        const z = c.zh_state;
        return (
          <>
            <PageHeader
              title={c.title}
              subtitle={c.description}
              actions={
                <>
                  <TrackBadge track={c.track} week={c.week_number} />
                  <Badge tone={c.status === 'completed' ? 'good' : c.status === 'locked' ? 'muted' : 'accent'}>{CHAPTER_STATUS_LABEL[c.status]}</Badge>
                  <Link className="btn btn-ghost" to={`/path?track=${c.track}`}>
                    Back to path
                  </Link>
                </>
              }
            />
            {c.status === 'locked' ? (
              <Notice tone="warn" title="This chapter is locked">
                Pass the Mini ZH of the previous chapter in the same track to open it.
              </Notice>
            ) : (
              <>
                <ProgressBar value={c.progress.percent / 100} label="Chapter progress" tone={c.status === 'completed' ? 'good' : 'accent'} />
                <p className="muted small">
                  {c.progress.lessons_done} of {c.progress.lessons_total} lessons completed
                </p>

                <div className="grid grid-2-1">
                  <section className="card" aria-labelledby="lessons-h">
                    <h2 id="lessons-h">Lessons</h2>
                    <ol className="lesson-list">
                      {regular.map((l) => (
                        <LessonRow key={l.id} lesson={l} />
                      ))}
                    </ol>
                    {remedial.length > 0 && (
                      <>
                        <h3>Remedial lessons</h3>
                        <p className="muted small">Generated from your last Mini ZH to repair specific weaknesses.</p>
                        <ol className="lesson-list">
                          {remedial.map((l) => (
                            <LessonRow key={l.id} lesson={l} />
                          ))}
                        </ol>
                      </>
                    )}
                  </section>

                  <section className="card zh-card" aria-labelledby="zh-h">
                    <span className="eyebrow">Mandatory assessment</span>
                    <h2 id="zh-h">Mini ZH</h2>
                    <p className="muted">
                      {z.question_count} questions covering the whole chapter. You need at least {Math.round(z.pass_threshold * 100)}% to complete it.
                    </p>
                    {z.attempt_count > 0 && (
                      <p>
                        {z.attempt_count} {z.attempt_count === 1 ? 'attempt' : 'attempts'} · best {pct(z.best_score)} · last {pct(z.last_score)}
                      </p>
                    )}
                    {z.passed && <Notice tone="good">Passed. Chapter complete.</Notice>}
                    {!z.passed && !z.eligible && z.reasons.length > 0 && <Notice tone="warn">{z.reasons.join(' ')}</Notice>}
                    {z.remedial && !z.eligible && (
                      <p className="small muted">
                        Remedial progress: {z.remedial.done}/{z.remedial.total}
                      </p>
                    )}
                    {!z.passed && (
                      <button className="btn btn-primary btn-block" disabled={!z.eligible || starting} onClick={() => void startZh()}>
                        {z.in_progress_id ? 'Resume Mini ZH' : z.attempt_count > 0 ? 'Retake with new questions' : 'Start Mini ZH'}
                      </button>
                    )}
                    {z.attempt_count > 0 && (
                      <Link to="/assessments" className="small">
                        Assessment history
                      </Link>
                    )}
                  </section>
                </div>

                <section className="card" aria-labelledby="topics-h">
                  <h2 id="topics-h">Topic mastery</h2>
                  <p className="muted small">Mastery is tracked per concept, from your first attempt at each exercise, so one slip never marks a whole chapter as weak.</p>
                  <div className="table-wrap">
                    <table>
                      <thead>
                        <tr>
                          <th>Topic</th>
                          <th className="num">Accuracy</th>
                          <th>Mastery</th>
                          <th />
                        </tr>
                      </thead>
                      <tbody>
                        {c.topics.map((t) => (
                          <tr key={t.topic_id}>
                            <td>
                              {renaming === t.topic_id ? (
                                <form
                                  className="row"
                                  onSubmit={(e) => {
                                    e.preventDefault();
                                    void rename(t.topic_id);
                                  }}
                                >
                                  <input value={name} onChange={(e) => setName(e.target.value)} aria-label="Topic title" required />
                                  <button className="btn btn-primary small">Save</button>
                                  <button type="button" className="btn btn-ghost small" onClick={() => setRenaming(null)}>
                                    Cancel
                                  </button>
                                </form>
                              ) : (
                                <>
                                  {t.title}{' '}
                                  <button
                                    className="btn btn-ghost small"
                                    onClick={() => {
                                      setRenaming(t.topic_id);
                                      setName(t.title);
                                    }}
                                    aria-label={`Rename ${t.title}`}
                                  >
                                    Rename
                                  </button>
                                </>
                              )}
                            </td>
                            <td className="num">{t.attempts ? pct(t.accuracy) : '–'}</td>
                            <td className="mastery-cell">
                              <MasteryBar value={t.mastery} label={t.title} /> <MasteryBadge label={t.label} />
                              {t.confidence === 'low' && t.attempts > 0 && <span className="muted small"> few data</span>}
                            </td>
                            <td>
                              {t.is_weak && (
                                <Link to="/practice" className="small">
                                  Practise
                                </Link>
                              )}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </section>
              </>
            )}
          </>
        );
      }}
    </Loadable>
  );
}

function LessonRow({ lesson }: { lesson: LessonBrief }) {
  return (
    <li className={lesson.completed ? 'done' : ''}>
      <Link to={`/lessons/${lesson.id}`}>
        <span className="lesson-check" aria-hidden="true">
          {lesson.completed ? '✓' : ''}
        </span>
        <span className="lesson-title">
          {lesson.title}
          <span className="muted small"> {LESSON_TYPE_LABEL[lesson.lesson_type]} · ~{lesson.estimated_duration} min</span>
        </span>
        <span className="sr-only">{lesson.completed ? 'Completed' : 'Not completed'}</span>
      </Link>
    </li>
  );
}
