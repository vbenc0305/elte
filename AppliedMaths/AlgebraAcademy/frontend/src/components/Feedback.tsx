import { ApiError, errorMessage } from '../api';
import type { GameEvents, GradeResult, Solution, Submission } from '../types';
import { RichText } from './RichText';
import { SourceChip } from './SourceDrawer';

export interface QuestionBackend {
  attempt(sub: Submission, hintsUsed: number, seconds: number): Promise<{ result: GradeResult; solution: Solution; events?: GameEvents }>;
  hint(n: number, step?: number): Promise<{ hint: string; index: number; total: number }>;
  reveal?(hintsUsed: number): Promise<{ solution: Solution; events?: GameEvents }>;
  stepCheck?(index: number, sub: Submission): Promise<{ result: GradeResult; explanation: string }>;
}

export interface Outcome {
  result: GradeResult | null;
  solution: Solution | null;
  revealed: boolean;
}

/** Unreadable input is never recorded as an attempt; say so. */
export function inputErrorMessage(e: unknown): string {
  if (e instanceof ApiError && (e.code === 'needs_clarification' || e.code === 'unreadable_math')) {
    return `${e.message} This was not counted as an attempt.`;
  }
  return errorMessage(e);
}

export function Feedback({ result, solution, revealed }: Outcome) {
  return (
    <div className="feedback-area" aria-live="polite">
      {result && (
        <div className={`feedback ${result.needs_review ? 'feedback-review' : result.correct ? 'feedback-good' : 'feedback-bad'}`}>
          <strong>
            {result.needs_review
              ? `Self-assessed: ${Math.round(result.score * 100)}% of the rubric`
              : result.correct
                ? 'Correct'
                : result.score > 0
                  ? `Partly correct (${Math.round(result.score * 100)}%)`
                  : 'Not quite'}
          </strong>
          {result.feedback && <RichText text={result.feedback} inline />}
          {result.needs_review && result.details.length > 0 && (
            <ul className="plain">
              {result.details.map((d, i) => (
                <li key={i}>
                  {d.met ? '✓' : '✗'} <RichText text={String(d.criterion ?? '')} inline />
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
      {revealed && !result && (
        <div className="feedback feedback-bad">
          <strong>Solution revealed.</strong> It counts as an unsuccessful attempt, so this concept returns for review.
        </div>
      )}
      {solution && (solution.answer || solution.explanation) && (
        <div className="solution">
          {solution.answer && (
            <div>
              <span className="eyebrow">Answer</span>
              <RichText text={solution.answer} inline={!solution.answer.includes('\n')} />
            </div>
          )}
          {solution.explanation && (
            <div>
              <span className="eyebrow">Why</span>
              <RichText text={solution.explanation} />
            </div>
          )}
          <SourceChip reference={solution.source_reference} />
        </div>
      )}
    </div>
  );
}
