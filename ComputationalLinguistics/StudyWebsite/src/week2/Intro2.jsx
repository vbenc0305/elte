import React, { useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { tokenizeBasic, splitWs } from '../lib/tok.js'

const FLOATERS = ['<b>', '(a+)+', '▁the', '##ing', '\\d+', '.*?', '(?=', '(?<!', 'BPE', '✂️', '[UNK]', '▁token', 'Zipf', '\\b', '</w>', '(?P<w>', 'U.S.A.', "can't", '3.14kg', '🍎', '今日', '▁Ǡ', '+', '{n,m}']

const CHIP_COLORS = ['#36e2ff', '#7c5cff', '#ff6bd6', '#ffd23f', '#5cff9d', '#ff9f43']

export function Hero2() {
  const [text, setText] = useState("Dr. Smith can't pay 1 000 Ft for U.S.A. tokens!")
  const floaters = useMemo(
    () =>
      FLOATERS.map((g, i) => ({
        g,
        left: (i * 41) % 100,
        top: (i * 59) % 100,
        size: 16 + ((i * 7) % 30),
        delay: -((i * 1.9) % 12),
        dur: 10 + ((i * 3) % 9),
      })),
    [],
  )
  const naive = splitWs(text)
  const smarter = tokenizeBasic(text)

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
        <p className="eyebrow">Computational Linguistics · Week 2</p>
        <h1>
          Tokenisation <span className="amp">&amp;</span> <span className="grad">Regex</span> Quest
        </h1>
        <p className="lead">
          Where does one word end and the next begin? Slice text with regexes, break them with <em>catastrophic backtracking</em>,
          build a lexer, then train a Byte-Pair Encoder from scratch.
        </p>

        <div className="poke">
          <label htmlFor="slice-input">✂️ Type anything — see how differently two tokenisers slice it:</label>
          <input id="slice-input" value={text} onChange={(e) => setText(e.target.value)} spellCheck="false" />
          <div className="slice-row">
            <span className="tag">split()</span>
            <div className="tk-row">
              {naive.map((t, i) => (
                <span key={i} className="tk" style={{ '--c': CHIP_COLORS[i % CHIP_COLORS.length] }}>{t}</span>
              ))}
            </div>
            <b className="count">{naive.length}</b>
          </div>
          <div className="slice-row">
            <span className="tag">\w+|[^\w\s]</span>
            <div className="tk-row">
              {smarter.map((t, i) => (
                <span key={i} className="tk" style={{ '--c': CHIP_COLORS[i % CHIP_COLORS.length] }}>{t}</span>
              ))}
            </div>
            <b className="count">{smarter.length}</b>
          </div>
          <p className="muted small-note">Neither is right: “1 000 Ft” is one number, “U.S.A.” is one abbreviation, “can't” is arguably two words. Let's fix that.</p>
        </div>

        <a className="cta" href="#briefing">
          Start slicing ↓
        </a>
      </div>
    </header>
  )
}

const RECAP = [
  ['🔤', 'Text = character sequences', 'Printable & control characters, single or multi-byte, with many (wasteful) representations.'],
  ['🕰️', 'Legacy everywhere', 'ASCII → codepages → Unicode. We care about the logical value, not the bytes.'],
  ['📦', 'Dense vs. individual', 'Characters are too fine, so we condense them into tokens (for humans: constructions).'],
]

const TOPICS = [
  'Characters & Encodings',
  'Tokenisation & regex',
  'Morphology, POS & n-grams',
  'Corpus querying, mosaic n-grams',
  'Parsing & its problems',
  'Lexical resources & constructions',
  'Analogy & embeddings',
]

export function Briefing2() {
  return (
    <Section id="briefing" num="00" emoji="🧭" title="Mission briefing" tagline="Recap of Week 1 and what we do today.">
      <div className="grid-2">
        <div className="card">
          <h3>Previously on Chars Quest…</h3>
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
              <li key={t} className={i === 1 ? 'now' : ''}>
                <span className="dot">{i === 1 ? '📍' : i === 0 ? '✓' : i + 1}</span> {t}
              </li>
            ))}
          </ol>
        </div>
      </div>
      <div className="grid-3">
        <div className="mini"><b>1 · Regex</b><span>Greedy, lazy, lookaround, named groups and the dangers of backtracking.</span></div>
        <div className="mini"><b>2 · Lexers</b><span>Ordered pattern–action rules turn text into typed tokens (and show why it is an uphill battle).</span></div>
        <div className="mini"><b>3 · Subwords</b><span>Flip the problem: instead of splitting, <i>merge</i>. BPE, WordPiece, SentencePiece.</span></div>
      </div>
      <Callout kind="story" title="The most important sentence of the week">
        Tokenisation is <b>not</b> language modelling. Context is intentionally ignored — its job is to efficiently compress the
        corpus (the vocabulary) for downstream processing.
      </Callout>
    </Section>
  )
}
