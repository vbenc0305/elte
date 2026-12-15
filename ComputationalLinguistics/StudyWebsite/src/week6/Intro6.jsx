import React, { useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { CORPUS, LEVELS, LEVEL_COLORS, tokenAt, coverOf, runMosaic, abstraction } from '../lib/mosaic6.js'

const FLOATERS = [
  'Mosaic', 'lemma:akar', '[/V][Inf]', 'LC_ALL=C', 'sort | uniq -c', '3⁵ = 243', 'DET→ADJ→NOUN', 'egy-egy',
  'Bardiwac', 'posting list', 'VByte', 'Δ', 'Roaring', 'subsumption', 'cloze', 'CoNLL-U', 'galloping',
  '[/N][Acc]', 'szójáték', 'FEAT:Number=Plur', '🧩', '🔐', '🗝️', '✓',
]

const ROW_PRESETS = [
  ['🔤 all word forms', [0, 0, 0, 0, 0]],
  ['🌱 all lemmas', [1, 1, 1, 1, 1]],
  ['🏷️ all POS tags', [2, 2, 2, 2, 2]],
]

export function Hero6() {
  const sample = CORPUS[0]
  const ideal = useMemo(() => runMosaic(CORPUS, 1).ideal, [])
  const [lv, setLv] = useState([0, 0, 0, 0, 0])
  const cycle = (i) => setLv((l) => l.map((x, k) => (k === i ? (x + 1) % 3 : x)))
  const cover = coverOf(CORPUS, sample, lv)
  const same = (a, b) => a.every((x, i) => x === b[i])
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
        <p className="eyebrow">Computational Linguistics · Week 6</p>
        <h1>
          <span className="grad">Mosaic</span> <span className="amp">n-</span>grams Quest
        </h1>
        <p className="lead">
          Words, lemmas or POS tags — which level is <em>right</em> for each slot of a pattern? Turn the dials, crack the lock, and learn how
          corpus tools count billions of patterns without drowning.
        </p>

        <div className="poke">
          <label>🔐 Dial lock — click a word to turn its dial (word form → lemma → POS tag):</label>
          <div className="dial-row">
            {sample.tokens.map((tok, i) => (
              <button key={i} className="dial-tok" style={{ '--c': LEVEL_COLORS[lv[i]] }} onClick={() => cycle(i)} title="Turn the dial">
                <small>{LEVELS[lv[i]]}</small>
                <b>{tokenAt(tok, lv[i])}</b>
                <i>↻</i>
              </button>
            ))}
          </div>
          <div className="btn-row">
            {ROW_PRESETS.map(([label, c]) => (
              <button key={label} className={`btn small toggle ${same(lv, c) ? 'on' : ''}`} onClick={() => setLv(c)}>{label}</button>
            ))}
            <button className={`btn small toggle ${same(lv, ideal.combo) ? 'on' : ''}`} onClick={() => setLv(ideal.combo)}>🧩 mosaic ideal</button>
          </div>
          <div className="morph-meta">
            <span>Matches <b>{cover.length}</b> of {CORPUS.length} sentences</span>
            <span>Abstraction score: <code>{abstraction(lv)}</code> / 10</span>
            <span>Possible mosaics for this 5-gram: <code>3⁵ = 243</code></span>
          </div>
          <p className="muted small-note">
            “A nagymamája levesét akarta főzni” = <i>wanted to cook grandma’s soup</i>. Every dial position is a different pattern — most of them useless, a few perfect.
          </p>
        </div>

        <a className="cta" href="#briefing">
          Open the lock ↓
        </a>
      </div>
    </header>
  )
}

const RECAP = [
  ['🧬', 'Units & classes', 'Text is words / subwords / lemmas / morphemes / POS tags — it depends how detailed the splitting is.'],
  ['🪟', 'N-gram models', 'Crude but powerful, and either interpretable XOR powerful. Smoothing or classes fight data sparsity.'],
  ['⚓', 'Anchors', 'Function words appear everywhere. Replacing them with grammatical functions is easy; content words are hard.'],
  ['🧩', 'Today: mosaic', 'Let every slot of a pattern choose its own abstraction level — and count them all efficiently.'],
]

const TOPICS = [
  'Characters & Encodings',
  'Tokenisation & regex',
  'N-grams & language models',
  'Morphology, Spell & POS',
  'Corpus querying, mosaic n-grams',
  'Parsing & its problems',
  'Lexical resources & constructions',
  'Analogy & embeddings',
]

export function Briefing6() {
  return (
    <Section id="briefing" num="00" emoji="🧭" title="Mission briefing" tagline="From uniform n-grams to patterns with a mixed abstraction level.">
      <div className="grid-2">
        <div className="card">
          <h3>Previously on Gram Quest…</h3>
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
              <li key={t} className={i === 4 ? 'now' : ''}>
                <span className="dot">{i === 4 ? '📍' : i < 4 ? '✓' : i + 1}</span> {t}
              </li>
            ))}
          </ol>
        </div>
      </div>
      <div className="grid-3">
        <div className="mini"><b>1 · Dials &amp; mosaics</b><span>Unit, begin/end and abstraction level: the three parameters of a corpus pattern.</span></div>
        <div className="mini"><b>2 · Counting &amp; indexing</b><span>sort | uniq -c, locales, reverse indices, delta/VByte and galloping search.</span></div>
        <div className="mini"><b>3 · Strategies &amp; cloze</b><span>Noun-phrase compression, morphemes, and the word-guessing game that motivates it all.</span></div>
      </div>
      <Callout kind="story" title="The dial-lock analogy">
        Every “word” is a dial, every “level of abstraction” is a position, and <b>the construction unlocks the lock</b>. Classic models force
        all dials to the same position (all words, all lemmas, all tags). The mosaic method lets every dial find its own — a step from
        generative grammar towards <b>usage-based</b> linguistics.
      </Callout>
    </Section>
  )
}
