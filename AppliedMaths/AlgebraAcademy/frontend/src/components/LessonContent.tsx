import type { LessonContent, Section, SummaryItem } from '../types';
import { RichText } from './RichText';
import { SourceChip } from './SourceDrawer';
import { Badge } from './ui';

function SectionView({ s }: { s: Section }) {
  switch (s.kind) {
    case 'source':
      return (
        <section className={`block block-source ${s.flagged ? 'flagged' : ''}`}>
          <div className="block-tag">
            <Badge tone="accent">From your lecture</Badge>
            {s.block_type && <span className="muted small">{s.block_type}</span>}
            <SourceChip reference={s.source_reference} />
          </div>
          <h3>{s.heading}</h3>
          <RichText text={s.body ?? ''} />
          {s.flagged && <p className="notice notice-warn">Flagged as unclear or incomplete{s.flag_reason ? `: ${s.flag_reason}` : '.'} Check the original page.</p>}
        </section>
      );
    case 'supplement':
      return (
        <section className="block block-supplement">
          <div className="block-tag">
            <Badge tone="muted">Supplementary explanation</Badge>
            <span className="muted small">{s.note ?? 'Not taken from your lecture notes.'}</span>
          </div>
          <h3>{s.heading}</h3>
          <RichText text={s.body ?? ''} />
        </section>
      );
    case 'worked_example':
      return (
        <section className="block block-example">
          <div className="block-tag">
            <Badge tone="good">Worked example</Badge>
          </div>
          <h3>{s.heading}</h3>
          <RichText text={s.body ?? ''} />
        </section>
      );
    case 'mistakes':
      return (
        <section className="block block-mistakes">
          <div className="block-tag">
            <Badge tone="warn">Watch out</Badge>
          </div>
          <h3>{s.heading}</h3>
          <ul>
            {(s.items ?? []).map((m, i) => (
              <li key={i}>
                <RichText text={m} inline />
              </li>
            ))}
          </ul>
        </section>
      );
    case 'connections':
      return (
        <section className="block block-connections">
          <div className="block-tag">
            <Badge tone="muted">Connections</Badge>
          </div>
          <h3>{s.heading}</h3>
          <ul>
            {(s.items ?? []).map((m, i) => (
              <li key={i}>
                <RichText text={m} inline />
              </li>
            ))}
          </ul>
        </section>
      );
    default:
      return (
        <section className="block">
          <h3>{s.heading}</h3>
          <RichText text={s.body ?? ''} />
        </section>
      );
  }
}

export function TheoryView({ content }: { content: LessonContent }) {
  return (
    <div className="lesson-body">
      {content.objectives && content.objectives.length > 0 && (
        <section className="objectives" aria-labelledby="obj-h">
          <h2 id="obj-h">Learning objectives</h2>
          <ul>
            {content.objectives.map((o, i) => (
              <li key={i}>
                <RichText text={o} inline />
              </li>
            ))}
          </ul>
        </section>
      )}
      {(content.sections ?? []).map((s, i) => (
        <SectionView key={i} s={s} />
      ))}
    </div>
  );
}

function ItemList({ title, items }: { title: string; items: Array<SummaryItem | string> | undefined }) {
  if (!items || items.length === 0) return null;
  return (
    <section className="block">
      <h2>{title}</h2>
      <ul className="summary-list">
        {items.map((it, i) =>
          typeof it === 'string' ? (
            <li key={i}>
              <RichText text={it} />
            </li>
          ) : (
            <li key={i}>
              <strong>{it.title}</strong>
              {it.topic && <span className="muted small"> · {it.topic}</span>}
              <RichText text={it.body} />
              <SourceChip reference={it.source_reference} />
            </li>
          ),
        )}
      </ul>
    </section>
  );
}

export function SummaryView({ content }: { content: LessonContent }) {
  return (
    <div className="lesson-body">
      <ItemList title="Key definitions" items={content.definitions} />
      <ItemList title="Important theorems" items={content.theorems} />
      <ItemList title="Essential formulas" items={content.formulas} />
      <ItemList title="Important algorithms" items={content.algorithms} />
      <ItemList title="Common mistakes" items={content.mistakes} />
      {content.revision && content.revision.length > 0 && (
        <section className="block block-revision">
          <h2>Revision sheet</h2>
          <p className="muted small">Test yourself: can you do each of these without looking?</p>
          <ul className="checklist">
            {content.revision.map((r, i) => (
              <li key={i}>
                <RichText text={r} inline />
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}

export function WeaknessView({ content }: { content: LessonContent }) {
  const w = content.weakness;
  if (!w) return null;
  return (
    <section className="block block-weakness" aria-labelledby="weak-h">
      <div className="block-tag">
        <Badge tone="bad">Targeted weakness</Badge>
        <span className="muted small">{w.topic}</span>
      </div>
      <h2 id="weak-h">What went wrong</h2>
      <p>{w.summary}</p>
      {w.missed.length > 0 && (
        <details open>
          <summary>
            Questions you missed ({w.missed.length})
          </summary>
          {w.missed.map((m, i) => (
            <div key={i} className="missed">
              <RichText text={m.prompt} />
              <p className="small">
                <span className="eyebrow">Your answer</span> {m.your_answer}
              </p>
              <p className="small">
                <span className="eyebrow">Correct</span> <RichText text={m.correct_answer} inline />
              </p>
              {m.feedback && <p className="small muted">{m.feedback}</p>}
              {m.explanation && <RichText text={m.explanation} />}
            </div>
          ))}
        </details>
      )}
    </section>
  );
}
