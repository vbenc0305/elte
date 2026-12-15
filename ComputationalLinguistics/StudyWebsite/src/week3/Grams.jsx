import React, { useEffect, useMemo, useState } from 'react'
import { Section, Callout, Tabs } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { cosine, countBy, ngrams, topOf, words, rngFrom } from '../lib/ngram.js'
import { newsCorpus } from '../lib/corpora.js'

const PALETTE = ['#36e2ff', '#7c5cff', '#ff6bd6', '#ffd23f', '#5cff9d', '#ff9f43']
const MONSTER = 'elkáposztástalaníthatatlanságosságaitokért'

const PRESETS = [
  ['🐲 Hungarian monster', MONSTER, 'char', 3],
  ['🎭 Hamlet', 'to be or not to be that is the question', 'word', 2],
  ['🍌 Banana bandana', 'banana bandana', 'char', 2],
  ['🔁 Repeats', 'the cat and the dog and the bird and the fish', 'word', 2],
]

const show = (g, mode) => (mode === 'word' ? g.join(' ') : g.join('').replace(/ /g, '␣'))

/* ------------------------------------------------------------------ explorer */
function Explorer() {
  const [text, setText] = useState(MONSTER)
  const [n, setN] = useState(3)
  const [mode, setMode] = useState('char')
  const mission = useMission()

  const units = mode === 'word' ? words(text) : Array.from(text.trim())
  const grams = ngrams(units, n)
  const keys = grams.map((g) => show(g, mode))
  const freq = countBy(keys)
  const order = [...freq.keys()]
  const top = topOf(freq, 6)

  useEffect(() => {
    if (mode === 'char' && n === 3 && text.toLowerCase().includes(MONSTER)) mission('w3-char3')
  }, [mode, n, text, mission])

  return (
    <div className="card">
      <h3>🪟 N-gram explorer — characters or words, you choose</h3>
      <p className="muted">
        An <b>n-gram</b> is a contiguous sequence of n elements. The lecture never said what the element is — so slide the window over
        characters, words, anything. Same colour = same n-gram. (Mission: cut the Hungarian monster word into <b>character trigrams</b>.)
      </p>
      <div className="presets">
        {PRESETS.map(([label, t, m, k]) => (
          <button key={label} className="preset" onClick={() => { setText(t); setMode(m); setN(k) }}>{label}</button>
        ))}
      </div>
      <input className="wide" value={text} onChange={(e) => setText(e.target.value)} spellCheck="false" aria-label="text to cut into n-grams" />
      <div className="case-controls">
        <label className="sel inline">
          <span>n = {n}</span>
          <input type="range" min="1" max="6" value={n} onChange={(e) => setN(+e.target.value)} />
        </label>
        <Tabs
          tabs={[{ id: 'char', emoji: '🔤', label: 'characters' }, { id: 'word', emoji: '📖', label: 'words' }]}
          active={mode}
          onChange={setMode}
        />
      </div>
      <div className="tk-row gram-row">
        {keys.slice(0, 80).map((k, i) => (
          <span key={i} className="tk" style={{ '--c': PALETTE[order.indexOf(k) % PALETTE.length] }}>{k}</span>
        ))}
        {keys.length > 80 && <span className="muted">… +{keys.length - 80}</span>}
      </div>
      <div className="stats">
        <div className="stat"><b>{units.length}</b><span>units</span><small>{mode === 'word' ? 'words' : 'characters'}</small></div>
        <div className="stat"><b>{grams.length}</b><span>{n}-grams</span><small>k − n + 1</small></div>
        <div className="stat"><b>{freq.size}</b><span>distinct</span><small>types</small></div>
        <div className="stat"><b>{grams.length ? Math.round((1 - freq.size / grams.length) * 100) : 0}%</b><span>repeats</span><small>1 − types / tokens</small></div>
      </div>
      {top.length > 0 && top[0][1] > 1 && (
        <div className="bars">
          {top.filter(([, c]) => c > 1).map(([k, c]) => (
            <div key={k} className="bar-row gram-bar">
              <b className="mono-in">{k}</b>
              <div className="bar"><div style={{ width: `${(c / top[0][1]) * 100}%`, background: PALETTE[order.indexOf(k) % PALETTE.length] }} /></div>
              <span>×{c}</span>
            </div>
          ))}
        </div>
      )}
      <Callout kind="tip" title="Why characters? Why words?">
        Character n-grams are language-agnostic and robust to typos and morphology (think <code>kte, ter</code> inside a Hungarian monster) — the base of
        language ID. Word n-grams capture phrases and local syntax — the base of language models and collocations. Lengths can also be mixed.
      </Callout>
    </div>
  )
}

/* ------------------------------------------------------------------ counting game */
const POOL = ['the', 'cat', 'sat', 'on', 'a', 'warm', 'mat', 'and', 'purred', 'loudly', 'all', 'night', 'long']

function CountGame() {
  const [round, setRound] = useState(0)
  const [guess, setGuess] = useState('')
  const [result, setResult] = useState(null)
  const [streak, setStreak] = useState(0)
  const mission = useMission()

  const q = useMemo(() => {
    const r = rngFrom(round * 7919 + 13)
    const k = 5 + Math.floor(r() * 8)
    const n = 2 + Math.floor(r() * 3)
    return { k, n, toks: POOL.slice(0, k) }
  }, [round])
  const answer = q.k - q.n + 1

  const check = (e) => {
    e.preventDefault()
    if (result || guess === '') return
    const ok = +guess === answer
    setResult(ok ? 'good' : 'bad')
    const s = ok ? streak + 1 : 0
    setStreak(s)
    if (s >= 3) mission('w3-count')
  }
  const next = () => {
    setRound(round + 1)
    setGuess('')
    setResult(null)
  }

  return (
    <div className="card">
      <h3>🧮 How many n-grams hide in a sequence?</h3>
      <p className="muted">A sequence of <b>k</b> tokens contains how many <b>n</b>-grams? Get three right in a row. 🔥 {Math.min(streak, 3)}/3</p>
      <div className="tk-row">
        {q.toks.map((t, i) => (
          <span key={i} className="tk" style={{ '--c': PALETTE[i % PALETTE.length] }}>{t}</span>
        ))}
      </div>
      <form className="count-form" onSubmit={check}>
        <span>k = <b>{q.k}</b>, n = <b>{q.n}</b> → number of {q.n}-grams?</span>
        <input className="num-in" type="number" min="0" value={guess} onChange={(e) => setGuess(e.target.value)} disabled={!!result} aria-label="number of n-grams" />
        {!result && <button className="btn primary" type="submit">Check</button>}
      </form>
      {result && (
        <div className={`fix ${result}`}>
          {result === 'good' ? '✅ Yes!' : `❌ It is ${answer}.`} The window slides over k − n + 1 = {q.k} − {q.n} + 1 = <b>{answer}</b> positions.
          <div className="tk-row" style={{ flexBasis: '100%' }}>
            {ngrams(q.toks, q.n).map((g, i) => (
              <span key={i} className="tk" style={{ '--c': PALETTE[i % PALETTE.length] }}>{g.join(' ')}</span>
            ))}
          </div>
          <button className="btn primary small" onClick={next}>Next →</button>
        </div>
      )}
      <p className="muted small-note">The language models later today pad every sentence with <code>&lt;s&gt;</code> and <code>&lt;/s&gt;</code>, which adds a few extra windows per sentence.</p>
    </div>
  )
}

/* ------------------------------------------------------------------ company a word keeps */
const COMPANY_WORDS = ['budget', 'bridge', 'plan', 'storm', 'factory', 'said', 'announced', 'warned', 'big', 'small', 'old', 'bright']
const PAIRS = [['budget', 'bridge'], ['said', 'announced'], ['big', 'small'], ['budget', 'warned'], ['plan', 'bright']]

function Company() {
  const toks = useMemo(() => words(newsCorpus(900, 5)), [])
  const env = useMemo(() => {
    const m = new Map(COMPANY_WORDS.map((w) => [w, new Map()]))
    toks.forEach((t, i) => {
      const c = m.get(t)
      if (!c) return
      if (i > 0) c.set(`◀ ${toks[i - 1]}`, (c.get(`◀ ${toks[i - 1]}`) || 0) + 1)
      if (i + 1 < toks.length) c.set(`${toks[i + 1]} ▶`, (c.get(`${toks[i + 1]} ▶`) || 0) + 1)
    })
    return m
  }, [toks])
  const [a, setA] = useState('budget')
  const [b, setB] = useState('bridge')
  const [seen, setSeen] = useState(() => new Set())
  const mission = useMission()
  const sim = cosine(env.get(a), env.get(b))
  const key = [a, b].sort().join('|')

  useEffect(() => {
    if (a !== b && !seen.has(key)) setSeen(new Set(seen).add(key))
  }, [key, a, b, seen])
  useEffect(() => {
    if (seen.size >= 3) mission('w3-company')
  }, [seen, mission])

  const chips = (w, other) =>
    topOf(env.get(w), 8).map(([k, c]) => (
      <span key={k} className={`chip ${env.get(other).has(k) ? 'shared' : ''}`}>{k}<small>{c}</small></span>
    ))

  return (
    <div className="card">
      <h3>🤝 “You shall know a word by the company it keeps”</h3>
      <p className="muted">
        Harris (1954) and Firth (1957): words that share <b>environments</b> have similar meanings. Pick two words from a (synthetic) news corpus and
        compare their left/right neighbours — shared neighbours glow. This is the seed of word vectors, later this semester. ({Math.min(seen.size, 3)}/3 pairs)
      </p>
      <div className="presets">
        {PAIRS.map(([x, y]) => (
          <button key={x + y} className={`preset ${a === x && b === y ? 'on' : seen.has([x, y].sort().join('|')) ? 'seen' : ''}`} onClick={() => { setA(x); setB(y) }}>{x} ⇄ {y}</button>
        ))}
      </div>
      <div className="duo">
        <label className="sel">word A<select value={a} onChange={(e) => setA(e.target.value)}>{COMPANY_WORDS.map((w) => <option key={w}>{w}</option>)}</select></label>
        <label className="sel">word B<select value={b} onChange={(e) => setB(e.target.value)}>{COMPANY_WORDS.map((w) => <option key={w}>{w}</option>)}</select></label>
      </div>
      <div className="duo env-duo">
        <div><b>{a}</b><div className="chips">{chips(a, b)}</div></div>
        <div><b>{b}</b><div className="chips">{chips(b, a)}</div></div>
      </div>
      <div className="sim">
        <div className="bar"><div style={{ width: `${sim * 100}%`, background: 'linear-gradient(90deg,var(--cyan),var(--pink))' }} /></div>
        <b>{(sim * 100).toFixed(0)}%</b>
        <span className="muted">cosine of neighbour counts — {sim > 0.6 ? 'same company, same kind of word' : sim > 0.25 ? 'some overlap' : 'different worlds'}</span>
      </div>
    </div>
  )
}

export function Grams() {
  return (
    <Section id="grams" num="01" emoji="🪟" title="What is an n-gram?" tagline="Unit-agnostic, overlapping windows — and the oldest idea in distributional linguistics.">
      <div className="grid-3">
        <div className="mini"><b>Any unit</b><span>Characters, syllables, morphemes, words, phrases — the sky is the limit.</span></div>
        <div className="mini"><b>Overlap &amp; mix</b><span>N-grams overlap, and n-grams of different lengths can be combined.</span></div>
        <div className="mini"><b>Weighted</b><span>Count them in a corpus; refine the weights by smoothing (later today).</span></div>
      </div>
      <Explorer />
      <CountGame />
      <Company />
    </Section>
  )
}
