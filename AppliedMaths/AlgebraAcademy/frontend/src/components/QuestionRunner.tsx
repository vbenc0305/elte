import { useEffect, useRef, useState } from 'react';
import { errorMessage } from '../api';
import { emptySubmission, isFilled, TYPE_LABELS } from '../lib/questions';
import type { GameEvents, QuestionView, Submission } from '../types';
import { Feedback, inputErrorMessage, Outcome, QuestionBackend } from './Feedback';
import { GuidedRunner } from './GuidedRunner';
import { QuestionInput } from './QuestionInput';
import { RichText } from './RichText';
import { SourceChip } from './SourceDrawer';
import { Badge } from './ui';

export type { QuestionBackend } from './Feedback';

interface Props {
  q: QuestionView;
  backend: QuestionBackend;
  /** Called after every graded attempt or reveal. */
  onOutcome?: (correct: boolean, events?: GameEvents) => void;
  label?: string;
  /** The exercise was already solved earlier (lesson re-visit). */
  solved?: boolean;
  /** Lock the form after a graded attempt (review items can only be answered once). */
  singleAttempt?: boolean;
}

export function QuestionRunner({ q, backend, onOutcome, label, solved = false, singleAttempt = false }: Props) {
  if (q.type === 'multi_step') return <GuidedRunner q={q} backend={backend} onOutcome={onOutcome} label={label} solved={solved} />;
  return <SingleRunner q={q} backend={backend} onOutcome={onOutcome} label={label} solved={solved} singleAttempt={singleAttempt} />;
}

function SingleRunner({ q, backend, onOutcome, label, solved, singleAttempt }: Props) {
  const [sub, setSub] = useState<Submission>(() => emptySubmission(q));
  const [hints, setHints] = useState<string[]>([]);
  const [hintTotal, setHintTotal] = useState(q.hint_count);
  const [outcome, setOutcome] = useState<Outcome | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const started = useRef(Date.now());
  const seconds = () => Math.round((Date.now() - started.current) / 1000);

  useEffect(() => {
    started.current = Date.now();
  }, [q]);

  const locked = busy || (outcome !== null && (outcome.result?.correct || outcome.revealed || singleAttempt === true));
  const canSubmit = isFilled(q, sub) && !locked;

  const submit = async () => {
    if (!canSubmit) return;
    setBusy(true);
    setError(null);
    try {
      const r = await backend.attempt(sub, hints.length, seconds());
      setOutcome({ result: r.result, solution: r.solution, revealed: false });
      onOutcome?.(r.result.correct, r.events);
    } catch (e) {
      setError(inputErrorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  const nextHint = async () => {
    setError(null);
    try {
      const r = await backend.hint(hints.length);
      setHints((h) => [...h, r.hint]);
      setHintTotal(r.total);
    } catch (e) {
      setError(errorMessage(e));
    }
  };

  const reveal = async () => {
    if (!backend.reveal) return;
    if (!window.confirm('Show the full solution? It counts as an unsuccessful attempt for this exercise.')) return;
    setBusy(true);
    try {
      const r = await backend.reveal(hints.length);
      setOutcome({ result: null, solution: r.solution, revealed: true });
      onOutcome?.(false, r.events);
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  const retry = () => {
    setOutcome(null);
    setError(null);
  };

  const hintsLeft = hintTotal === 0 || hints.length < hintTotal;
  const done = outcome?.result?.correct || outcome?.revealed;

  return (
    <form
      className={`question ${done ? 'question-done' : ''}`}
      onSubmit={(e) => {
        e.preventDefault();
        void submit();
      }}
      aria-label={label ?? 'Exercise'}
    >
      <div className="question-meta">
        {label && <span className="question-label">{label}</span>}
        <Badge tone={q.difficulty === 'beginner' ? 'good' : q.difficulty === 'intermediate' ? 'ok' : 'warn'}>{q.difficulty}</Badge>
        <span className="muted small">{TYPE_LABELS[q.type]}</span>
        {solved && !outcome && <Badge tone="good">solved earlier</Badge>}
        {q.origin === 'source' && <Badge tone="accent">from your lecture</Badge>}
        <SourceChip reference={q.source_reference} />
      </div>
      <RichText text={q.prompt} className="question-prompt" />
      <QuestionInput q={q} value={sub} onChange={setSub} disabled={locked} idPrefix={`q${q.id ?? label ?? 'x'}`} onEnter={q.type === 'proof' ? undefined : () => void submit()} />

      {hints.length > 0 && (
        <ol className="hints" aria-label="Hints">
          {hints.map((h, i) => (
            <li key={i}>
              <span className="eyebrow">Hint {i + 1}</span> <RichText text={h} inline />
            </li>
          ))}
        </ol>
      )}
      {error && (
        <p className="form-error" role="alert">
          {error}
        </p>
      )}

      <div className="question-actions">
        {!done && !outcome && (
          <button type="submit" className="btn btn-primary" disabled={!canSubmit}>
            {busy ? 'Checkingâ€¦' : q.type === 'proof' ? 'Submit self-assessment' : 'Check answer'}
          </button>
        )}
        {outcome && !done && !singleAttempt && (
          <button type="button" className="btn btn-primary" onClick={retry}>
            Try again
          </button>
        )}
        {!done && !singleAttempt && hintsLeft && q.hint_count > 0 && (
          <button type="button" className="btn btn-ghost" onClick={() => void nextHint()}>
            {hints.length === 0 ? 'Show a hint' : `Next hint (${hints.length}/${hintTotal})`}
          </button>
        )}
        {singleAttempt && !outcome && q.hint_count > 0 && hintsLeft && (
          <button type="button" className="btn btn-ghost" onClick={() => void nextHint()}>
            {hints.length === 0 ? 'Show a hint' : `Next hint (${hints.length}/${hintTotal})`}
          </button>
        )}
        {!done && !singleAttempt && backend.reveal && (
          <button type="button" className="btn btn-ghost" onClick={() => void reveal()} disabled={busy}>
            Show solution
          </button>
        )}
      </div>
      {!outcome && !isFilled(q, sub) && q.type !== 'multiple_choice' && <p className="muted small">Complete the answer to enable checking.</p>}
      {outcome && <Feedback {...outcome} />}
    </form>
  );
}
