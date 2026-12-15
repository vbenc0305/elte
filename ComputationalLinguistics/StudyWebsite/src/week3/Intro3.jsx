import React, { useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { ngrams, words } from '../lib/ngram.js'

const FLOATERS = ['P(w|h)', 'the cat', '<s>', '</s>', 'PMI', 'n = 3', 'tek', 'eki', 'kin', '∏', 'KenLM', 'log₁₀', 'ppl', 'ing', 'der', 'und', 'the', 'ött', 'San Francisco', '🦜', 'count(h,w)', '≈', 'smooth', 'Δ', '5-gram', 'Zipf', '✍️', '📈']
const CHIP_COLORS = ['#36e2ff', '#7c5cff', '#ff6bd6', '#ffd23f', '#5cff9d', '#ff9f43']

const show = (g, mode) => (mode === 'word' ? g.join(' ') : g.join('').replace(/ /g, '␣'))

export function Hero3() {
  const [text, setText] = useState('you shall know a word by the company it keeps')
  const [n, setN] = useState(2)
  const [mode, setMode] = useState('word')
  const floaters = useMemo(
    () =>
      FLOATERS.map((g, i) => ({
        g,
        left: (i * 37) % 100,
        top: (i * 53) % 100,
        size: 15 + ((i * 7) % 28),
        delay: -((i * 1.7) % 12),
        dur: 10 + ((i * 3) % 9),
      })),
    [],
  )
  const units = mode === 'word' ? words(text) : Array.from(text.trim().toLowerCase())
  const grams = ngrams(units, n)
  const shown = grams.slice(0, 48)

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
        <p className="eyebrow">Computational Linguistics · Week 3</p>
        <h1>
          <span className="grad">N-gram</span> <span className="amp">&amp;</span> Language Model Quest
        </h1>
        <p className="lead">
          “You shall know a word by the company it keeps.” Slide a window over text, count what you see, and predict what comes next —
          then teach a tiny model to <em>babble</em>, guess languages and unmask authors.
        </p>

        <div className="poke">
          <label htmlFor="gram-input">🪟 Type anything — slide a window of size n over it:</label>
          <input id="gram-input" value={text} onChange={(e) => setText(e.target.value)} spellCheck="false" />
          <div className="btn-row">
            <span className="field-label">n =</span>
            {[1, 2, 3, 4].map((k) => (
              <button key={k} className={`btn small toggle ${n === k ? 'on' : ''}`} onClick={() => setN(k)}>{k}</button>
            ))}
            <span className="field-label" style={{ marginLeft: 10 }}>unit</span>
            <button className={`btn small toggle ${mode === 'word' ? 'on' : ''}`} onClick={() => setMode('word')}>words</button>
            <button className={`btn small toggle ${mode === 'char' ? 'on' : ''}`} onClick={() => setMode('char')}>characters</button>
          </div>
          <div className="tk-row gram-row">
            {shown.map((g, i) => (
              <span key={`${i}-${g.join('|')}`} className="tk" style={{ '--c': CHIP_COLORS[i % CHIP_COLORS.length] }}>{show(g, mode)}</span>
            ))}
            {grams.length > shown.length && <span className="muted">… +{grams.length - shown.length}</span>}
          </div>
          <p className="muted small-note">
            {units.length} {mode === 'word' ? 'words' : 'characters'} → <b className="cyan">{grams.length}</b> {n}-grams. (Spot the pattern? It is always <code>k − n + 1</code>.)
          </p>
        </div>

        <a className="cta" href="#briefing">
          Start counting ↓
        </a>
      </div>
    </header>
  )
}

const RECAP = [
  ['🔤', 'Characters', 'Text is a sequence of code points; the encoding is just how we store it.'],
  ['✂️', 'Tokens', 'Regexes, lexers and subwords turn that stream into units — rare ones form a long Zipfian tail.'],
  ['🎯', 'Today: context', 'Tokens alone ignore their neighbours. N-grams bring the neighbours back.'],
]

const TOPICS = [
  'Characters & Encodings',
  'Tokenisation & regex',
  'N-grams & language models',
  'Morphology & POS',
  'Corpus querying, mosaic n-grams',
  'Parsing & its problems',
  'Lexical resources & constructions',
  'Analogy & embeddings',
]

export function Briefing3() {
  return (
    <Section id="briefing" num="00" emoji="🧭" title="Mission briefing" tagline="Recap of Week 2 and what we do today.">
      <div className="grid-2">
        <div className="card">
          <h3>Previously on Token Quest…</h3>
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
              <li key={t} className={i === 2 ? 'now' : ''}>
                <span className="dot">{i === 2 ? '📍' : i < 2 ? '✓' : i + 1}</span> {t}
              </li>
            ))}
          </ol>
        </div>
      </div>
      <div className="grid-3">
        <div className="mini"><b>1 · Count</b><span>Slide a window of n elements over characters or words. Count what you see.</span></div>
        <div className="mini"><b>2 · Predict</b><span>Counts become conditional probabilities. Sparsity bites — smoothing and back-off save us.</span></div>
        <div className="mini"><b>3 · Apply</b><span>Language ID, spell checking, collocations, constructions, stylometry — all from n-grams.</span></div>
      </div>
      <Callout kind="story" title="Fun fact from the lecture">
        GPT is — in a way — a <b>neural, infinite-order, smoothed n-gram model</b> with learned continuous representations. Before neural
        LMs, a 5-gram KenLM with modified Kneser–Ney trained on billions of words was the state of the art, fast enough for real-time speech recognition.
      </Callout>
    </Section>
  )
}
