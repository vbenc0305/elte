import React, { useMemo, useState } from 'react'
import { Section, Callout, Tabs } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { wordCounts, zipfCorpus } from '../lib/tok.js'

/* ------------------------------------------------------------------ Zipf */
const SAMPLE = `Tokenisation is the first step of almost every text pipeline. We take a long sequence of characters and cut it into pieces that later steps can count, tag, parse or embed. Most of the time words are separated by spaces, but the spaces lie, and punctuation sticks to the words it touches. The most common words, like the, of, and a, appear again and again, while most other words appear only once or twice. This is the power law that linguists call Zipf's law: the frequency of a word is roughly proportional to one over its rank. The second most common word is about half as frequent as the first, the third about a third, and so on. A corpus is simply a collection of texts that were actually said or written, and its distribution has a very long tail of rare words. Rare words are exactly the ones that models struggle with, because they are seen so seldom that no statistics can be trusted. That is why we try to classify rare elements by their context and morphology, or to cut them into smaller and more frequent pieces.`

function ZipfChart({ counts, log }) {
  const W = 620
  const H = 280
  const pad = { l: 46, r: 14, t: 14, b: 34 }
  const iw = W - pad.l - pad.r
  const ih = H - pad.t - pad.b
  if (!counts.length) return null
  const f1 = counts[0][1]

  if (!log) {
    const top = counts.slice(0, 15)
    const bw = iw / top.length
    return (
      <svg viewBox={`0 0 ${W} ${H}`} className="zipf-svg" role="img" aria-label="Top words by frequency">
        {top.map(([w, c], i) => {
          const h = (c / f1) * ih
          const ideal = (f1 / (i + 1) / f1) * ih
          return (
            <g key={w}>
              <rect x={pad.l + i * bw + 3} y={pad.t + ih - h} width={bw - 6} height={h} rx="5" fill="url(#zg)" />
              <line x1={pad.l + i * bw + 1} x2={pad.l + (i + 1) * bw - 1} y1={pad.t + ih - ideal} y2={pad.t + ih - ideal} stroke="#ffd23f" strokeWidth="2" strokeDasharray="4 3" />
              <text x={pad.l + i * bw + bw / 2} y={pad.t + ih - h - 4} textAnchor="middle" fontSize="10" fill="#a4a8cc">{c}</text>
              <text x={pad.l + i * bw + bw / 2} y={H - 14} textAnchor="middle" fontSize="10" fill="#eef0ff">{w.length > 8 ? `${w.slice(0, 7)}…` : w}</text>
            </g>
          )
        })}
        <defs>
          <linearGradient id="zg" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0" stopColor="#7c5cff" />
            <stop offset="1" stopColor="#ff6bd6" />
          </linearGradient>
        </defs>
        <text x={pad.l} y={H - 1} fontSize="10" fill="#a4a8cc">dashed yellow = ideal Zipf (f₁ / rank)</text>
      </svg>
    )
  }

  const maxLogR = Math.log10(counts.length)
  const maxLogF = Math.log10(f1) || 1
  const x = (r) => pad.l + (Math.log10(r) / (maxLogR || 1)) * iw
  const y = (f) => pad.t + ih - (Math.log10(f) / maxLogF) * ih
  const pts = counts.map(([, c], i) => `${x(i + 1)},${y(c)}`).join(' ')
  const ticksX = [1, 10, 100, 1000].filter((t) => t <= counts.length)
  const ticksY = [1, 10, 100, 1000].filter((t) => t <= f1)
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="zipf-svg" role="img" aria-label="Log-log rank frequency plot">
      {ticksX.map((t) => (
        <g key={`x${t}`}>
          <line x1={x(t)} x2={x(t)} y1={pad.t} y2={pad.t + ih} stroke="rgba(255,255,255,.08)" />
          <text x={x(t)} y={H - 16} textAnchor="middle" fontSize="10" fill="#a4a8cc">{t}</text>
        </g>
      ))}
      {ticksY.map((t) => (
        <g key={`y${t}`}>
          <line x1={pad.l} x2={pad.l + iw} y1={y(t)} y2={y(t)} stroke="rgba(255,255,255,.08)" />
          <text x={pad.l - 6} y={y(t) + 3} textAnchor="end" fontSize="10" fill="#a4a8cc">{t}</text>
        </g>
      ))}
      <line x1={x(1)} y1={y(f1)} x2={x(counts.length)} y2={y(Math.max(1, f1 / counts.length))} stroke="#ffd23f" strokeWidth="2" strokeDasharray="5 4" />
      <polyline points={pts} fill="none" stroke="#36e2ff" strokeWidth="2.5" strokeLinejoin="round" />
      {counts.slice(0, 400).map(([w, c], i) => (
        <circle key={w} cx={x(i + 1)} cy={y(c)} r="2.6" fill="#ff6bd6"><title>{`#${i + 1} ${w}: ${c}`}</title></circle>
      ))}
      <text x={pad.l + iw / 2} y={H - 2} textAnchor="middle" fontSize="10" fill="#a4a8cc">rank (log) →</text>
      <text x="10" y={pad.t + 10} fontSize="10" fill="#a4a8cc">freq (log)</text>
      <text x={pad.l + iw - 4} y={pad.t + 12} textAnchor="end" fontSize="10" fill="#ffd23f">- - - ideal Zipf slope −1</text>
    </svg>
  )
}

function Zipf() {
  const [text, setText] = useState(SAMPLE)
  const [log, setLog] = useState(true)
  const [seed, setSeed] = useState(0)
  const mission = useMission()
  const counts = useMemo(() => wordCounts(text), [text])
  const total = counts.reduce((a, [, c]) => a + c, 0)
  const hapax = counts.filter(([, c]) => c === 1).length
  const top10 = counts.slice(0, 10).reduce((a, [, c]) => a + c, 0)

  const generate = () => {
    const s = seed + 1
    setSeed(s)
    setText(zipfCorpus(s))
    setLog(true)
    mission('w2-zipf')
  }

  return (
    <div className="card">
      <h3>📉 Zipf's law — the shape of language</h3>
      <p className="muted">
        Words follow a <b>power law</b>: a few types are very frequent, most are rare. On log–log axes it becomes a straight line.
        Paste your own text, or generate a big corpus where P(rank r) ∝ 1/r.
      </p>
      <div className="btn-row">
        <button className={`btn toggle ${log ? 'on' : ''}`} onClick={() => setLog(true)}>log–log</button>
        <button className={`btn toggle ${!log ? 'on' : ''}`} onClick={() => setLog(false)}>linear top-15</button>
        <button className="btn primary" onClick={generate}>🎲 Generate a Zipfian corpus</button>
        <button className="btn" onClick={() => setText(SAMPLE)}>↺ Sample text</button>
      </div>
      <ZipfChart counts={counts} log={log} />
      <div className="stats">
        <div className="stat"><b>{total}</b><span>tokens</span><small>running words</small></div>
        <div className="stat"><b>{counts.length}</b><span>types</span><small>distinct words</small></div>
        <div className="stat"><b>{total ? Math.round((hapax / counts.length) * 100) : 0}%</b><span>hapax</span><small>types seen once</small></div>
        <div className="stat"><b>{total ? Math.round((top10 / total) * 100) : 0}%</b><span>top-10 share</span><small>of all tokens</small></div>
      </div>
      <details className="details">
        <summary>✏️ Edit the corpus ({text.length.toLocaleString()} characters)</summary>
        <textarea className="area" value={text} onChange={(e) => setText(e.target.value)} spellCheck="false" rows={6} />
      </details>
      <Callout kind="tip" title="Why do we care?">
        The distribution is <b>scale-free</b>: you need to resample it before using normal-distribution tools, and almost half of the
        vocabulary is seen only once. Rare elements must be normalised — by classifying them with context and morphology
        (later lectures), or by cutting them into frequent <i>subwords</i> (the end of this week).
      </Callout>
    </div>
  )
}

/* ------------------------------------------------------------------ whitespace lies */
const LIES = [
  { text: '1 000 000,00 Ft', naive: ['1', '000', '000,00', 'Ft'], better: ['1 000 000,00', 'Ft'], why: 'Sometimes there are spaces inside a word (here: a number).' },
  { text: 'U.S.A. is big.', naive: ['U.S.A.', 'is', 'big.'], better: ['U.S.A.', 'is', 'big', '.'], why: 'Punctuation is attached to the word, but sometimes it is part of the word (abbreviations).' },
  { text: "Don't stop!", naive: ["Don't", 'stop!'], better: ['Do', "n't", 'stop', '!'], why: 'Suffixes and function words get glued to the word — clitics, contractions.' },
  { text: 'New York is huge', naive: ['New', 'York', 'is', 'huge'], better: ['New York', 'is', 'huge'], why: 'Known multiword expressions may be merged where it is logical.' },
  { text: 'Szeretlek, Zoli!', naive: ['Szeretlek,', 'Zoli!'], better: ['Szeretlek', ',', 'Zoli', '!'], why: 'Prefixes, suffixes and punctuation marks stick to the headword.' },
  { text: '今日はいい天気ですね。', naive: ['今日はいい天気ですね。'], better: ['今日', 'は', 'いい', '天気', 'です', 'ね', '。'], why: 'No whitespace at all in many languages — there is nothing to split on!' },
]

function Lies() {
  const [open, setOpen] = useState(() => new Set())
  const mission = useMission()
  const toggle = (i) => {
    const n = new Set(open)
    n.add(i)
    setOpen(n)
    if (n.size >= 4) mission('w2-lies')
  }
  return (
    <div className="card">
      <h3>🤥 The whitespace lies</h3>
      <p className="muted">“Words are separated by spaces.” Click each phrase to expose what <code>text.split()</code> gets wrong.</p>
      <div className="lies">
        {LIES.map((l, i) => {
          const on = open.has(i)
          return (
            <button key={l.text} className={`lie ${on ? 'on' : ''}`} onClick={() => toggle(i)}>
              <div className="lie-text">{l.text}</div>
              {on ? (
                <div className="lie-body">
                  <div><span className="tag bad">split()</span><span className="tk-row">{l.naive.map((t, k) => <span key={k} className="tk bad">{t}</span>)}</span></div>
                  <div><span className="tag good">better</span><span className="tk-row">{l.better.map((t, k) => <span key={k} className="tk good">{t}</span>)}</span></div>
                  <small>{l.why}</small>
                </div>
              ) : (
                <small className="muted">click to reveal 👀</small>
              )}
            </button>
          )
        })}
      </div>
      <p className="mission-hint">🎯 Mission: expose at least 4 lies. ({Math.min(open.size, 4)}/4)</p>
    </div>
  )
}

/* ------------------------------------------------------------------ approach */
const APPROACHES = [
  {
    id: 'trad', emoji: '📏', label: 'Traditional',
    points: ['Take words between spaces and separate punctuation where needed', 'Split the text into sentences in the same step (generative grammar is sentence-based)', 'Merge known multiword expressions and numbers', 'Classify tokens: IP address, URL, number, common word', 'Only decide where you are highly confident — separate uncertainty, irregularity and noise'],
  },
  {
    id: 'sub', emoji: '🧩', label: 'Subword',
    points: ['Reverse the task: instead of segmenting, merge elements — like a compression algorithm', 'Vocabulary size matters, and so do out-of-vocabulary words', 'Language agnostic and data driven', 'Must respect the non-linear nature of language (unlike stream compression)', 'Intentionally contradicts traditional morphology and human intuition'],
  },
]

function Approaches() {
  const [a, setA] = useState('trad')
  const cur = APPROACHES.find((x) => x.id === a)
  return (
    <div className="card">
      <h3>🛤️ Two philosophies</h3>
      <Tabs tabs={APPROACHES.map(({ id, emoji, label }) => ({ id, emoji, label }))} active={a} onChange={setA} />
      <ul className="plain tab-body" key={a}>
        {cur.points.map((p) => <li key={p}>{p}</li>)}
      </ul>
    </div>
  )
}

export function Foundations() {
  return (
    <Section id="why" num="01" emoji="🧱" title="What is a token?" tagline="Linguistic intuition, Zipf's law and why splitting on spaces is not enough.">
      <Lies />
      <Zipf />
      <Approaches />
    </Section>
  )
}
