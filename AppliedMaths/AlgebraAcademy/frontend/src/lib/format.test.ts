import { describe, expect, it } from 'vitest';
import type { QuestionView } from '../types';
import { duration, masteryTone, minutesLabel, pct, plural, TRACK_LABEL, weekLabel } from './format';
import { emptySubmission, isFilled } from './questions';

const base: QuestionView = {
  type: 'numeric', prompt: 'p', difficulty: 'beginner', category: 'computational', choices: [], hint_count: 0, origin: 'generated',
  source_reference: null, self_assessed: false, justify: false, stage: null,
};

describe('question helpers', () => {
  it('builds empty submissions with the right shape', () => {
    expect(emptySubmission({ ...base, type: 'matrix', shape: [2, 3] })).toEqual({ matrix: [['', '', ''], ['', '', '']] });
    expect(emptySubmission({ ...base, type: 'fill_blank', blank_count: 2 })).toEqual({ blanks: ['', ''] });
    expect(emptySubmission({ ...base, type: 'proof', criteria: ['a', 'b'] })).toEqual({ text: '', checked: [false, false] });
    expect(emptySubmission({ ...base, type: 'multi_step', steps: [{ ...base, type: 'multiple_choice' }, base] })).toEqual({
      answers: [{ index: null }, { text: '' }],
    });
  });

  it('knows when a submission is complete', () => {
    expect(isFilled(base, { text: '  ' })).toBe(false);
    expect(isFilled(base, { text: '3/2' })).toBe(true);
    const mc = { ...base, type: 'multiple_choice' as const };
    expect(isFilled(mc, { index: null })).toBe(false);
    expect(isFilled(mc, { index: 0 })).toBe(true);
    const tf = { ...base, type: 'true_false' as const, justify: true };
    expect(isFilled(tf, { value: true, justification: 'short' })).toBe(false);
    expect(isFilled(tf, { value: true, justification: 'because of the definition' })).toBe(true);
    const mat = { ...base, type: 'matrix' as const, shape: [1, 2] as [number, number] };
    expect(isFilled(mat, { matrix: [['1', '']] })).toBe(false);
    expect(isFilled(mat, { matrix: [['1', '2']] })).toBe(true);
  });
});

describe('format helpers', () => {
  it('formats percentages, durations and plurals', () => {
    expect(pct(0.8)).toBe('80%');
    expect(pct(null)).toBe('–');
    expect(duration(30)).toBe('30 s');
    expect(duration(150)).toBe('3 min');
    expect(duration(3900)).toBe('1 h 5 min');
    expect(plural(1, 'day')).toBe('1 day');
    expect(plural(3, 'day')).toBe('3 days');
  });

  it('maps mastery labels to tones', () => {
    expect(masteryTone('Critical')).toBe('bad');
    expect(masteryTone('Strong')).toBe('good');
    expect(masteryTone('New')).toBe('muted');
  });

  it('labels tracks, weeks and minutes', () => {
    expect(TRACK_LABEL.foundation).toBe('Foundation Track');
    expect(TRACK_LABEL.current).toBe('Current Semester Track');
    expect(weekLabel(7)).toBe('Week 7');
    expect(weekLabel(null)).toBe('Unassigned week');
    expect(minutesLabel(45)).toBe('45 min');
    expect(minutesLabel(60)).toBe('1 h');
    expect(minutesLabel(75)).toBe('1 h 15 min');
  });
});
