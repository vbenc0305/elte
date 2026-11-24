import { useId } from 'react';

interface BarDatum {
  label: string;
  value: number;
  title?: string;
}

/** Simple accessible SVG bar chart. */
export function BarChart({ data, height = 140, unit = '', ariaLabel }: { data: BarDatum[]; height?: number; unit?: string; ariaLabel: string }) {
  const max = Math.max(1, ...data.map((d) => d.value));
  const w = 100 / Math.max(1, data.length);
  return (
    <figure className="chart">
      <svg viewBox="0 0 100 40" preserveAspectRatio="none" role="img" aria-label={ariaLabel} className="chart-svg" style={{ height }}>
        {data.map((d, i) => {
          const h = (d.value / max) * 37;
          return (
            <g key={i}>
              <title>{d.title ?? `${d.label}: ${d.value}${unit}`}</title>
              <rect x={i * w + w * 0.15} y={39 - h} width={w * 0.7} height={Math.max(h, d.value > 0 ? 0.8 : 0)} rx={0.6} className="chart-bar" />
            </g>
          );
        })}
        <line x1="0" x2="100" y1="39.5" y2="39.5" className="chart-axis" />
      </svg>
      <div className="chart-labels" aria-hidden="true">
        {data.map((d, i) => (
          <span key={i}>{i % Math.ceil(data.length / 7) === 0 ? d.label : ''}</span>
        ))}
      </div>
    </figure>
  );
}

interface Point {
  label: string;
  value: number;
}

/** Score trend with an optional threshold line (values in 0..1). */
export function ScoreChart({ points, threshold, ariaLabel }: { points: Point[]; threshold?: number; ariaLabel: string }) {
  const id = useId();
  const W = 300;
  const H = 120;
  const px = 24;
  const x = (i: number) => (points.length === 1 ? W / 2 : px + (i * (W - 2 * px)) / (points.length - 1));
  const y = (v: number) => H - 16 - v * (H - 32);
  const path = points.map((p, i) => `${i === 0 ? 'M' : 'L'}${x(i).toFixed(1)},${y(p.value).toFixed(1)}`).join(' ');
  return (
    <figure className="chart">
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={ariaLabel} className="chart-svg score-chart" aria-describedby={id}>
        {[0, 0.5, 1].map((g) => (
          <g key={g}>
            <line x1={px - 6} x2={W - px + 6} y1={y(g)} y2={y(g)} className="chart-grid" />
            <text x={2} y={y(g) + 3} className="chart-text">
              {Math.round(g * 100)}
            </text>
          </g>
        ))}
        {threshold !== undefined && <line x1={px - 6} x2={W - px + 6} y1={y(threshold)} y2={y(threshold)} className="chart-threshold" />}
        {points.length > 1 && <path d={path} className="chart-line" fill="none" />}
        {points.map((p, i) => (
          <g key={i}>
            <title>{`${p.label}: ${Math.round(p.value * 100)}%`}</title>
            <circle cx={x(i)} cy={y(p.value)} r={4} className={`chart-dot ${threshold !== undefined && p.value >= threshold ? 'pass' : 'fail'}`} />
          </g>
        ))}
      </svg>
      <figcaption id={id} className="sr-only">
        {points.map((p) => `${p.label}: ${Math.round(p.value * 100)}%`).join('; ')}
      </figcaption>
    </figure>
  );
}

/** Activity calendar (GitHub-style): one cell per day, newest week on the right. */
export function ActivityCalendar({ active, weeks = 15 }: { active: Set<string>; weeks?: number }) {
  const today = new Date();
  today.setHours(12, 0, 0, 0);
  const dow = (today.getDay() + 6) % 7; // Monday = 0
  const start = new Date(today);
  start.setDate(today.getDate() - dow - (weeks - 1) * 7);
  const cells: Array<{ date: string; on: boolean; future: boolean }> = [];
  for (let i = 0; i < weeks * 7; i++) {
    const d = new Date(start);
    d.setDate(start.getDate() + i);
    const iso = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    cells.push({ date: iso, on: active.has(iso), future: d > today });
  }
  return (
    <div className="calendar" role="img" aria-label={`Activity over the last ${weeks} weeks: ${active.size} active days`}>
      {cells.map((c) => (
        <span key={c.date} className={`cal-cell ${c.on ? 'on' : ''} ${c.future ? 'future' : ''}`} title={`${c.date}${c.on ? ': learned' : ''}`} />
      ))}
    </div>
  );
}

/** A horizontal mastery strip with the 5 weakness bands. */
export function MasteryBar({ value, label }: { value: number; label: string }) {
  const tone = value >= 0.9 ? 'good' : value >= 0.7 ? 'ok' : value >= 0.5 ? 'warn' : 'bad';
  return (
    <div className={`bar bar-${tone}`} role="img" aria-label={`${label}: mastery ${Math.round(value * 100)}%`}>
      <span style={{ width: `${Math.max(2, value * 100)}%` }} />
    </div>
  );
}

