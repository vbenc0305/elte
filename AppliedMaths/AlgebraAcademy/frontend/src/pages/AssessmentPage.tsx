import { useCallback, useEffect, useRef, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { api, ApiError, errorMessage } from '../api';
import { QuestionInput } from '../components/QuestionInput';
import { RichText } from '../components/RichText';
import { SourceChip } from '../components/SourceDrawer';
import { Badge, Loadable, Notice, PageHeader, ProgressBar, ProgressRing } from '../components/ui';
import { useAsync, useDocumentTitle } from '../hooks';
import { compactAnswers, emptySubmission, isFilled, TYPE_LABELS } from '../lib/questions';
import { pct, plural } from '../lib/format';
import { useToasts } from '../state';
import type { Assessment, AssessmentResult, Submission } from '../types';

export function AssessmentPage() {
  const { id } = useParams();
  const data = useAsync((s) => api.get<{ assessment: Assessment | AssessmentResult }>(`/assessments/${id}`, s), [id]);
  useDocumentTitle('Mini ZH');
  return (
    <Loadable state={data} label="Loading the Mini ZH">
      {({ assessment }) =>
        assessment.status === 'submitted' ? <ResultView key={assessment.id} result={assessment} /> : <RunView key={assessment.id} assessment={assessment} />
      }
    </Loadable>
  );
}

interface Attention {
  unanswered: number[];
  unreadable: Array<{ index: number; message: string }>;
}

function RunView({ assessment }: { assessment: Assessment }) {
  const { announce, push } = useToasts();
  const qs = assessment.questions;
  const [answers, setAnswers] = useState<Record<string, Submission>>(() => {
    const init: Record<string, Submission> = {};
    qs.forEach((q, i) => {
      init[String(i)] = { ...emptySubmission(q), ...(assessment.answers[String(i)] ?? {}) };
    });
    return init;
  });
  const [idx, setIdx] = useState(0);
  const [result, setResult] = useState<AssessmentResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [attention, setAttention] = useState<Attention | null>(null);
  const [readable, setReadable] = useState<Record<number, string>>({});
  const started = useRef(Date.now());
  const dirty = useRef(false);
  const latest = useRef(answers);
  latest.current = answers;

  const q = qs[idx];
  const filledCount = qs.filter((qq, i) => isFilled(qq, answers[String(i)])).length;

  const save = useCallback(async () => {
    if (!dirty.current) return;
    dirty.current = false;
    try {
      await api.put(`/assessments/${assessment.id}/answers`, { answers: compactAnswers(latest.current) });
    } catch {
      dirty.current = true;
    }
  }, [assessment.id]);

  // autosave drafts so that a closed tab or lost connection never loses the attempt
  useEffect(() => {
    const t = window.setInterval(() => void save(), 8000);
    return () => {
      window.clearInterval(t);
      void save();
    };
  }, [save]);

  const update = (s: Submission) => {
    dirty.current = true;
    setAnswers((a) => ({ ...a, [String(idx)]: s }));
    setReadable((r) => {
      const { [idx]: _drop, ...rest } = r;
      return rest;
    });
  };

  const checkReadable = async () => {
    try {
      const r = await api.post<{ readable: boolean; message: string }>(`/assessments/${assessment.id}/check`, { index: idx, submission: answers[String(idx)] });
      setReadable((x) => ({ ...x, [idx]: r.readable ? 'ok' : r.message }));
    } catch (e) {
      setReadable((x) => ({ ...x, [idx]: errorMessage(e) }));
    }
  };

  const submit = async (force: boolean) => {
    setBusy(true);
    setError(null);
    try {
      dirty.current = false;
      const r = await api.post<AssessmentResult>(`/assessments/${assessment.id}/submit`, {
        answers: compactAnswers(answers),
        force,
        duration_seconds: Math.round((Date.now() - started.current) / 1000),
      });
      announce(r.events);
      setResult(r);
      window.scrollTo({ top: 0 });
    } catch (e) {
      if (e instanceof ApiError && e.code === 'needs_attention') {
        setAttention(e.details as Attention);
      } else {
        setError(errorMessage(e));
        push({ kind: 'error', title: 'Could not submit', detail: errorMessage(e) });
      }
    } finally {
      setBusy(false);
    }
  };

  if (result) return <ResultView result={result} />;

  const jump = (i: number) => {
    void save();
    setIdx(i);
    window.scrollTo({ top: 0 });
  };

  return (
    <>
      <PageHeader title="Mini ZH" subtitle={`Attempt #${assessment.attempt_number} Â· pass mark ${Math.round(assessment.pass_threshold * 100)}% Â· no hints, no solutions until you submit`} />
      <div className="exam-layout">
        <section className="card exam-main" aria-labelledby="exam-q">
          <div className="question-meta">
            <span className="eyebrow" id="exam-q">
              Question {idx + 1} of {qs.length}
            </span>
            <Badge tone={q.difficulty === 'beginner' ? 'good' : q.difficulty === 'intermediate' ? 'ok' : 'warn'}>{q.difficulty}</Badge>
            <span className="muted small">{TYPE_LABELS[q.type]}</span>
            {q.topic_title && <span className="muted small">Â· {q.topic_title}</span>}
            <SourceChip reference={q.source_reference} />
          </div>
          <RichText text={q.prompt} className="question-prompt" />
          {q.type === 'multi_step' ? (
            <p className="muted">Step-by-step questions are not used in the Mini ZH.</p>
          ) : (
            <QuestionInput q={q} value={answers[String(idx)]} onChange={update} idPrefix={`zh${idx}`} />
          )}
          {readable[idx] && (
            <p className={readable[idx] === 'ok' ? 'form-ok' : 'form-error'} role="status">
              {readable[idx] === 'ok' ? 'Your answer can be read. (Correctness is only revealed after submitting.)' : readable[idx]}
            </p>
          )}
          <div className="question-actions">
            <button className="btn btn-ghost" onClick={() => jump(idx - 1)} disabled={idx === 0}>
              â† Previous
            </button>
            <button className="btn btn-ghost" onClick={() => void checkReadable()} disabled={!isFilled(q, answers[String(idx)])}>
              Check that it can be read
            </button>
            {idx < qs.length - 1 ? (
              <button className="btn btn-primary" onClick={() => jump(idx + 1)}>
                Next â†’
              </button>
            ) : (
              <button className="btn btn-primary" onClick={() => void submit(false)} disabled={busy}>
                {busy ? 'Submittingâ€¦' : 'Submit Mini ZH'}
              </button>
            )}
          </div>
        </section>

        <aside className="card exam-side" aria-label="Question overview">
          <h2>Overview</h2>
          <ProgressBar value={filledCount / qs.length} label="Answered questions" height={6} />
          <p className="muted small">
            {filledCount} of {qs.length} answered. Your draft is saved automatically.
          </p>
          <ol className="qgrid">
            {qs.map((qq, i) => (
              <li key={i}>
                <button className={`qdot ${i === idx ? 'current' : ''} ${isFilled(qq, answers[String(i)]) ? 'filled' : ''}`} onClick={() => jump(i)} aria-label={`Question ${i + 1}${isFilled(qq, answers[String(i)]) ? ', answered' : ', not answered'}`} aria-current={i === idx}>
                  {i + 1}
                </button>
              </li>
            ))}
          </ol>
          <button className="btn btn-secondary btn-block" onClick={() => void submit(false)} disabled={busy}>
            {busy ? 'Submittingâ€¦' : 'Submit now'}
          </button>
          {error && <p className="form-error">{error}</p>}
        </aside>
      </div>

      {attention && (
        <div className="modal-backdrop" role="presentation">
          <div className="modal" role="alertdialog" aria-modal="true" aria-labelledby="att-h">
            <h2 id="att-h">Before you submit</h2>
            {attention.unanswered.length > 0 && (
              <p>
                {plural(attention.unanswered.length, 'question')} unanswered:{' '}
                {attention.unanswered.map((i) => (
                  <button key={i} className="chip chip-button" onClick={() => { setAttention(null); jump(i); }}>
                    Q{i + 1}
                  </button>
                ))}
              </p>
            )}
            {attention.unreadable.length > 0 && (
              <>
                <p>These answers could not be read as mathematics. Fix them so they are not marked wrong:</p>
                <ul className="plain">
                  {attention.unreadable.map((u) => (
                    <li key={u.index}>
                      <button className="chip chip-button" onClick={() => { setAttention(null); jump(u.index); }}>
                        Q{u.index + 1}
                      </button>{' '}
                      {u.message}
                    </li>
                  ))}
                </ul>
              </>
            )}
            <div className="row">
              <button className="btn btn-primary" onClick={() => setAttention(null)}>
                Go back and fix
              </button>
              <button className="btn btn-ghost" onClick={() => { setAttention(null); void submit(true); }}>
                Submit anyway (these count as wrong)
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

function ResultView({ result: r }: { result: AssessmentResult }) {
  const pass = r.passed;
  return (
    <>
      <PageHeader title={`Mini ZH Â· attempt #${r.attempt_number}`} subtitle={pass ? 'You demonstrated mastery of this chapter.' : 'Not yet. This is exactly what the next five lessons are for.'} actions={<Link className="btn btn-ghost" to="/assessments">All assessments</Link>} />
      <section className={`card result-hero ${pass ? 'result-pass' : 'result-fail'}`}>
        <ProgressRing value={r.score} size={140} stroke={11} label="Score">
          <strong className="big">{pct(r.score)}</strong>
          <span className="small muted">pass {Math.round(r.pass_threshold * 100)}%</span>
        </ProgressRing>
        <div>
          <h2>{pass ? 'Passed' : 'Below the pass mark'}</h2>
          <p>
            {r.correct_count} of {r.question_count} questions correct.
            {r.improvement !== null && r.previous_score !== null && (
              <>
                {' '}
                Previous attempt {pct(r.previous_score)}: <strong className={r.improvement >= 0 ? 'text-good' : 'text-bad'}>{r.improvement >= 0 ? '+' : ''}{Math.round(r.improvement * 100)} points</strong>.
              </>
            )}
          </p>
          {r.events && r.events.xp_gained > 0 && <p>+{r.events.xp_gained} XP earned{r.events.level_up ? ` Â· level ${r.events.level} reached` : ''}.</p>}
          {r.self_assessed_count > 0 && <p className="muted small">{plural(r.self_assessed_count, 'question')} (proofs) were scored from your own rubric self-assessment.</p>}
          {pass && r.next_chapter && (
            <div className="row">
              <Link className="btn btn-primary" to="/path">
                Next: {r.next_chapter.title}
              </Link>
              <Link className="btn btn-secondary" to="/review">
                Your concepts are now in the review schedule
              </Link>
            </div>
          )}
          {pass && !r.next_chapter && <p>Every chapter is complete. Your review schedule keeps the knowledge fresh.</p>}
        </div>
      </section>

      {!pass && (
        <section className="card" aria-labelledby="rem-h">
          <h2 id="rem-h">Your five remedial lessons</h2>
          <p className="muted">Each one targets a specific weakness found in this attempt. Complete all five to unlock a new Mini ZH with different questions.</p>
          {r.weak_topics.length > 0 && (
            <ul className="plain">
              {r.weak_topics.map((w) => (
                <li key={w.topic_id}>
                  <strong>{w.title}</strong>: {pct(w.accuracy)} accuracy ({w.missed} of {w.asked} missed)
                </li>
              ))}
            </ul>
          )}
          <ol className="lesson-list">
            {(r.remedial_lessons ?? []).map((l) => (
              <li key={l.id} className={l.completed ? 'done' : ''}>
                <Link to={`/lessons/${l.id}`}>
                  <span className="lesson-check" aria-hidden="true">
                    {l.completed ? 'âœ“' : ''}
                  </span>
                  <span className="lesson-title">{l.title}</span>
                </Link>
              </li>
            ))}
          </ol>
          {r.remedial_lessons && r.remedial_lessons[0] && (
            <Link className="btn btn-primary" to={`/lessons/${r.remedial_lessons[0].id}`}>
              Start remedial lesson 1
            </Link>
          )}
        </section>
      )}

      <section className="card" aria-labelledby="rev-h">
        <h2 id="rev-h">Question review</h2>
        {r.results.map((q) => (
          <details key={q.index} className={`review-q ${q.correct ? 'ok' : 'bad'}`} open={!q.correct}>
            <summary>
              <span className={`mark ${q.correct ? 'ok' : 'bad'}`} aria-hidden="true">
                {q.correct ? 'âœ“' : 'âœ—'}
              </span>
              Question {q.index + 1} Â· {q.topic_title} Â· {q.difficulty}
              <span className="sr-only">{q.correct ? ' correct' : ' incorrect'}</span>
              {q.unanswered && <Badge tone="warn">unanswered</Badge>}
              {q.unreadable && <Badge tone="warn">unreadable</Badge>}
              {q.needs_review && <Badge tone="muted">self-assessed</Badge>}
            </summary>
            <RichText text={q.prompt} />
            <p>
              <span className="eyebrow">Your answer</span> {q.your_answer}
            </p>
            {q.feedback && <p className="muted small">{q.feedback}</p>}
            {!q.correct && (
              <p>
                <span className="eyebrow">Correct answer</span> <RichText text={q.answer} inline={!q.answer.includes('\n')} />
              </p>
            )}
            {q.explanation && <RichText text={q.explanation} />}
            <SourceChip reference={q.source_reference} />
          </details>
        ))}
      </section>
      {r.events?.achievements?.length ? (
        <Notice tone="good" title="Achievements unlocked">
          {r.events.achievements.map((a) => a.name).join(', ')}
        </Notice>
      ) : null}
    </>
  );
}

