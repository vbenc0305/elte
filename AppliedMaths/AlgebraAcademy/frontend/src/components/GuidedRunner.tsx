import { useEffect, useRef, useState } from 'react';
import { errorMessage } from '../api';
import { emptySubmission, isFilled, STAGES } from '../lib/questions';
import type { GameEvents, GradeResult, QuestionView, Solution, Submission } from '../types';
import { Feedback, inputErrorMessage, QuestionBackend } from './Feedback';
import { QuestionInput } from './QuestionInput';
import { RichText } from './RichText';
import { Badge } from './ui';

interface Props {
  q: QuestionView;
  backend: QuestionBackend;
  onOutcome?: (correct: boolean, events?: GameEvents) => void;
  label?: string;
  solved?: boolean;
}

interface StepState {
  result: GradeResult | null;
  explanation: string;
  hints: string[];
}

/** Five-stage guided problem: understand, identify the concept, choose a method, calculate, interpret. */
export function GuidedRunner({ q, backend, onOutcome, label, solved }: Props) {
  const steps = q.steps ?? [];
  const [answers, setAnswers] = useState<Submission[]>(() => steps.map((s) => emptySubmission(s)));
  const [state, setState] = useState<StepState[]>(() => steps.map(() => ({ result: null, explanation: '', hints: [] })));
  const [current, setCurrent] = useState(0);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [final, setFinal] = useState<{ result: GradeResult | null; solution: Solution | null; revealed: boolean } | null>(null);
  const started = useRef(Date.now());
  const heading = useRef<HTMLHeadingElement>(null);

  useEffect(() => {
    heading.current?.focus({ preventScroll: true });
  }, [current]);

  const step = steps[current];
  const st = state[current];
  const stepDone = !!st?.result?.correct;
  const allDone = state.every((s) => s.result?.correct);
  const hintsUsed = state.reduce((n, s) => n + s.hints.length, 0);

  const patchState = (i: number, patch: Partial<StepState>) => setState((arr) => arr.map((s, j) => (j === i ? { ...s, ...patch } : s)));

  const check = async () => {
    if (!backend.stepCheck || !step) return;
    setBusy(true);
    setError(null);
    try {
      const r = await backend.stepCheck(current, answers[current]);
      patchState(current, { result: r.result, explanation: r.explanation });
    } catch (e) {
      setError(inputErrorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  const hint = async () => {
    setError(null);
    try {
      const r = await backend.hint(st.hints.length, current);
      patchState(current, { hints: [...st.hints, r.hint] });
    } catch (e) {
      setError(errorMessage(e));
    }
  };

  const finish = async () => {
    setBusy(true);
    setError(null);
    try {
      const r = await backend.attempt({ answers }, hintsUsed, Math.round((Date.now() - started.current) / 1000));
      setFinal({ result: r.result, solution: r.solution, revealed: false });
      onOutcome?.(r.result.correct, r.events);
    } catch (e) {
      setError(inputErrorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  const reveal = async () => {
    if (!backend.reveal) return;
    if (!window.confirm('Show the full solution? It counts as an unsuccessful attempt for this exercise.')) return;
    setBusy(true);
    try {
      const r = await backend.reveal(hintsUsed);
      setFinal({ result: null, solution: r.solution, revealed: true });
      onOutcome?.(false, r.events);
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  const restart = () => {
    setAnswers(steps.map((s) => emptySubmission(s)));
    setState(steps.map(() => ({ result: null, explanation: '', hints: [] })));
    setCurrent(0);
    setFinal(null);
    started.current = Date.now();
  };

  return (
    <section className="question guided" aria-label={label ?? 'Guided exercise'}>
      <div className="question-meta">
        {label && <span className="question-label">{label}</span>}
        <Badge tone="accent">Guided</Badge>
        {solved && !final && <Badge tone="good">solved earlier</Badge>}
      </div>
      <RichText text={q.prompt} className="question-prompt" />

      <ol className="stepper" aria-label="Stages">
        {steps.map((s, i) => (
          <li key={i} className={i === current && !final ? 'active' : state[i].result?.correct ? 'done' : ''}>
            <span className="stepper-dot">{state[i].result?.correct ? '✓' : i + 1}</span>
            <span className="stepper-label">{s.stage ?? STAGES[i] ?? `Step ${i + 1}`}</span>
          </li>
        ))}
      </ol>

      {!final && step && (
        <div className="guided-step">
          <h4 ref={heading} tabIndex={-1} className="guided-title">
            Step {current + 1} of {steps.length}: {step.stage ?? STAGES[current] ?? ''}
          </h4>
          <RichText text={step.prompt} className="question-prompt" />
          <QuestionInput q={step} value={answers[current]} onChange={(s) => setAnswers((a) => a.map((x, j) => (j === current ? s : x)))} disabled={busy || stepDone} idPrefix={`g${q.id}-${current}`} onEnter={() => void check()} />
          {st.hints.length > 0 && (
            <ol className="hints" aria-label="Hints">
              {st.hints.map((h, i) => (
                <li key={i}>
                  <span className="eyebrow">Hint {i + 1}</span> <RichText text={h} inline />
                </li>
              ))}
            </ol>
          )}
          {st.result && (
            <div className={`feedback ${st.result.correct ? 'feedback-good' : 'feedback-bad'}`} aria-live="polite">
              <strong>{st.result.correct ? 'Correct' : 'Not quite'}</strong>
              {st.result.feedback && <RichText text={st.result.feedback} inline />}
              {st.result.correct && st.explanation && <RichText text={st.explanation} />}
            </div>
          )}
          {error && (
            <p className="form-error" role="alert">
              {error}
            </p>
          )}
          <div className="question-actions">
            {!stepDone && (
              <button className="btn btn-primary" onClick={() => void check()} disabled={busy || !isFilled(step, answers[current])}>
                {busy ? 'Checking…' : 'Check this step'}
              </button>
            )}
            {stepDone && current < steps.length - 1 && (
              <button className="btn btn-primary" onClick={() => setCurrent(current + 1)}>
                Next step
              </button>
            )}
            {stepDone && current === steps.length - 1 && allDone && (
              <button className="btn btn-primary" onClick={() => void finish()} disabled={busy}>
                {busy ? 'Saving…' : 'Finish problem'}
              </button>
            )}
            {!stepDone && step.hint_count > 0 && st.hints.length < step.hint_count && (
              <button className="btn btn-ghost" onClick={() => void hint()}>
                {st.hints.length === 0 ? 'Show a hint' : 'Next hint'}
              </button>
            )}
            {current > 0 && (
              <button className="btn btn-ghost" onClick={() => setCurrent(current - 1)}>
                Previous step
              </button>
            )}
            {backend.reveal && (
              <button className="btn btn-ghost" onClick={() => void reveal()} disabled={busy}>
                Show full solution
              </button>
            )}
          </div>
        </div>
      )}

      {final && (
        <>
          <Feedback result={final.result} solution={final.solution} revealed={final.revealed} />
          {!final.result?.correct && !final.revealed && (
            <div className="question-actions">
              <button className="btn btn-secondary" onClick={restart}>
                Start over
              </button>
            </div>
          )}
        </>
      )}
    </section>
  );
}
