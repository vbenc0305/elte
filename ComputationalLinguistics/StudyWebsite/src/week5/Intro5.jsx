import React, { useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'

const FLOATERS = [
  'S → NP VP', 'nsubj', 'obj', 'obl', 'amod', 'ROOT', 'O(n³)', 'Shift-Reduce',
  'CYK', 'Non-projective', 'LAS 94.2%', 'UAS 96.8%', 'BIO', 'B-PER', 'I-ORG',
  'c-command', 'X-bar', 'Universal Dependencies', 'CoNLL-U', 'Penn Treebank',
  'benepar', 'stanza', '🌳', '🌲', '⚡', '🥞',
]

const HERO_PRESETS = [
  {
    text: 'I shot an elephant in my pajamas',
    lang: 'English · Groucho Marx Ambiguity',
    root: 'shot',
    bracket: '[S [NP I] [VP [V shot] [NP an elephant] [PP in my pajamas]]]',
    depSummary: 'root: shot · nsubj: I · obj: elephant · obl: pajamas',
    tokens: [
      { id: 1, text: 'I', upos: 'PRON', head: 2, deprel: 'nsubj', color: '#7c5cff' },
      { id: 2, text: 'shot', upos: 'VERB', head: 0, deprel: 'root', color: '#ff6bd6' },
      { id: 3, text: 'an', upos: 'DET', head: 4, deprel: 'det', color: '#5cff9d' },
      { id: 4, text: 'elephant', upos: 'NOUN', head: 2, deprel: 'obj', color: '#36e2ff' },
      { id: 5, text: 'in', upos: 'ADP', head: 7, deprel: 'case', color: '#ffd23f' },
      { id: 6, text: 'my', upos: 'PRON', head: 7, deprel: 'nmod:poss', color: '#7c5cff' },
      { id: 7, text: 'pajamas', upos: 'NOUN', head: 2, deprel: 'obl', color: '#36e2ff' },
    ],
    note: 'PP "in my pajamas" can attach either to VP (the speaker wore them) or NP (the elephant wore them!).',
  },
  {
    text: 'Göncz Árpád Amerikában élő magyarokkal találkozott',
    lang: 'Hungarian · Participial Clause',
    root: 'találkozott',
    bracket: '[S [NP Göncz Árpád] [VP [NP [RC Amerikában élő] magyarokkal] [V találkozott]]]',
    depSummary: 'root: találkozott · nsubj: Árpád · obl: magyarokkal · acl: élő',
    tokens: [
      { id: 1, text: 'Göncz', upos: 'PROPN', head: 2, deprel: 'flat:name', color: '#36e2ff' },
      { id: 2, text: 'Árpád', upos: 'PROPN', head: 6, deprel: 'nsubj', color: '#36e2ff' },
      { id: 3, text: 'Amerikában', upos: 'PROPN', head: 4, deprel: 'obl', color: '#ffd23f' },
      { id: 4, text: 'élő', upos: 'ADJ', head: 5, deprel: 'acl', color: '#5cff9d' },
      { id: 5, text: 'magyarokkal', upos: 'NOUN', head: 6, deprel: 'obl', color: '#36e2ff' },
      { id: 6, text: 'találkozott', upos: 'VERB', head: 0, deprel: 'root', color: '#ff6bd6' },
    ],
    note: 'From actual TV news footage! Participial modifiers precede their head noun in Hungarian.',
  },
  {
    text: 'János meg tudja írni a házit',
    lang: 'Hungarian · Non-Projective Verb Prefix',
    root: 'tudja',
    bracket: '[S [NP János] [VP [PRT meg] [V tudja] [INF írni] [NP a házit]]]',
    depSummary: 'root: tudja · nsubj: János · xcomp: írni · compound:prt: meg (⚡ CROSSING!)',
    tokens: [
      { id: 1, text: 'János', upos: 'PROPN', head: 3, deprel: 'nsubj', color: '#36e2ff' },
      { id: 2, text: 'meg', upos: 'PART', head: 4, deprel: 'compound:prt', color: '#ff6b7a' },
      { id: 3, text: 'tudja', upos: 'VERB', head: 0, deprel: 'root', color: '#ff6bd6' },
      { id: 4, text: 'írni', upos: 'VERB', head: 3, deprel: 'xcomp', color: '#5cff9d' },
      { id: 5, text: 'a', upos: 'DET', head: 6, deprel: 'det', color: '#ffd23f' },
      { id: 6, text: 'házit', upos: 'NOUN', head: 4, deprel: 'obj', color: '#36e2ff' },
    ],
    note: 'Non-projective! The coverb "meg" belongs to "írni", but "tudja" intervenes between them.',
  },
  {
    text: 'The young scientist published a new paper',
    lang: 'English · Standard Projective Tree',
    root: 'published',
    bracket: '[S [NP The young scientist] [VP [V published] [NP a new paper]]]',
    depSummary: 'root: published · nsubj: scientist · obj: paper · amod: young, new',
    tokens: [
      { id: 1, text: 'The', upos: 'DET', head: 3, deprel: 'det', color: '#ffd23f' },
      { id: 2, text: 'young', upos: 'ADJ', head: 3, deprel: 'amod', color: '#5cff9d' },
      { id: 3, text: 'scientist', upos: 'NOUN', head: 4, deprel: 'nsubj', color: '#36e2ff' },
      { id: 4, text: 'published', upos: 'VERB', head: 0, deprel: 'root', color: '#ff6bd6' },
      { id: 5, text: 'a', upos: 'DET', head: 7, deprel: 'det', color: '#ffd23f' },
      { id: 6, text: 'new', upos: 'ADJ', head: 7, deprel: 'amod', color: '#5cff9d' },
      { id: 7, text: 'paper', upos: 'NOUN', head: 4, deprel: 'obj', color: '#36e2ff' },
    ],
    note: 'Clean SVO tree without crossing arcs — perfect baseline for both CFG and Dependency parsing.',
  },
]

function analyzeHeroSentence(raw) {
  const q = raw.trim()
  const hit = HERO_PRESETS.find((p) => p.text.toLowerCase() === q.toLowerCase())
  if (hit) return hit

  const words = q.split(/\s+/).filter(Boolean)
  if (!words.length) {
    return {
      text: '…',
      lang: 'Type a sentence',
      root: '—',
      bracket: '[S …]',
      depSummary: 'Type a sentence above to preview syntax structure',
      tokens: [],
      note: 'Parsing maps linear sequences of words into hierarchical tree structures.',
    }
  }

  // Heuristic mock parse for custom sentences
  const rootIdx = Math.max(0, Math.min(words.length - 1, Math.floor(words.length / 2)))
  const rootWord = words[rootIdx]
  const tokens = words.map((w, idx) => {
    const isRoot = idx === rootIdx
    return {
      id: idx + 1,
      text: w,
      upos: isRoot ? 'VERB' : idx < rootIdx ? 'NOUN' : 'NOUN',
      head: isRoot ? 0 : rootIdx + 1,
      deprel: isRoot ? 'root' : idx < rootIdx ? 'nsubj' : 'obj',
      color: isRoot ? '#ff6bd6' : idx < rootIdx ? '#36e2ff' : '#5cff9d',
    }
  })

  return {
    text: q,
    lang: 'Heuristic preview',
    root: rootWord,
    bracket: `[S [NP ${words.slice(0, rootIdx).join(' ') || '…'}] [VP [V ${rootWord}] [NP ${words.slice(rootIdx + 1).join(' ') || '…'}]]]`,
    depSummary: `Estimated ROOT: "${rootWord}" · Dependents attach to root`,
    tokens,
    note: 'Real parsers use neural transition systems (Stanza) or chart parsing (CYK, Benepar) with cross-lingual treebanks.',
  }
}

export function Hero5() {
  const [text, setText] = useState(HERO_PRESETS[0].text)
  const floaters = useMemo(
    () =>
      FLOATERS.map((g, i) => ({
        g,
        left: (i * 31) % 100,
        top: (i * 47) % 100,
        size: 14 + ((i * 7) % 22),
        delay: -((i * 1.5) % 12),
        dur: 11 + ((i * 3) % 8),
      })),
    [],
  )
  const info = analyzeHeroSentence(text)

  return (
    <header className="hero" id="top">
      <div className="floaters" aria-hidden="true">
        {floaters.map((f, i) => (
          <span
            key={i}
            style={{
              left: `${f.left}%`,
              top: `${f.top}%`,
              fontSize: f.size,
              animationDelay: `${f.delay}s`,
              animationDuration: `${f.dur}s`,
            }}
          >
            {f.g}
          </span>
        ))}
      </div>

      <div className="hero-inner">
        <p className="eyebrow">Computational Linguistics · Week 5</p>
        <h1>
          <span className="grad">Syntax</span> <span className="amp">&amp;</span> Parsing Quest
        </h1>
        <p className="lead">
          N-grams and POS tags only see local neighbors. <em>Real human language builds global trees</em>:
          constituents, dependency arcs, structural ambiguities, and crossing non-projective links.
        </p>

        <div className="poke">
          <label htmlFor="syntax-input">🌲 Syntax Scanner — inspect tree brackets &amp; dependency relations:</label>
          <input
            id="syntax-input"
            value={text}
            onChange={(e) => setText(e.target.value)}
            spellCheck="false"
          />
          <div className="btn-row">
            {HERO_PRESETS.map((p) => (
              <button
                key={p.text}
                className={`btn small toggle ${text.toLowerCase() === p.text.toLowerCase() ? 'on' : ''}`}
                onClick={() => setText(p.text)}
              >
                {p.text.length > 28 ? p.text.slice(0, 26) + '…' : p.text}
              </button>
            ))}
          </div>

          <div className="syntax-bracket-preview">
            <span className="bracket-label">🌳 Constituent Bracket:</span>
            <code>{info.bracket}</code>
          </div>

          <div className="pos-row" style={{ marginTop: 12 }}>
            {info.tokens.map((t) => (
              <div key={t.id} className="pos-tok" style={{ '--c': t.color }}>
                <b>{t.text}</b>
                <span className="pos-tag">{t.deprel}</span>
                <small className="pos-feats">
                  {t.head === 0 ? '★ ROOT' : `head: #${t.head}`} ({t.upos})
                </small>
              </div>
            ))}
          </div>

          <div className="morph-meta" style={{ marginTop: 10 }}>
            <span><b>{info.lang}</b></span>
            <span>ROOT: <code>{info.root}</code></span>
            <span>Summary: <em>{info.depSummary}</em></span>
          </div>
          <p className="muted small-note" style={{ marginTop: 8 }}>{info.note}</p>
        </div>

        <a className="cta" href="#briefing">
          Parse the hierarchy ↓
        </a>
      </div>
    </header>
  )
}

const RECAP = [
  ['🔤', 'Characters', 'Code points & bytes (ASCII, UTF-8, Latin-2) turn binary storage into text.'],
  ['✂️', 'Tokens', 'Regexes, lexers & BPE chop text into vocabulary units.'],
  ['🪟', 'N-grams', 'Markov context probabilities score sequences — but are blind to long-range hierarchy.'],
  ['🧬', 'Morphology & POS', 'Stems, affixes, lemmas, and Viterbi HMMs label grammatical categories.'],
  ['🌲', 'Today: Syntax', 'From local tags to global trees: CFGs, Universal Dependencies, Shift-Reduce, and non-projective arcs!'],
]

const TOPICS = [
  'Characters & Encodings',
  'Tokenisation & regex',
  'N-grams & language models',
  'Morphology, Spell & POS',
  'Syntax & parsing',
  'Lexical resources & word senses',
  'Analogy & word embeddings',
  'Neural language models',
]

export function Briefing5() {
  return (
    <Section id="briefing" num="00" emoji="🧭" title="Mission briefing" tagline="From local sequences to hierarchical tree structures.">
      <div className="grid-2">
        <div className="card">
          <h3>Previously on Computational Linguistics…</h3>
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
        <div className="mini">
          <b>1 · Structural Ambiguities</b>
          <span>Why POS tags aren't enough: PP attachment, Groucho Marx jokes, and garden-path traps.</span>
        </div>
        <div className="mini">
          <b>2 · Constituents vs. Dependencies</b>
          <span>Phrase structure (Chomsky CFG) vs. Universal Dependencies (UD) &amp; crossing non-projective arcs.</span>
        </div>
        <div className="mini">
          <b>3 · Shift-Reduce &amp; Shallow Chunking</b>
          <span>Transition-based stack/buffer parsing, O(n³) CYK chart parsing, and fast BIO chunking / NER.</span>
        </div>
      </div>

      <Callout kind="story" title="The Asymmetry of Language: Generation vs. Parsing">
        Why do structural ambiguities exist? Because of the fundamental asymmetry: <em>generating</em> a sentence is easy
        for the speaker because they already hold the intended meaning in mind. But <em>parsing</em> maps a 1D sequence of words
        back into 2D/3D semantic trees where one sentence can generate dozens of valid parses!
        <em>“It sounded good until I actually said it…”</em>
      </Callout>
    </Section>
  )
}
