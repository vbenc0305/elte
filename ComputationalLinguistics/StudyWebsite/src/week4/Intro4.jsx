import React, { useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'

const FLOATERS = [
  'Levenshtein', 'Damerau', 'Hunspell', '-ban/-ben', '5,040 forms', 'emMorph',
  'UPOS', 'Viterbi', 'O(n|T|²)', 'MDL', 'Morfessor', 'Brill', 'P(tᵢ|tᵢ₋₁)',
  'Q(wᵢ|tᵢ)', 'k-t-b', 'kataba', 'kitaab', 'Donaudampfschiff', 'leg+rossz+abb',
  'st:t fl:B', '✓', '✗', '🧬', '🌲',
]

const PRESETS = [
  {
    word: 'házakban',
    lang: 'Hungarian · Agglutinative',
    pieces: [
      { text: 'ház', role: 'stem', color: '#36e2ff' },
      { text: '+ak', role: 'PL (plural)', color: '#7c5cff' },
      { text: '+ban', role: 'INE (in, back vowel)', color: '#ff6bd6' },
    ],
    lemma: 'ház',
    pos: 'NOUN · Case=Ine|Number=Plur',
    note: 'Clear morpheme boundaries + back-vowel harmony (-ban, not -ben).',
  },
  {
    word: 'unbelievable',
    lang: 'English · Analytic',
    pieces: [
      { text: 'un+', role: 'derivational prefix', color: '#ffd23f' },
      { text: 'believ(e)', role: 'stem', color: '#36e2ff' },
      { text: '+able', role: 'derivational suffix', color: '#ff6bd6' },
    ],
    lemma: 'unbelievable',
    pos: 'ADJ · Degree=Pos',
    note: 'BPE might split this by frequency; Morfessor & linguistics aim for un + believe + able.',
  },
  {
    word: 'Donaudampfschiff',
    lang: 'German · Compounding',
    pieces: [
      { text: 'Donau', role: 'noun (Danube)', color: '#36e2ff' },
      { text: 'dampf', role: 'noun (steam)', color: '#7c5cff' },
      { text: 'schiff', role: 'noun (ship)', color: '#ff6bd6' },
    ],
    lemma: 'Donaudampfschiff',
    pos: 'NOUN · Gender=Neut',
    note: 'Productive compounding creates open vocabularies that flat wordlists can never cover.',
  },
  {
    word: 'fejetlenség',
    lang: 'Hungarian · Derivational stack',
    pieces: [
      { text: 'fej', role: 'stem (head)', color: '#36e2ff' },
      { text: '+etlen', role: 'priv. (-less)', color: '#ffd23f' },
      { text: '+ség', role: 'nominaliser (-ness)', color: '#ff6bd6' },
    ],
    lemma: 'fejetlenség',
    pos: 'NOUN · Case=Nom',
    note: 'emMorph can peel off both derivational layers (dstem: fej) or stop at the noun lemma.',
  },
  {
    word: 'legrosszabb',
    lang: 'Hungarian · Circumfix',
    pieces: [
      { text: 'leg+', role: 'superlative prefix', color: '#ffd23f' },
      { text: 'rossz', role: 'stem (bad)', color: '#36e2ff' },
      { text: '+abb', role: 'comparative suffix', color: '#ff6bd6' },
    ],
    lemma: 'rossz',
    pos: 'ADJ · Degree=Sup',
    note: 'Circumfixation wraps the stem on BOTH sides — suffix-only lemmatisers break here!',
  },
  {
    word: 'Arbeitszimmer',
    lang: 'German · Linking -s-',
    pieces: [
      { text: 'Arbeit', role: 'noun (work)', color: '#36e2ff' },
      { text: '+s+', role: 'Fugenelement (linking)', color: '#5cff9d' },
      { text: 'zimmer', role: 'noun (room)', color: '#ff6bd6' },
    ],
    lemma: 'Arbeitszimmer',
    pos: 'NOUN · Gender=Neut',
    note: 'Without the linking -s-, Hunspell flags *Arbeitzimmer as a typo.',
  },
]

function analyzeCustom(raw) {
  const w = raw.trim()
  const hit = PRESETS.find((p) => p.word.toLowerCase() === w.toLowerCase())
  if (hit) return hit
  // Lightweight heuristic dissection so typing any word feels alive
  const lower = w.toLowerCase()
  const pieces = []
  let rest = w
  for (const pre of ['leg', 'meg', 'un', 're', 'dis', 'in']) {
    if (lower.startsWith(pre) && rest.length > pre.length + 2) {
      pieces.push({ text: `${rest.slice(0, pre.length)}+`, role: 'prefix?', color: '#ffd23f' })
      rest = rest.slice(pre.length)
      break
    }
  }
  const suffixes = ['ban', 'ben', 'nak', 'nek', 'hoz', 'hez', 'höz', 'val', 'vel', 'ság', 'ség', 'ing', 'ed', 'able', 'tion', 'ness', 'ly', 's']
  let tail = null
  for (const suf of suffixes) {
    if (rest.toLowerCase().endsWith(suf) && rest.length > suf.length + 1) {
      tail = { text: `+${rest.slice(-suf.length)}`, role: 'suffix?', color: '#ff6bd6' }
      rest = rest.slice(0, -suf.length)
      break
    }
  }
  if (rest) pieces.push({ text: rest, role: 'stem?', color: '#36e2ff' })
  if (tail) pieces.push(tail)
  return {
    word: w || '…',
    lang: 'Heuristic preview',
    pieces: pieces.length ? pieces : [{ text: '…', role: 'type a word', color: '#36e2ff' }],
    lemma: rest || w || '—',
    pos: 'Try a preset or explore the labs below!',
    note: 'Real analysers use finite-state transducers (Hunspell / emMorph) or MDL (Morfessor) rather than greedy suffix stripping.',
  }
}

export function Hero4() {
  const [text, setText] = useState('házakban')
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
  const info = analyzeCustom(text)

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
        <p className="eyebrow">Computational Linguistics · Week 4</p>
        <h1>
          <span className="grad">Morphology</span>, Spell <span className="amp">&amp;</span> POS Quest
        </h1>
        <p className="lead">
          Subwords ignore grammar. Real words carry <em>hidden blueprints</em>: stems, affixes, vowel harmony, and syntactic roles.
          Crack typos with edit distance, dissect agglutinative monsters, and decode tag sequences with Viterbi.
        </p>

        <div className="poke">
          <label htmlFor="morph-input">🔬 Morph Microscope — type any word or pick a specimen:</label>
          <input id="morph-input" value={text} onChange={(e) => setText(e.target.value)} spellCheck="false" />
          <div className="btn-row">
            {PRESETS.map((p) => (
              <button
                key={p.word}
                className={`btn small toggle ${text.toLowerCase() === p.word.toLowerCase() ? 'on' : ''}`}
                onClick={() => setText(p.word)}
              >
                {p.word}
              </button>
            ))}
          </div>
          <div className="tk-row gram-row">
            {info.pieces.map((pc, i) => (
              <span key={`${pc.text}-${i}`} className="tk" style={{ '--c': pc.color }}>
                {pc.text} <small>{pc.role}</small>
              </span>
            ))}
          </div>
          <div className="morph-meta">
            <span><b>{info.lang}</b></span>
            <span>Lemma: <code>{info.lemma}</code></span>
            <span>Tag: <code>{info.pos}</code></span>
          </div>
          <p className="muted small-note">{info.note}</p>
        </div>

        <a className="cta" href="#briefing">
          Dissect words ↓
        </a>
      </div>
    </header>
  )
}

const RECAP = [
  ['🔤', 'Characters', 'Code points & encodings (UTF-8, Latin-2) turn bytes into text.'],
  ['✂️', 'Tokens', 'Regexes, lexers & BPE chop text into units — but ignore word families.'],
  ['🪟', 'N-grams', 'Context probabilities score sequences — but suffer severe sparsity on rich morphology.'],
  ['🧬', 'Today: structure', 'Words have internal morphemes, lemmas, and POS tags that tame sparsity & power spell checking.'],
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

export function Briefing4() {
  return (
    <Section id="briefing" num="00" emoji="🧭" title="Mission briefing" tagline="From blind subwords to linguistic structure.">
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
              <li key={t} className={i === 3 ? 'now' : ''}>
                <span className="dot">{i === 3 ? '📍' : i < 3 ? '✓' : i + 1}</span> {t}
              </li>
            ))}
          </ol>
        </div>
      </div>
      <div className="grid-3">
        <div className="mini"><b>1 · Spell &amp; Noisy Channel</b><span>Edit distance + Hunspell + n-gram context catch non-word and real-word errors.</span></div>
        <div className="mini"><b>2 · Morphology &amp; Lemmas</b><span>FSTs, Morfessor MDL, and suffix balancing tame 5,040-form paradigms.</span></div>
        <div className="mini"><b>3 · POS &amp; Viterbi</b><span>HMMs, Universal Dependencies, and Brill rules tag words in context.</span></div>
      </div>
      <Callout kind="story" title="Why flat dictionaries lose">
        In English you can almost list every word form. In Hungarian, a single verb can have <b>5,040 inflected forms</b> — and nouns stack
        plural, possessive, and case suffixes freely. That’s why Hungarian computational linguistics pioneered <b>Hunspell</b> and <b>emMorph</b>!
      </Callout>
    </Section>
  )
}
