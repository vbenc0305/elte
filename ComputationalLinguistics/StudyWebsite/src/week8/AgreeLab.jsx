import React, { useEffect, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { cohen, cohenFromMatrix, kappaVerdict, specificAgreement, wilson } from '../lib/agree.js'

const POL = ['POS', 'NEG', 'NEU']
const POL_COLOR = { POS: '#5cff9d', NEG: '#ff6b7a', NEU: '#ffd23f' }

// a = Annotator A (hidden until you finish), gold = adjudicated decision
const REVIEWS = [
  { text: 'The battery lasts forever, I’m impressed.', a: 'POS', gold: 'POS' },
  { text: 'It arrived on Tuesday.', a: 'NEU', gold: 'NEU' },
  { text: 'Oh great, it broke after two days.', a: 'NEG', gold: 'NEG', why: 'Sarcasm: label the intended meaning.' },
  { text: 'Not bad at all!', a: 'POS', gold: 'POS', why: 'Negation + litotes still means “good”.' },
  { text: 'The screen is bright, but the sound is awful.', a: 'NEG', gold: 'NEU', why: 'Guide v2: balanced mixed opinions are NEU.' },
  { text: 'I guess it works.', a: 'NEU', gold: 'NEU' },
  { text: 'I’d buy it again… if I were a masochist.', a: 'POS', gold: 'NEG', why: 'Keyword reading (“buy it again”) misses the irony.' },
  { text: 'Delivered in a box.', a: 'NEU', gold: 'NEU' },
  { text: 'Five stars!', a: 'POS', gold: 'POS' },
  { text: 'The staff were not unhelpful.', a: 'NEU', gold: 'POS', why: 'Double negation: implicit praise.' },
]

function AnnotatorB() {
  const mission = useMission()
  const [choice, setChoice] = useState(() => REVIEWS.map(() => null))
  const done = choice.every((c) => c)
  useEffect(() => {
    if (done) mission('w8-annotate')
  }, [done, mission])

  let body = null
  if (done) {
    const A = REVIEWS.map((r) => r.a)
    const gold = REVIEWS.map((r) => r.gold)
    const st = cohen(A, choice, POL)
    const m = POL.map((x) => POL.map((y) => A.filter((a, i) => a === x && choice[i] === y).length))
    const accA = A.filter((a, i) => a === gold[i]).length
    const accB = choice.filter((b, i) => b === gold[i]).length
    const bothWrong = REVIEWS.filter((r, i) => r.a === choice[i] && r.a !== r.gold)
    const [verdict, tone] = kappaVerdict(st.kappa)
    body = (
      <div className="mystery">
        <div className="morph-meta">
          <span>Raw agreement: <b>{(st.po * 100).toFixed(0)}%</b></span>
          <span>Cohen’s κ: <b className={tone === 'good' ? 'green' : 'yellow'}>{st.kappa.toFixed(2)}</b></span>
          <span>A vs. gold: <b>{accA}/10</b></span>
          <span>You vs. gold: <b>{accB}/10</b></span>
        </div>
        <p className="muted small-note">{verdict}</p>
        <div className="dp-wrap">
          <table className="dp-table">
            <thead>
              <tr><th>A \ You</th>{POL.map((p) => <th key={p}>{p}</th>)}<th>per-class agreement</th></tr>
            </thead>
            <tbody>
              {POL.map((p, i) => (
                <tr key={p}>
                  <th>{p}</th>
                  {m[i].map((c, j) => <td key={j} className={i === j && c ? 'on-path' : ''}>{c}</td>)}
                  <td>{(specificAgreement(m, i) * 100).toFixed(0)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {REVIEWS.map((r, i) => (
          r.why ? (
            <div key={i} className="review-line">
              <q>{r.text}</q> — A: <b>{r.a}</b>, you: <b>{choice[i]}</b>, gold: <b className="green">{r.gold}</b> <small className="muted">{r.why}</small>
            </div>
          ) : null
        ))}
        {bothWrong.length > 0 && (
          <Callout kind="warn" title="High agreement can still be consistently wrong">
            You and Annotator A agreed on {bothWrong.length} item{bothWrong.length > 1 ? 's' : ''} that the adjudicated gold labels differently
            (“{bothWrong[0].text}”). Agreement measures consistency, not validity — keep pairwise agreement <i>and</i> adjudicated accuracy.
          </Callout>
        )}
        <button className="btn small" onClick={() => setChoice(REVIEWS.map(() => null))}>↺ Annotate again</button>
      </div>
    )
  }

  return (
    <div className="card">
      <h3>🧑‍💻 Be Annotator B — label 10 reviews independently</h3>
      <p className="muted">
        Guide v1: <b>POS / NEG / NEU</b>, judge the author’s overall opinion. Annotator A’s labels stay hidden until you finish — no peeking, no influence.
      </p>
      <div className="progress-line"><div style={{ width: `${(choice.filter(Boolean).length / REVIEWS.length) * 100}%` }} /></div>
      <div className="guide-items">
        {REVIEWS.map((r, i) => (
          <div key={i} className="guide-item">
            <span className="g-text">{i + 1}. {r.text}</span>
            <span className="g-chips">
              {POL.map((p) => (
                <button
                  key={p}
                  className={`btn small toggle ${choice[i] === p ? 'on' : ''}`}
                  disabled={done}
                  onClick={() => setChoice(choice.map((c, k) => (k === i ? p : c)))}
                >
                  {p}
                </button>
              ))}
            </span>
          </div>
        ))}
      </div>
      {body}
      <p className="mission-hint">🎯 Mission: label all 10 reviews and compare with Annotator A and the adjudicated gold (+15 XP).</p>
    </div>
  )
}

const PRESETS = [
  { name: 'Balanced & good', cells: [45, 5, 5, 45] },
  { name: 'Random guessing', cells: [25, 25, 25, 25] },
  { name: 'Perfect', cells: [50, 0, 0, 50] },
  { name: '🎭 The imbalance paradox', cells: [1, 3, 2, 94] },
]

function KappaSandbox() {
  const mission = useMission()
  const [cells, setCells] = useState(PRESETS[0].cells)
  const m = [[cells[0], cells[1]], [cells[2], cells[3]]]
  const st = cohenFromMatrix(m)
  const [verdict, tone] = kappaVerdict(st.kappa)
  const pos = specificAgreement(m, 0)
  const set = (i, v) => {
    const n = Math.max(0, Math.min(999, Number.isFinite(v) ? Math.round(v) : 0))
    setCells(cells.map((c, k) => (k === i ? n : c)))
  }

  useEffect(() => {
    if (st.n >= 50 && st.po >= 0.9 && st.kappa < 0.4) mission('w8-paradox')
  }, [st.n, st.po, st.kappa, mission])

  return (
    <div className="card">
      <h3>🧮 Kappa sandbox — why raw agreement lies</h3>
      <p className="muted">
        Two annotators flag messages as <code>TOXIC</code> or <code>OK</code>. Edit the table.
        <code> κ = (p<sub>o</sub> − p<sub>e</sub>) / (1 − p<sub>e</sub>)</code> subtracts the agreement you’d get by chance, given each annotator’s label habits.
      </p>
      <div className="btn-row">
        {PRESETS.map((p) => (
          <button key={p.name} className={`btn small toggle ${cells.join() === p.cells.join() ? 'on' : ''}`} onClick={() => setCells(p.cells)}>{p.name}</button>
        ))}
      </div>
      <div className="dp-wrap">
        <table className="dp-table">
          <thead><tr><th>A \ B</th><th>TOXIC</th><th>OK</th><th>A total</th></tr></thead>
          <tbody>
            {['TOXIC', 'OK'].map((lab, i) => (
              <tr key={lab}>
                <th>{lab}</th>
                {[0, 1].map((j) => (
                  <td key={j} className={i === j ? 'on-path' : ''}>
                    <input
                      className="cell-in"
                      type="number"
                      min="0"
                      max="999"
                      value={cells[i * 2 + j]}
                      onChange={(e) => set(i * 2 + j, parseInt(e.target.value, 10))}
                      aria-label={`A ${lab}, B ${j === 0 ? 'TOXIC' : 'OK'}`}
                    />
                  </td>
                ))}
                <td>{st.rows[i]}</td>
              </tr>
            ))}
            <tr><th>B total</th><td>{st.cols[0]}</td><td>{st.cols[1]}</td><td>{st.n}</td></tr>
          </tbody>
        </table>
      </div>
      <div className="grid-3">
        <div className="mini"><b>Observed p<sub>o</sub></b><span className="big-stat">{(st.po * 100).toFixed(1)}%</span></div>
        <div className="mini"><b>Chance p<sub>e</sub></b><span className="big-stat">{(st.pe * 100).toFixed(1)}%</span></div>
        <div className="mini"><b>Cohen’s κ</b><span className={`big-stat ${tone === 'good' ? 'green' : 'yellow'}`}>{st.kappa.toFixed(2)}</span></div>
      </div>
      <p className="muted">
        {verdict}. Agreement on the <b>TOXIC</b> label alone: <b>{(pos * 100).toFixed(0)}%</b>.
        {st.po >= 0.9 && st.kappa < 0.4 && ' 🎭 Paradox found: the raw score is stellar, but the minority label is poorly handled — per-class numbers expose it.'}
      </p>
      <p className="mission-hint">🎯 Mission: build (or load) a table with ≥ 90% raw agreement but κ &lt; 0.4 (+15 XP).</p>
    </div>
  )
}

const SIZES = [5, 10, 20, 50, 100, 200, 500, 1000, 2000]

function SmallSamples() {
  const mission = useMission()
  const [si, setSi] = useState(2)
  const [acc, setAcc] = useState(85)
  const [seen, setSeen] = useState(() => new Set([2]))
  const n = SIZES[si]
  const k = Math.round((acc / 100) * n)
  const [lo, hi] = wilson(k, n)

  const onSize = (v) => {
    setSi(v)
    const next = new Set(seen).add(v)
    setSeen(next)
    if ([...next].some((x) => SIZES[x] <= 20) && [...next].some((x) => SIZES[x] >= 500)) mission('w8-ci')
  }

  return (
    <div className="card">
      <h3>🔬 Small samples, big uncertainty</h3>
      <p className="muted">Decisions on small samples need confidence intervals (here: Wilson 95%). Slide the test-set size.</p>
      <div className="duo">
        <div>
          <span className="field-label">Test items: {n}</span>
          <input type="range" min="0" max={SIZES.length - 1} value={si} onChange={(e) => onSize(+e.target.value)} />
        </div>
        <div>
          <span className="field-label">Observed accuracy: {acc}%</span>
          <input type="range" min="50" max="99" value={acc} onChange={(e) => setAcc(+e.target.value)} />
        </div>
      </div>
      <div className="ci-track">
        <div className="ci-range" style={{ left: `${lo * 100}%`, width: `${(hi - lo) * 100}%` }} />
        <i className="ci-dot" style={{ left: `${(k / n) * 100}%` }} />
      </div>
      <div className="ci-axis"><span>0%</span><span>50%</span><span>100%</span></div>
      <p>
        {k}/{n} correct → <b>{(100 * k / n).toFixed(0)}%</b>, 95% interval <b className={hi - lo > 0.2 ? 'yellow' : 'green'}>[{(lo * 100).toFixed(0)}%, {(hi * 100).toFixed(0)}%]</b>
        {hi - lo > 0.2 && ' — too wide to claim this beats a baseline.'}
      </p>
      <p className="mission-hint">🎯 Mission: look at a tiny test set (≤ 20 items) and a big one (≥ 500) (+10 XP).</p>
    </div>
  )
}

export function AgreeLab() {
  return (
    <Section
      id="agree"
      num="02"
      emoji="🤝"
      title="Measuring agreement"
      tagline="Cohen’s κ for two, Fleiss’ κ for many, Krippendorff’s α for flexible designs — and why none of them is the whole story."
    >
      <div className="grid-3">
        <div className="mini"><b>Cohen’s κ</b><span>Two annotators, nominal labels. Corrects raw agreement for chance.</span></div>
        <div className="mini"><b>Fleiss’ κ</b><span>A fixed number of annotators per item, any number of items.</span></div>
        <div className="mini"><b>Krippendorff’s α</b><span>Flexible designs: missing ratings, different annotators per item, ordinal / interval scales.</span></div>
      </div>
      <AnnotatorB />
      <KappaSandbox />
      <SmallSamples />
      <Callout kind="tip" title="Topline & baseline">
        Model accuracy lies between a <b>basic method’s accuracy (baseline)</b> and the <b>annotators’ accuracy (topline)</b>. If humans only agree at κ = 0.4,
        no model can be trusted to “beat” them — fix the task first.
      </Callout>
    </Section>
  )
}
