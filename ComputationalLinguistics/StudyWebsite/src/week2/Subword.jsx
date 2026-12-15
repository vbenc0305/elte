import React, { useEffect, useMemo, useState } from 'react'
import { Section, Callout, Tabs } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { BOW, UNI, UNI_TOTAL, applyMerge, bpeAlphabet, bpeDecode, bpeEncode, bpeInit, bpeStep, bpeWords, topPairs, unigramBest, wordpiece } from '../lib/tok.js'

const COLORS = ['#36e2ff', '#7c5cff', '#ff6bd6', '#ffd23f', '#5cff9d', '#ff9f43']
const CORPUS = 'low low low low low lower lower newest newest newest newest newest newest widest widest widest'

const isMerged = (s) => Array.from(s.replace(BOW, '')).length > 1 || (s.startsWith(BOW) && s.length > 1)

/* ------------------------------------------------------------------ BPE */
function Bpe() {
  const [corpus, setCorpus] = useState(CORPUS)
  const [merges, setMerges] = useState([])
  const [target, setTarget] = useState(20)
  const [enc, setEnc] = useState('lowest')
  const [bytes, setBytes] = useState(false)
  const mission = useMission()

  const base = useMemo(() => bpeInit(bpeWords(corpus)), [corpus])
  const alphabet = useMemo(() => bpeAlphabet(base), [base])
  const cur = useMemo(() => merges.reduce((ws, [a, b]) => ws.map((w) => ({ ...w, syms: applyMerge(w.syms, a, b) })), base), [base, merges])
  const pairs = useMemo(() => topPairs(cur, 7), [cur])
  const vocab = useMemo(() => new Set([...alphabet, ...merges.map(([a, b]) => a + b)]), [alphabet, merges])
  const last = merges.length ? merges[merges.length - 1][0] + merges[merges.length - 1][1] : null

  const step = (k = 1) => {
    let ws = cur
    const add = []
    for (let i = 0; i < k; i++) {
      const s = bpeStep(ws)
      if (!s) break
      ws = s.words
      add.push([s.merge.a, s.merge.b, s.merge.count])
    }
    if (add.length) setMerges((m) => [...m, ...add])
  }
  const trainTo = () => {
    let ws = cur
    const add = []
    const v = new Set(vocab)
    while (v.size < target && add.length < 200) {
      const s = bpeStep(ws)
      if (!s) break
      ws = s.words
      add.push([s.merge.a, s.merge.b, s.merge.count])
      v.add(s.merge.a + s.merge.b)
    }
    if (add.length) setMerges((m) => [...m, ...add])
  }

  const encoded = useMemo(() => bpeEncode(enc, merges, alphabet, bytes), [enc, merges, alphabet, bytes])
  const flat = encoded.flatMap((e) => e.pieces)
  const decoded = bpeDecode(flat)

  useEffect(() => {
    if (merges.length >= 6) mission('w2-bpe-train')
  }, [merges.length, mission])
  useEffect(() => {
    const known = new Set(base.map((w) => w.w))
    const unseen = encoded.some((e) => !known.has(e.word) && e.pieces.some((p) => !p.startsWith('<') && p.replace(BOW, '').length >= 2))
    if (unseen) mission('w2-bpe-oov')
  }, [encoded, base, mission])

  const maxCount = pairs[0]?.count || 1
  return (
    <div className="card">
      <h3>🧬 Byte-Pair Encoding, step by step</h3>
      <p className="muted">
        <b>Train:</b> count all neighbouring pairs, replace the most frequent one with a new symbol, repeat until the vocabulary is the size you want.
        <b> Encode:</b> apply the learned merges in order. <b>Decode:</b> just concatenate. (<code>{BOW}</code> marks a word start, as in sentencePiece.)
      </p>
      <div className="btn-row">
        <button className="btn primary" onClick={() => step(1)}>▶ Merge once</button>
        <button className="btn" onClick={() => step(5)}>⏩ +5</button>
        <button className="btn" onClick={() => setMerges([])}>↺ Reset</button>
        <label className="sel inline">target vocabulary: <b>{target}</b>
          <input type="range" min={alphabet.size} max={alphabet.size + 30} value={Math.max(target, alphabet.size)} onChange={(e) => setTarget(+e.target.value)} />
        </label>
        <button className="btn" onClick={trainTo}>🏋️ Train to {Math.max(target, alphabet.size)}</button>
      </div>

      <div className="grid-2">
        <div>
          <h4>Corpus segmentation</h4>
          <div className="bpe-words">
            {cur.map((w) => (
              <div key={w.w} className="bpe-word">
                <span className="bpe-n">×{w.n}</span>
                <div className="tk-row">
                  {w.syms.map((s, i) => (
                    <span key={i} className={`tk sub ${isMerged(s) ? 'merged' : ''} ${s === last ? 'fresh' : ''}`} style={{ '--c': COLORS[i % COLORS.length] }}>{s}</span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
        <div>
          <h4>Most frequent pairs {merges.length === 0 && <small>(next merge in green)</small>}</h4>
          <div className="bars">
            {pairs.map((p, i) => (
              <div key={p.a + p.b} className="pair-bar">
                <code>{p.a} + {p.b}</code>
                <div className="bar"><div style={{ width: `${(p.count / maxCount) * 100}%`, background: i === 0 ? 'linear-gradient(90deg,#5cff9d,#36e2ff)' : 'linear-gradient(90deg,#7c5cff,#ff6bd6)' }} /></div>
                <b>{p.count}</b>
              </div>
            ))}
            {!pairs.length && <p className="muted">Nothing left to merge: every word is a single symbol.</p>}
          </div>
          <h4>Vocabulary: {vocab.size} symbols · {merges.length} merges</h4>
          <div className="chips">
            {merges.map(([a, b, c], i) => <span key={i} className="chip" title={`merged ${c} times`}>{i + 1}. {a}+{b}</span>)}
            {!merges.length && <span className="muted">Only characters so far: {[...alphabet].join(' ')}</span>}
          </div>
        </div>
      </div>

      <h4>Encode anything</h4>
      <input className="wide" value={enc} onChange={(e) => setEnc(e.target.value)} spellCheck="false" aria-label="Text to encode with the learned BPE" />
      <div className="tok-card">
        {encoded.map((e) => (
          <div key={e.word + e.pieces.join('')} className="enc-row">
            <span className="enc-word">{e.word}</span>
            <div className="tk-row">
              {e.pieces.map((p, i) => (
                <span key={i} className={`tk sub ${p === '<unk>' ? 'bad' : p.startsWith('<0x') ? 'byte' : isMerged(p) ? 'merged' : ''}`} style={{ '--c': COLORS[i % COLORS.length] }}>{p}</span>
              ))}
            </div>
          </div>
        ))}
        <small className="muted">decode → “{decoded}” {decoded === enc.toLowerCase().trim() ? '✅ lossless' : '⚠ information lost'}</small>
      </div>
      <label className="check"><input type="checkbox" checked={bytes} onChange={(e) => setBytes(e.target.checked)} /> byte fallback: unknown characters become UTF-8 bytes instead of <code>&lt;unk&gt;</code> (try “ő” or “日本”)</label>
      <details className="details">
        <summary>✏️ Change the training corpus</summary>
        <textarea className="area" rows={3} value={corpus} onChange={(e) => { setCorpus(e.target.value); setMerges([]) }} spellCheck="false" />
      </details>
      <p className="mission-hint">🎯 Missions: learn 6 merges ({Math.min(merges.length, 6)}/6) · encode a word that is not in the corpus (try “lowest”).</p>
      <Callout kind="warn" title="Limits of BPE">
        Works on words without context (so we mark word starts) · it is <b>greedy</b>: it joins two frequent elements instead of a frequent with an infrequent one ·
        no global state tracker, so no optimal compression. Fun fact: BPE originally ran on <b>bytes</b>; today's tokenisers do too — which is how mojibake and emoji stay encodable.
      </Callout>
    </div>
  )
}

/* ------------------------------------------------------------------ WordPiece vs Unigram */
const WORDS = ['unbelievable', 'playing', 'tokenization', 'unhappiness', 'házakban', 'quiz']
const strip = (p) => p.replace(/^##/, '')

function Showdown() {
  const [word, setWord] = useState('unbelievable')
  const mission = useMission()
  const w = word.toLowerCase().trim()
  const wp = useMemo(() => (w ? wordpiece(w) : []), [w])
  const uni = useMemo(() => (w ? unigramBest(w, 4) : []), [w])
  const uniPieces = uni[0]?.pieces || ['[UNK]']
  const differ = w && wp.map(strip).join('|') !== uniPieces.join('|') && wp[0] !== '[UNK]'
  useEffect(() => {
    if (differ) mission('w2-unigram')
  }, [differ, mission])
  const best = uni[0]?.score
  return (
    <div className="card">
      <h3>🕸️ WordPiece vs. Unigram LM (SentencePiece)</h3>
      <p className="muted">
        Same toy vocabulary, two encoders. <b>WordPiece</b> takes the longest match from the start of the word, then continues (<code>##</code> = continuation); if the rest cannot be matched
        the whole word becomes <code>[UNK]</code>. <b>Unigram</b> builds a segmentation lattice and picks the <i>most probable</i> path.
      </p>
      <div className="presets">
        {WORDS.map((x) => <button key={x} className={`preset ${w === x ? 'on' : ''}`} onClick={() => setWord(x)}>{x}</button>)}
      </div>
      <input className="wide" value={word} onChange={(e) => setWord(e.target.value)} spellCheck="false" aria-label="Word to segment" />
      <div className="grid-2">
        <div className="tok-card">
          <div className="tok-head"><b>WordPiece (greedy)</b></div>
          <div className="tk-row">{wp.map((p, i) => <span key={i} className={`tk sub ${p === '[UNK]' ? 'bad' : ''}`} style={{ '--c': COLORS[i % COLORS.length] }}>{p}</span>)}</div>
          <small className="muted">Longest match first, never reconsidered.</small>
        </div>
        <div className="tok-card">
          <div className="tok-head"><b>Unigram (best path)</b></div>
          {uni.length ? (
            <div className="uni-list">
              {uni.map((s, k) => (
                <div key={k} className={`uni-row ${k === 0 ? 'top' : ''}`}>
                  <div className="tk-row">{s.pieces.map((p, i) => <span key={i} className="tk sub" style={{ '--c': COLORS[(i + k) % COLORS.length] }}>{p}</span>)}</div>
                  <div className="bar"><div style={{ width: `${Math.max(6, 100 + (s.score - best) * 12)}%` }} /></div>
                  <small>log P = {s.score.toFixed(2)}</small>
                </div>
              ))}
            </div>
          ) : (
            <div className="tk-row"><span className="tk sub bad">[UNK]</span></div>
          )}
          <small className="muted">Probabilities come from piece counts / {UNI_TOTAL}.</small>
        </div>
      </div>
      <div className={`fix ${differ ? 'bad' : 'good'}`}>
        {w === '' ? 'Type a word.' : wp[0] === '[UNK]' ? '❓ A letter is missing from the vocabulary (no q, z, x, j) — both fail. Real tokenisers use byte fallback or character coverage to avoid this.' : differ ? '⚡ Different answers! Greedy matching commits to the longest piece it sees first (even a rare one, like “unbeliev”); the lattice compares whole paths and keeps the most probable one.' : '🤝 Both agree here — and the pieces look like morphemes.'}
      </div>
      <details className="details">
        <summary>📖 Toy vocabulary ({Object.keys(UNI).length} pieces)</summary>
        <div className="chips">{Object.entries(UNI).map(([p, c]) => <span key={p} className="chip">{p} <small>{c}</small></span>)}</div>
      </details>
      <p className="mission-hint">🎯 Mission: find a word where WordPiece and Unigram disagree.</p>
    </div>
  )
}

/* ------------------------------------------------------------------ algorithm cards */
const ALGOS = [
  {
    id: 'bpe', emoji: '🧬', label: 'BPE',
    rows: [['Train', 'Count all bigrams, replace the most frequent with a new symbol; repeat until the vocabulary is small enough — that is the key.'], ['Encode', 'Take the longest vocabulary element, merge all matches, iterate; the remainder stays separated.'], ['Decode', 'Concatenate the separated elements to words.'], ['Issues', 'Works on context-free words (mark word start/end) · greedy · no optimal compression · inflection suffers.'], ['Fun fact', 'Originally on the byte level, not the character level.']],
  },
  {
    id: 'wp', emoji: '📐', label: 'WordPiece',
    rows: [['Train', 'Instead of compression, fit the corpus statistically: iteratively add the subword with maximum mutual association; it “explains” the corpus better.'], ['Encode', 'Longest match from the start of the token, then continue; no match → UNK.'], ['Decode', 'Concatenate the separated elements to words.'], ['Issues', 'Still greedy · splits rare and unknown words unnecessarily · poor for morphologically rich languages · if suffixes are marked, the first piece (a stem?) is ambiguous.'], ['Fun fact', 'Swapping frequencies for “math” usually improves performance — but solves nothing fundamental.']],
  },
  {
    id: 'sp', emoji: '🌊', label: 'SentencePiece',
    rows: [['Train', 'Start from a large candidate vocabulary (random initialisation) and iteratively recompute probabilities and prune it to “statistically explain the corpus”. BPE and Unigram LM variants.'], ['Encode', 'Build the segmentation lattice → find the best path → tokens. No pre-tokenisation: text is a stream (Chinese, Japanese without spaces).'], ['Decode', 'Just concatenate the subwords.'], ['Issues', 'Complex, computationally intensive, random initialisation · pushes a lot of problems to the language model (try ↔ tri+ed).'], ['Fun fact', 'It intentionally separates tokenisation from language modelling.']],
  },
]

function Algos() {
  const [a, setA] = useState('bpe')
  const cur = ALGOS.find((x) => x.id === a)
  return (
    <div className="card">
      <h3>📋 Three subword algorithms side by side</h3>
      <Tabs tabs={ALGOS.map(({ id, emoji, label }) => ({ id, emoji, label }))} active={a} onChange={setA} />
      <div className="algo tab-body" key={a}>
        {cur.rows.map(([k, v]) => (
          <div key={k} className="algo-row"><b>{k}</b><span>{v}</span></div>
        ))}
      </div>
    </div>
  )
}

/* ------------------------------------------------------------------ final showdown */
const CONTENDERS = ['Regex lexer', 'NLTK tokenizers', 'SentencePiece']
const DUELS = [
  { q: 'Which handles unknown words best?', a: 2, why: 'Subwords (down to characters or bytes) can encode almost anything; a regex lexer only knows its rules, NLTK only its learned abbreviations.' },
  { q: 'Which is the easiest to debug, control and maintain?', a: 0, why: 'An ordered list of readable rules: you can see exactly which rule fired and fix it. Statistical models are opaque.' },
  { q: 'Which is language independent?', a: 2, why: 'SentencePiece treats text as a stream — no whitespace, no language-specific rules. Regex rules and Punkt abbreviations are language specific.' },
]

function Duel() {
  const [got, setGot] = useState({})
  const [wrong, setWrong] = useState({})
  const mission = useMission()
  useEffect(() => {
    if (Object.keys(got).length === DUELS.length) mission('w2-showdown')
  }, [got, mission])
  return (
    <div className="card">
      <h3>🥊 Final showdown</h3>
      <p className="muted">The three questions that close lab2.py. Pick a contender.</p>
      {DUELS.map((d, i) => (
        <div key={d.q} className="duel">
          <b>{d.q}</b>
          <div className="btn-row">
            {CONTENDERS.map((c, k) => (
              <button
                key={c}
                disabled={got[i] !== undefined}
                className={`btn ${got[i] !== undefined && k === d.a ? 'primary' : ''} ${wrong[`${i}-${k}`] ? 'wrong-btn' : ''}`}
                onClick={() => (k === d.a ? setGot({ ...got, [i]: true }) : setWrong({ ...wrong, [`${i}-${k}`]: true }))}
              >
                {c}
              </button>
            ))}
          </div>
          {got[i] && <div className="fix good">✅ {d.why}</div>}
        </div>
      ))}
    </div>
  )
}

export function SubwordLab() {
  return (
    <Section id="subword" num="05" emoji="🧩" title="Subword tokenisation" tagline="Reverse the task: instead of segmenting, merge — a data-driven, language-agnostic compression of the corpus.">
      <Callout kind="tip" title="Core ideas">
        Large language models handle many languages at once, so they are huge. Linguists usually work with one language at a time. What happens if we use data-driven tools to
        align linguistic theory with corpus statistics? The vocabulary size and out-of-vocabulary words are what matter.
      </Callout>
      <Bpe />
      <Showdown />
      <Algos />
      <Duel />
      <Callout kind="fun" title="Quo vadis, linguistics?">
        Subword tokenisation intentionally contradicts traditional morphology and human intuition: it separates statistical segmentation from the grouping of irregular forms,
        and moves ever further from linguistics. Next week we turn back to simple, old-fashioned language modelling with linguistic motivation.
      </Callout>
    </Section>
  )
}
