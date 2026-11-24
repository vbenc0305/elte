import type { QuestionView, Submission } from '../types';
import { RichText } from './RichText';

interface Props {
  q: QuestionView;
  value: Submission;
  onChange: (s: Submission) => void;
  disabled?: boolean;
  idPrefix: string;
  onEnter?: () => void;
}

const PLACEHOLDER: Partial<Record<QuestionView['type'], string>> = {
  numeric: 'e.g. 3/2, -4 or 0.375',
  expression: 'e.g. (x+1)^2 or x^2 + 2x + 1',
  number_list: 'Separate values with commas, e.g. 2, 2, -1',
};

const HELP: Partial<Record<QuestionView['type'], string>> = {
  numeric: 'Fractions and decimals are both accepted. For decimals give at least three places.',
  expression: 'Use ^ for powers, * for products and sqrt(x) for roots. Equivalent forms are accepted.',
  number_list: 'List every value; repeated values count (e.g. 2, 2, -1).',
  matrix: 'Enter one number or fraction per cell.',
  vector: 'Enter one number or fraction per component.',
};

export function QuestionInput({ q, value, onChange, disabled, idPrefix, onEnter }: Props) {
  const set = (patch: Submission) => onChange({ ...value, ...patch });
  const keyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey && onEnter) {
      e.preventDefault();
      onEnter();
    }
  };

  switch (q.type) {
    case 'multiple_choice':
      return (
        <fieldset className="choices" disabled={disabled}>
          <legend className="sr-only">Choose one answer</legend>
          {q.choices.map((c, i) => (
            <label key={i} className={`choice ${value.index === i ? 'selected' : ''}`}>
              <input type="radio" name={`${idPrefix}-mc`} checked={value.index === i} onChange={() => set({ index: i })} />
              <span className="choice-key">{String.fromCharCode(65 + i)}</span>
              <RichText text={c} inline />
            </label>
          ))}
        </fieldset>
      );

    case 'true_false':
      return (
        <div className="tf">
          <fieldset className="choices choices-row" disabled={disabled}>
            <legend className="sr-only">True or false</legend>
            {[true, false].map((v) => (
              <label key={String(v)} className={`choice ${value.value === v ? 'selected' : ''}`}>
                <input type="radio" name={`${idPrefix}-tf`} checked={value.value === v} onChange={() => set({ value: v })} />
                <span>{v ? 'True' : 'False'}</span>
              </label>
            ))}
          </fieldset>
          {q.justify && (
            <div className="field">
              <label htmlFor={`${idPrefix}-just`}>Justify your answer (required)</label>
              <textarea
                id={`${idPrefix}-just`}
                rows={3}
                value={String(value.justification ?? '')}
                onChange={(e) => set({ justification: e.target.value })}
                disabled={disabled}
                placeholder="Give a short reason or a counterexample."
              />
            </div>
          )}
        </div>
      );

    case 'numeric':
    case 'expression':
    case 'number_list':
      return (
        <div className="field">
          <label htmlFor={`${idPrefix}-text`} className="sr-only">
            Your answer
          </label>
          <input
            id={`${idPrefix}-text`}
            className="math-input"
            type="text"
            autoComplete="off"
            autoCapitalize="off"
            spellCheck={false}
            value={String(value.text ?? '')}
            onChange={(e) => set({ text: e.target.value })}
            onKeyDown={keyDown}
            placeholder={PLACEHOLDER[q.type]}
            disabled={disabled}
          />
          <span className="help">{HELP[q.type]}</span>
        </div>
      );

    case 'matrix':
    case 'vector': {
      const grid = (value.matrix as string[][] | undefined) ?? [];
      const [rows, cols] = q.shape ?? [grid.length, grid[0]?.length ?? 1];
      return (
        <div className="field">
          <div className="matrix" role="group" aria-label={`${rows} by ${cols} ${q.type}`} style={{ gridTemplateColumns: `repeat(${cols}, minmax(3.2rem, 5.2rem))` }}>
            {Array.from({ length: rows }).flatMap((_, r) =>
              Array.from({ length: cols }).map((__, c) => (
                <input
                  key={`${r}-${c}`}
                  type="text"
                  autoComplete="off"
                  spellCheck={false}
                  aria-label={`Row ${r + 1}, column ${c + 1}`}
                  value={grid[r]?.[c] ?? ''}
                  disabled={disabled}
                  onKeyDown={keyDown}
                  onChange={(e) => {
                    const next = Array.from({ length: rows }, (_, rr) => Array.from({ length: cols }, (_, cc) => grid[rr]?.[cc] ?? ''));
                    next[r][c] = e.target.value;
                    set({ matrix: next });
                  }}
                />
              )),
            )}
          </div>
          <span className="help">{HELP[q.type]} {q.type === 'vector' ? '' : `Size: ${rows}×${cols}.`}</span>
        </div>
      );
    }

    case 'fill_blank': {
      const blanks = (value.blanks as string[] | undefined) ?? [];
      return (
        <div className="field">
          {blanks.map((b, i) => (
            <div key={i} className="blank-row">
              <label htmlFor={`${idPrefix}-b${i}`}>Blank {i + 1}</label>
              <input
                id={`${idPrefix}-b${i}`}
                type="text"
                autoComplete="off"
                spellCheck={false}
                value={b}
                disabled={disabled}
                onKeyDown={keyDown}
                onChange={(e) => set({ blanks: blanks.map((x, j) => (j === i ? e.target.value : x)) })}
              />
            </div>
          ))}
          <span className="help">Terms are matched ignoring capitalisation and articles; formulas are checked for mathematical equivalence.</span>
        </div>
      );
    }

    case 'proof': {
      const checked = (value.checked as boolean[] | undefined) ?? [];
      return (
        <div className="field">
          <label htmlFor={`${idPrefix}-proof`}>Write your argument</label>
          <textarea
            id={`${idPrefix}-proof`}
            rows={7}
            value={String(value.text ?? '')}
            onChange={(e) => set({ text: e.target.value })}
            disabled={disabled}
            placeholder="State what you assume, what you want to show, and each step with its reason."
          />
          <fieldset className="rubric" disabled={disabled}>
            <legend>Self-assessment rubric: tick what your argument contains</legend>
            {(q.criteria ?? []).map((c, i) => (
              <label key={i} className="check">
                <input type="checkbox" checked={Boolean(checked[i])} onChange={(e) => set({ checked: (q.criteria ?? []).map((_, j) => (j === i ? e.target.checked : Boolean(checked[j]))) })} />
                <RichText text={c} inline />
              </label>
            ))}
          </fieldset>
          <span className="help">Proofs cannot be verified automatically. You compare your argument with the model solution and rate it honestly.</span>
        </div>
      );
    }

    default:
      return <p className="muted">This question type is rendered step by step.</p>;
  }
}
