import React, { useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'

const FLOATERS = [
  'κ', 'Cohen', 'Fleiss', 'Krippendorff α', 'B-PER', 'I-ORG', 'guide v3', 'pilot', 'adjudication',
  'GDPR', 'Label Studio', 'brat', 'INCEpTION', 'doccano', 'drift', 'Git', '0.80?', 'O', 'other',
  'topline', 'baseline', '✓', '✗', '🏷️', '📋',
]

const LABELS = ['O', 'PER', 'ORG', 'LOC', 'DATE']
const COLORS = { O: '#6b6f95', PER: '#36e2ff', ORG: '#ff6bd6', LOC: '#5cff9d', DATE: '#ffd23f' }

const SENTENCES = [
  {
    id: 'times',
    tokens: ['Dr.', 'Kovács', 'visited', 'the', 'New', 'York', 'Times', 'in', 'Budapest', 'on', 'Friday'],
    other: ['PER', 'PER', 'O', 'ORG', 'ORG', 'ORG', 'ORG', 'O', 'LOC', 'O', 'DATE'],
    note: 'Does the title “Dr.” belong to the person? Does “the” belong to the organisation? Only your guide can say.',
  },
  {
    id: 'apple',
    tokens: ['Apple', 'sued', 'Samsung', 'over', 'iPhone', 'patents', 'in', 'San', 'Jose', 'last', 'May'],
    other: ['ORG', 'O', 'ORG', 'O', 'O', 'O', 'O', 'LOC', 'LOC', 'DATE', 'DATE'],
    note: 'Is “iPhone” a product or an organisation? Is “last May” a date span? Annotator 2 has made some different calls.',
  },
  {
    id: 'hu',
    tokens: ['Szabó', 'Péter', 'a', 'Magyar', 'Nemzeti', 'Bankban', 'dolgozik', 'Budapesten'],
    other: ['PER', 'PER', 'O', 'ORG', 'ORG', 'ORG', 'O', 'LOC'],
    note: 'In agglutinative languages the case suffix (-ban, -en) is glued to the entity: is “Bankban” inside the span?',
  },
]

export const toSpans = (labels) => {
  const out = []
  let i = 0
  while (i < labels.length) {
    if (labels[i] === 'O') {
      i += 1
      continue
    }
    let j = i
    while (j + 1 < labels.length && labels[j + 1] === labels[i]) j += 1
    out.push({ s: i, e: j, label: labels[i] })
    i = j + 1
  }
  return out
}

const key = (sp) => `${sp.s}-${sp.e}-${sp.label}`

export function Hero8() {
  const mission = useMission()
  const [sid, setSid] = useState('times')
  const sent = SENTENCES.find((s) => s.id === sid)
  const [labels, setLabels] = useState(() => Object.fromEntries(SENTENCES.map((s) => [s.id, s.tokens.map(() => 'O')])))
  const [reveal, setReveal] = useState(false)
  const cur = labels[sid]
  const mine = toSpans(cur)
  const theirs = toSpans(sent.other)

  const floaters = useMemo(
    () =>
      FLOATERS.map((g, i) => ({
        g,
        left: (i * 37) % 100,
        top: (i * 53) % 100,
        size: 14 + ((i * 7) % 24),
        delay: -((i * 1.7) % 12),
        dur: 10 + ((i * 3) % 9),
      })),
    [],
  )

  const cycle = (i) => {
    const next = { ...labels, [sid]: cur.map((l, k) => (k === i ? LABELS[(LABELS.indexOf(l) + 1) % LABELS.length] : l)) }
    setLabels(next)
    const total = SENTENCES.reduce((a, s) => a + toSpans(next[s.id]).length, 0)
    if (total >= 3) mission('w8-spans')
  }

  const bio = cur.map((l, i) => (l === 'O' ? 'O' : cur[i - 1] === l ? `I-${l}` : `B-${l}`))
  const theirKeys = new Set(theirs.map(key))
  const exact = mine.filter((m) => theirKeys.has(key(m))).length
  const f1 = mine.length + theirs.length === 0 ? 0 : (2 * exact) / (mine.length + theirs.length)

  return (
    <header className="hero" id="top">
      <div className="floaters" aria-hidden="true">
        {floaters.map((f, i) => (
          <span key={i} style={{ left: `${f.left}%`, top: `${f.top}%`, fontSize: f.size, animationDelay: `${f.delay}s`, animationDuration: `${f.dur}s` }}>
            {f.g}
          </span>
        ))}
      </div>
      <div className="hero-inner">
        <p className="eyebrow">Computational Linguistics · Week 8</p>
        <h1>
          <span className="grad">Annotation</span> <span className="amp">&amp;</span> Evaluation Quest
        </h1>
        <p className="lead">
          A label is a <em>claim made under a policy</em>, not a fact. Learn to design schemas and guides, measure whether humans
          agree, dodge the statistics traps — and keep annotators (and GDPR) happy.
        </p>

        <div className="poke">
          <label>🏷️ Span Annotator — click a word to cycle its label (O → PER → ORG → LOC → DATE):</label>
          <div className="btn-row">
            {SENTENCES.map((s) => (
              <button key={s.id} className={`btn small toggle ${sid === s.id ? 'on' : ''}`} onClick={() => { setSid(s.id); setReveal(false) }}>
                {s.tokens.slice(0, 3).join(' ')}…
              </button>
            ))}
          </div>
          <div className="tk-row gram-row">
            {sent.tokens.map((t, i) => {
              const l = cur[i]
              const differs = reveal && l !== sent.other[i]
              return (
                <button
                  key={i}
                  className="tk"
                  style={{ '--c': COLORS[l], cursor: 'pointer', outline: differs ? '2px dashed var(--red)' : 'none', outlineOffset: 2 }}
                  onClick={() => cycle(i)}
                  title="Click to change the label"
                >
                  {t} <small>{bio[i]}</small>
                </button>
              )
            })}
          </div>
          <div className="btn-row">
            <button className="btn small primary" onClick={() => setReveal(!reveal)}>
              {reveal ? '🙈 Hide Annotator 2' : '🧑‍🤝‍🧑 Reveal Annotator 2'}
            </button>
            <button className="btn small" onClick={() => setLabels({ ...labels, [sid]: sent.tokens.map(() => 'O') })}>↺ Clear</button>
          </div>
          {reveal && (
            <>
              <div className="tk-row gram-row">
                {sent.tokens.map((t, i) => (
                  <span key={i} className="tk" style={{ '--c': COLORS[sent.other[i]] }}>
                    {t} <small>{sent.other[i]}</small>
                  </span>
                ))}
              </div>
              <div className="morph-meta">
                <span>Your spans: <b>{mine.length}</b></span>
                <span>Annotator 2 spans: <b>{theirs.length}</b></span>
                <span>Exact span matches: <b>{exact}</b></span>
                <span>Span F1: <b className={f1 >= 0.8 ? 'green' : 'yellow'}>{(f1 * 100).toFixed(0)}%</b></span>
              </div>
            </>
          )}
          <p className="muted small-note">{sent.note}</p>
        </div>

        <a className="cta" href="#briefing">
          Start annotating ↓
        </a>
      </div>
    </header>
  )
}

const RECAP = [
  ['🔤', 'Characters', 'Bytes → text. Clean input is the first annotation prerequisite.'],
  ['✂️', 'Tokens', 'Token boundaries define the units annotators label (and the noise to handle).'],
  ['📈', 'N-grams & LMs', 'Models need evaluation data — measured against baselines.'],
  ['🧬', 'Morphology & POS', 'POS tags are annotations too: PTB vs. UD is a schema decision!'],
]

const TOPICS = [
  'Characters & Encodings',
  'Tokenisation & regex',
  'N-grams & language models',
  'Morphology, Spell & POS',
  'Corpus querying, parsing & lexical resources (W5–7)',
  'Annotation & Evaluation',
]

export function Briefing8() {
  return (
    <Section id="briefing" num="00" emoji="🧭" title="Mission briefing" tagline="From building models to building the data they learn from.">
      <div className="grid-2">
        <div className="card">
          <h3>Previously on Morph Quest…</h3>
          <div className="recap">
            {RECAP.map(([e, t, d]) => (
              <div key={t} className="recap-item">
                <span>{e}</span>
                <div>
                  <b>{t}</b>
                  <p className="muted">{d}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
        <div className="card">
          <h3>The road ahead</h3>
          <ol className="roadmap">
            {TOPICS.map((t, i) => (
              <li key={t} className={i === 5 ? 'now' : ''}>
                <span className="dot">{i === 5 ? '📍' : '✓'}</span> {t}
              </li>
            ))}
          </ol>
        </div>
      </div>
      <div className="grid-3">
        <div className="mini"><b>1 · Guides &amp; Agreement</b><span>Write a guide, run a pilot, measure Cohen’s κ, adjudicate disagreements.</span></div>
        <div className="mini"><b>2 · Workflow &amp; Sampling</b><span>11 steps from task definition to drift monitoring — and leakage-free evaluation.</span></div>
        <div className="mini"><b>3 · Traps, Tools &amp; GDPR</b><span>Imbalance, LLM-gold, fatigue — plus Label Studio, Git and redaction.</span></div>
      </div>
      <Callout kind="story" title="Annotation is a measurement system">
        Quality starts with the <b>construct</b> (what concept are we observing?) and the <b>unit</b> (document, sentence, span, relation, preference?).
        Design backward from the downstream decision: <i>what will a model or analyst do differently with this dataset?</i>
      </Callout>
      <Callout kind="warn" title="No lab this week">
        Lecture 8 shipped without a <code>lab8.py</code>, so the “Python” section is an illustrative toolkit built from the tools named on the slides
        (scikit-learn, statsmodels, pandas, Git) — not an official lab solution.
      </Callout>
    </Section>
  )
}
