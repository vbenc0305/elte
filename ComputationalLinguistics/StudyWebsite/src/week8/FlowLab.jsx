import React, { useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { mulberry32 } from '../lib/agree.js'

/* ------------------------------------------------------------------ workflow ordering game */
const STEPS = [
  ['Define task & risk', 'What can be achieved, what can go wrong? Is the cost-benefit still worth it?'],
  ['Sample data', 'Enough real-world data. If you must manually correct it, it does not count.'],
  ['Draft schema & guidelines', 'Start from an unsupervised classification, then write the first guide.'],
  ['Train annotators', 'Ask when concerns are raised instead of making private decisions.'],
  ['Pilot independently', 'Annotators must not influence each other — they follow the guide.'],
  ['Analyse disagreements', 'Only after a round, so the annotation can be revised iteratively.'],
  ['Revise schema', 'Inevitable — be prepared (cf. large projects).'],
  ['Production annotation', 'Scale only after several pilot rounds and a stabilised guide.'],
  ['Adjudicate & audit', 'Can discrepancies be corrected or wrapped? Else only a report.'],
  ['Freeze versioned dataset', 'Always version, because errors can happen anytime.'],
  ['Monitor drift & relabel', 'Test data drifts too: new models, new errors.'],
]
const SHUFFLED = [6, 2, 9, 0, 10, 4, 7, 1, 5, 3, 8]

export function WorkflowLab() {
  const mission = useMission()
  const [placed, setPlaced] = useState([])
  const [checked, setChecked] = useState(false)
  const pool = SHUFFLED.filter((i) => !placed.includes(i))
  const full = placed.length === STEPS.length
  const correct = placed.filter((s, pos) => s === pos).length

  const place = (i) => {
    setChecked(false)
    setPlaced([...placed, i])
  }
  const check = () => {
    setChecked(true)
    if (correct === STEPS.length) mission('w8-order')
  }

  return (
    <Section
      id="flow"
      num="03"
      emoji="🔁"
      title="The annotation lifecycle"
      tagline="Pilot → learn → revise → scale → monitor → “and go on till you come to the end: then stop.”"
    >
      <div className="card">
        <h3>Put the 11 steps in order</h3>
        <p className="muted">Click steps from the pool to append them to your plan; click a placed step to take it (and everything after it) back.</p>
        <div className="grid-2">
          <div>
            <h4>Pool</h4>
            <div className="rule-list">
              {pool.map((i) => (
                <button key={i} className="rule" onClick={() => place(i)} title={STEPS[i][1]}>
                  <b>{STEPS[i][0]}</b>
                </button>
              ))}
              {pool.length === 0 && <p className="muted">All steps placed 🎉</p>}
            </div>
          </div>
          <div>
            <h4>Your plan</h4>
            <ol className="plan-list">
              {placed.map((s, pos) => (
                <li key={s}>
                  <button
                    className={`rule on ${checked ? (s === pos ? 'ok' : 'no') : ''}`}
                    onClick={() => { setPlaced(placed.slice(0, pos)); setChecked(false) }}
                  >
                    <b>{pos + 1}. {STEPS[s][0]}</b>
                    {checked && <span>{s === pos ? '✓ correct slot' : `✗ belongs at ${s + 1}`} — {STEPS[s][1]}</span>}
                  </button>
                </li>
              ))}
              {placed.length === 0 && <li className="muted">Nothing yet…</li>}
            </ol>
            <div className="btn-row">
              <button className="btn primary small" disabled={!full} onClick={check}>✅ Check my plan</button>
              <button className="btn small" onClick={() => { setPlaced([]); setChecked(false) }}>↺ Reset</button>
              {checked && <span className={`pill ${correct === STEPS.length ? 'good' : 'bad'}`}>{correct}/{STEPS.length} in the right slot</span>}
            </div>
          </div>
        </div>
        <p className="mission-hint">🎯 Mission: order all 11 steps correctly (+20 XP).</p>
      </div>
      <Callout kind="warn" title="Do not scale before the pilot">
        If the pilot shows the task isn’t understandable and measurable, more annotators only produce more noise faster. If a policy changes later,
        assess whether earlier data must be relabelled — automatically or manually.
      </Callout>
    </Section>
  )
}

/* ------------------------------------------------------------------ sampling & leakage */
const CONVS = ['Order issue', 'Refund', 'Login', 'Shipping', 'Billing', 'Praise', 'Spam', 'Account']
const CONV_COLORS = ['#36e2ff', '#ff6bd6', '#5cff9d', '#ffd23f', '#7c5cff', '#ff9f5c', '#ff6b7a', '#a4f0ff']
const PER_CONV = 3
const ALL = CONVS.flatMap((_, c) => Array.from({ length: PER_CONV }, (__, m) => ({ conv: c, msg: m + 1 })))

function shuffled(n, seed) {
  const rnd = mulberry32(seed)
  const a = Array.from({ length: n }, (_, i) => i)
  for (let i = n - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1))
    ;[a[i], a[j]] = [a[j], a[i]]
  }
  return a
}

function LeakDemo() {
  const mission = useMission()
  const [mode, setMode] = useState(null)
  const [seed, setSeed] = useState(7)
  const [used, setUsed] = useState(() => new Set())

  let test = new Set()
  if (mode === 'random') test = new Set(shuffled(ALL.length, seed).slice(0, 6))
  if (mode === 'group') {
    const tc = new Set(shuffled(CONVS.length, seed).slice(0, 2))
    ALL.forEach((it, i) => tc.has(it.conv) && test.add(i))
  }
  const trainConvs = new Set(ALL.filter((_, i) => mode && !test.has(i)).map((it) => it.conv))
  const leaked = [...test].filter((i) => trainConvs.has(ALL[i].conv)).length
  const reported = test.size ? ((leaked * 0.97 + (test.size - leaked) * 0.68) / test.size) * 100 : 0

  const run = (m, s = seed) => {
    setMode(m)
    setSeed(s)
    const next = new Set(used).add(m)
    setUsed(next)
    if (next.has('random') && next.has('group')) mission('w8-leak')
  }

  return (
    <div className="card">
      <h3>🚰 Leakage lab — 8 conversations × 3 messages</h3>
      <p className="muted">Near-duplicates and same-conversation messages must never straddle train and test. Split the 24 messages and watch what leaks.</p>
      <div className="btn-row">
        <button className={`btn small toggle ${mode === 'random' ? 'on' : ''}`} onClick={() => run('random')}>🎲 Random message split</button>
        <button className={`btn small toggle ${mode === 'group' ? 'on' : ''}`} onClick={() => run('group')}>🗂️ Group split by conversation</button>
        {mode && <button className="btn small" onClick={() => run(mode, seed + 1)}>🔀 Another seed</button>}
      </div>
      <div className="leak-grid">
        {ALL.map((it, i) => (
          <span
            key={i}
            className={`leak-chip ${mode ? (test.has(i) ? 'test' : 'train') : ''}`}
            style={{ '--c': CONV_COLORS[it.conv] }}
            title={`${CONVS[it.conv]} #${it.msg}`}
          >
            {CONVS[it.conv].slice(0, 3)}{it.msg}
          </span>
        ))}
      </div>
      {mode ? (
        <div className="morph-meta">
          <span>Test messages: <b>{test.size}</b></span>
          <span>Leaked (same conversation in train): <b className={leaked ? 'yellow' : 'green'}>{leaked}</b></span>
          <span>Reported accuracy (illustrative model): <b className={leaked ? 'yellow' : 'green'}>{reported.toFixed(0)}%</b></span>
        </div>
      ) : (
        <p className="muted">Solid chips = train, dashed = test. Pick a split strategy.</p>
      )}
      {mode === 'random' && leaked > 0 && (
        <p className="muted small-note">The model has seen siblings of {leaked} test messages, so it looks great — until it meets a brand-new conversation (≈ 68% in this toy model).</p>
      )}
      <p className="mission-hint">🎯 Mission: try both the random and the group split (+15 XP).</p>
    </div>
  )
}

function PrecisionDemo() {
  const mission = useMission()
  const [pct, setPct] = useState(2)
  const [range, setRange] = useState([2, 2])
  const p = pct / 100
  const recall = 0.9
  const fpr = 0.05
  const tp = p * recall
  const fp = (1 - p) * fpr
  const precision = tp / (tp + fp)

  const move = (v) => {
    setPct(v)
    const r = [Math.min(range[0], v), Math.max(range[1], v)]
    setRange(r)
    if (r[0] <= 2 && r[1] >= 40) mission('w8-oversample')
  }

  return (
    <div className="card">
      <h3>⚖️ Deployment distribution vs. oversampling</h3>
      <p className="muted">
        A toxicity classifier with fixed 90% recall and 5% false-positive rate. Oversample rare classes to <i>find errors and train</i> — but report production
        numbers on the <i>real</i> deployment mix.
      </p>
      <span className="field-label">Share of TOXIC messages in the evaluation set: {pct}%</span>
      <input type="range" min="1" max="50" value={pct} onChange={(e) => move(+e.target.value)} />
      <div className="btn-row">
        <button className="btn small" onClick={() => move(2)}>🌍 Real deployment (≈ 2%)</button>
        <button className="btn small" onClick={() => move(50)}>🎯 Oversampled (50%)</button>
      </div>
      <div className="lang-row" style={{ gridTemplateColumns: '110px 1fr 56px' }}>
        <span>Precision</span>
        <div className="bar"><div style={{ width: `${precision * 100}%`, background: precision > 0.7 ? 'var(--green)' : 'var(--pink)' }} /></div>
        <span className="mono">{(precision * 100).toFixed(0)}%</span>
      </div>
      <p className="muted">
        Per 1,000 messages: <b>{Math.round(p * 1000 * recall)}</b> true hits vs. <b>{Math.round((1 - p) * 1000 * fpr)}</b> false alarms.
        {precision < 0.5 ? ' On the real mix most alerts are false — the oversampled test looked far rosier.' : ' With this mix the classifier looks excellent — is that your real mix?'}
      </p>
      <p className="mission-hint">🎯 Mission: visit both ≈ 2% and ≥ 40% toxic share (+10 XP).</p>
    </div>
  )
}

export function SamplingLab() {
  return (
    <Section
      id="sample"
      num="04"
      emoji="🧪"
      title="Sampling, leakage & the people involved"
      tagline="Evaluation is only as honest as the split — and annotators are a limited resource."
    >
      <LeakDemo />
      <PrecisionDemo />
      <div className="grid-3">
        <div className="mini"><b>🔋 Fatigue</b><span>Monitor throughput, exposure limits and changing interpretation; offer escalation routes.</span></div>
        <div className="mini"><b>🎓 Expertise</b><span>Match language skill, domain knowledge and cultural context to the risk of the task.</span></div>
        <div className="mini"><b>🧩 Redundancy</b><span>Distribute redundant slices between annotators — first randomly, then as a complementary strategy.</span></div>
      </div>
    </Section>
  )
}
