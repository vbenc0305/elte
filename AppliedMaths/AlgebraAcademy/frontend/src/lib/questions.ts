import type { QuestionView, Submission } from '../types';

/** Initial (empty) submission for a question. */
export function emptySubmission(q: QuestionView): Submission {
  switch (q.type) {
    case 'multiple_choice':
      return { index: null };
    case 'true_false':
      return { value: null, justification: '' };
    case 'matrix':
    case 'vector': {
      const [r, c] = q.shape ?? [1, 1];
      return { matrix: Array.from({ length: r }, () => Array.from({ length: c }, () => '')) };
    }
    case 'fill_blank':
      return { blanks: Array.from({ length: q.blank_count ?? 1 }, () => '') };
    case 'proof':
      return { text: '', checked: (q.criteria ?? []).map(() => false) };
    case 'multi_step':
      return { answers: (q.steps ?? []).map((s) => emptySubmission(s)) };
    default:
      return { text: '' };
  }
}

/** Whether the student has entered anything that can be submitted. */
export function isFilled(q: QuestionView, s: Submission): boolean {
  switch (q.type) {
    case 'multiple_choice':
      return typeof s.index === 'number';
    case 'true_false':
      return typeof s.value === 'boolean' && (!q.justify || String(s.justification ?? '').trim().length >= 8);
    case 'matrix':
    case 'vector':
      return ((s.matrix as string[][] | undefined) ?? []).every((row) => row.every((v) => v.trim() !== '')) && ((s.matrix as string[][] | undefined) ?? []).length > 0;
    case 'fill_blank':
      return ((s.blanks as string[] | undefined) ?? []).some((b) => b.trim() !== '');
    case 'proof':
      return String(s.text ?? '').trim().length >= 20;
    case 'multi_step':
      return ((s.answers as Submission[] | undefined) ?? []).every((a, i) => (q.steps?.[i] ? isFilled(q.steps[i], a) : true));
    default:
      return String(s.text ?? '').trim() !== '';
  }
}

export const TYPE_LABELS: Record<QuestionView['type'], string> = {
  multiple_choice: 'Multiple choice',
  true_false: 'True / false',
  numeric: 'Numerical',
  expression: 'Symbolic expression',
  matrix: 'Matrix',
  vector: 'Vector',
  number_list: 'List of values',
  fill_blank: 'Fill in the blank',
  proof: 'Proof / argument',
  multi_step: 'Step-by-step problem',
};

export const STAGES = ['Understand the problem', 'Identify the concept', 'Choose the method', 'Perform the calculation', 'Interpret the result'];

/** True when the student has typed or selected anything at all (used to send untouched questions as 'unanswered'). */
export function hasContent(v: unknown, inArray = false): boolean {
  if (v === null || v === undefined) return false;
  if (typeof v === 'string') return v.trim() !== '';
  if (typeof v === 'number') return true;
  if (typeof v === 'boolean') return !inArray;
  if (Array.isArray(v)) return v.some((x) => hasContent(x, true));
  if (typeof v === 'object') return Object.values(v as Record<string, unknown>).some((x) => hasContent(x, false));
  return false;
}

export function compactAnswers(answers: Record<string, Submission>): Record<string, Submission> {
  return Object.fromEntries(Object.entries(answers).map(([k, s]) => [k, hasContent(s) ? s : {}]));
}
