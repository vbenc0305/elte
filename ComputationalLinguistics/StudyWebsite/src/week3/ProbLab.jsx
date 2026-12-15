import React, { useEffect, useMemo, useState } from 'react'
import { Section, Callout, Tabs } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { bigramEstimators, buildLM, scoreSentence, sentences, words } from '../lib/ngram.js'
import { MINI_CORPUS, SF_CORPUS } from '../lib/corpora.js'
import { ARPA_COUNTS } from '../lib/arpaData.js'

function Sci({ x }) {
  if (x < 1e6) return <>{Math.round(x).toLocaleString('en-US')}</>
  const e = Math.floor(Math.log10(x))
  return <>{(x / 10 ** e).toFixed(2)} × 10<sup>{e}</sup></>
}

const fmtP = (p) => (p === 0 ? '0' : p >= 0.01 ? p.toFixed(3) : p.toExponential(2))

/* ------------------------------------------------------------------ chain rule + sentence probability */
const SENTENCES = ['the cat sat on the mat', 'the cat sat on the fish', 'the dog saw the cat', 'a mouse ate cheese', 'the fish ate the dog']
const ORDERS = [{ id: 1, emoji: '1️⃣', label: 'unigram' }, { id: 2, emoji: '2️⃣', label: 'bigram' }, { id: 3, emoji: '3️⃣', label: 'trigram' }]
const METHOD_TABS = [{ id: 'mle', emoji: '🎯', label: 'MLE' }, { id: 'add1', emoji: '➕', label: 'Add-one' }, { id: 'kn', emoji: '🧠', label: 'Kneser–Ney' }]

function SentenceLab() {
  const [corpus, setCorpus] = useState(MINI_CORPUS)
  const [sent, setSent] = useState(SENTENCES[0])
  const [n, setN] = useState(2)
  const [method, setMethod] = useState('mle')
  const [zeros, setZeros] = useState(() => new Set())
  const mission = useMission()

  const lm = useMemo(() => buildLM(sentences(corpus), n), [corpus, n])
  const ws = words(sent)
  const res = useMemo(() => (ws.length ? scoreSentence(lm, ws, method) : null), [lm, sent, method])
  const key = `${n}|${ws.join(' ')}`
  const dead = res && (res.zero || res.undef)

  useEffect(() => {
    if (method === 'mle' && dead && !zeros.has(key)) {
      setZeros(new Set(zeros).add(key))
      mission('w3-zero')
    }
  }, [method, dead, key, zeros, mission])
  useEffect(() => {
    if (method !== 'mle' && res && res.p > 0 && zeros.has(key)) mission('w3-rescue')
  }, [method, res, key, zeros, mission])

  const formula = (r) => {
    if (r.kind === 'undef') return '0 / 0 (context never seen)'
    if (method === 'add1') return `(${r.c} + 1) / (${r.tot} + ${lm.V + 1})`
    if (method === 'kn') return `${r.c} / ${r.tot} + back-off mass × lower order`
    return `${r.c} / ${r.tot}`
  }

  return (
    <div className="card">
      <h3>⛓️ Chain rule → Markov principle → counting</h3>
      <div className="formula">
        <div>P(w₁ … w<sub>T</sub>) = ∏<sub>i</sub> P(w<sub>i</sub> | w₁ … w<sub>i−1</sub>) <span className="muted">(chain rule — exact, but histories never repeat)</span></div>
        <div>≈ ∏<sub>i</sub> P(w<sub>i</sub> | w<sub>i−2</sub>, w<sub>i−1</sub>) <span className="muted">(Markov principle: keep only the last few words)</span></div>
        <div>P(w<sub>i</sub> | w<sub>i−2</sub>, w<sub>i−1</sub>) = <span className="frac"><i>count(w<sub>i−2</sub>, w<sub>i−1</sub>, w<sub>i</sub>)</i><i>count(w<sub>i−2</sub>, w<sub>i−1</sub>)</i></span> <span className="muted">(maximum likelihood)</span></div>
      </div>
      <p className="muted">
        Below is a ten-sentence toy corpus. Pick a sentence, a model order and an estimator, and see every factor of the product. Mission: find a sentence the
        raw-count model calls <b>impossible</b> — then <b>rescue</b> it with smoothing.
      </p>
      <details className="details">
        <summary>✏️ Edit the training corpus (one sentence per line)</summary>
        <textarea className="area" rows={6} value={corpus} onChange={(e) => setCorpus(e.target.value)} spellCheck="false" />
      </details>
      <div className="presets">
        {SENTENCES.map((s) => (
          <button key={s} className={`preset ${sent === s ? 'on' : ''}`} onClick={() => setSent(s)}>{s}</button>
        ))}
      </div>
      <input className="wide" value={sent} onChange={(e) => setSent(e.target.value)} spellCheck="false" aria-label="sentence to score" />
      <div className="duo">
        <div><span className="field-label">model order</span><Tabs tabs={ORDERS} active={n} onChange={setN} /></div>
        <div><span className="field-label">estimator</span><Tabs tabs={METHOD_TABS} active={method} onChange={setMethod} /></div>
      </div>

      {res && (
        <>
          <div className="table-wrap">
            <table className="hall prob-table">
              <thead><tr><th>word</th><th>context</th><th>estimate</th><th>P(w | context)</th></tr></thead>
              <tbody>
                {res.rows.map((r, i) => (
                  <tr key={i} className={r.kind === 'ok' ? '' : 'bad-row'}>
                    <td className="ch">{r.w}</td>
                    <td><code>{r.h.length ? r.h.join(' ') : '∅'}</code></td>
                    <td><code>{formula(r)}</code></td>
                    <td><b className={r.kind === 'ok' ? 'cyan' : 'redt'}>{r.kind === 'undef' ? 'undefined' : fmtP(r.p)}</b></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className={`fix ${dead ? 'bad' : 'good'}`}>
            {dead ? (
              <span>☠️ <b>P(sentence) = 0</b> — a single unseen n-gram (or a 0/0 context) zeroes the whole product. Try <b>Add-one</b> or <b>Kneser–Ney</b>!</span>
            ) : (
              <span>
                <b>P = {res.p.toExponential(2)}</b> · log₁₀ P = {res.log10.toFixed(2)} · perplexity = 10<sup>−log₁₀P / {res.N}</sup> = <b>{res.ppl.toFixed(2)}</b>
                <span className="muted"> (the average branching factor the model feels)</span>
              </span>
            )}
          </div>
        </>
      )}
      <div className="stats">
        <div className="stat"><b>{lm.sentences}</b><span>sentences</span></div>
        <div className="stat"><b>{lm.N}</b><span>tokens</span><small>incl. &lt;/s&gt;</small></div>
        <div className="stat"><b>{lm.V}</b><span>vocabulary</span><small>types</small></div>
        <div className="stat"><b>{lm.grams.size}</b><span>distinct {n}-grams</span></div>
      </div>
      <Callout kind="warn" title="Implementation details that bite">
        Multiplying many small probabilities underflows — real systems add <b>logarithms</b> instead (KenLM stores log₁₀). “What happens when the denominator is zero?” — actually
        0/0, as in the <code>undefined</code> rows: the model has no opinion at all about an unseen context. That is why we need <b>smoothing</b>.
      </Callout>
    </div>
  )
}

/* ------------------------------------------------------------------ smoothing lab */
const SF_CTXS = ['his', 'in', 'my', 'san', 'zebra']
const METHOD_COLS = [
  ['mle', 'MLE', 'var(--cyan)'],
  ['add1', 'Add-one', 'var(--yellow)'],
  ['jm', 'Interp. w/ unigram', 'var(--violet)'],
  ['kn', 'Kneser–Ney', 'var(--pink)'],
]

function SmoothLab() {
  const lm = useMemo(() => buildLM(sentences(SF_CORPUS), 2), [])
  const [h, setH] = useState('his')
  const [bet, setBet] = useState(null)
  const mission = useMission()

  const rows = useMemo(() => {
    const all = [...lm.uni.keys()].map((w) => ({ w, ...bigramEstimators(lm, h, w) }))
    const spot = new Set(['glasses', 'francisco'])
    const top = [...all].sort((a, b) => b.kn - a.kn).filter((r) => !spot.has(r.w)).slice(0, 4)
    const shown = [...all.filter((r) => spot.has(r.w)), ...top].sort((a, b) => b.kn - a.kn)
    const seen = all.filter((r) => r.c > 0)
    const unseenMass = Object.fromEntries(METHOD_COLS.map(([m]) => [m, Math.max(0, 1 - seen.reduce((a, r) => a + r[m], 0))]))
    return { shown, unseenMass, seenCount: seen.length, max: Math.max(...shown.flatMap((r) => METHOD_COLS.map(([m]) => r[m])), 1e-9) }
  }, [lm, h])

  const gl = rows.shown.find((r) => r.w === 'glasses')
  const fr = rows.shown.find((r) => r.w === 'francisco')
  const bothUnseen = gl.c === 0 && fr.c === 0
  const ctxKnown = lm.ctx.has(h)

  const pick = (w) => {
    setBet(w)
    if (bothUnseen) mission('w3-sf')
  }

  return (
    <div className="card">
      <h3>🌉 Smoothing lab — the San Francisco problem</h3>
      <p className="muted">
        In this little corpus <b>francisco</b> is frequent ({fr.uni}×) but <i>only ever follows “san”</i>; <b>glasses</b> is a bit rarer ({gl.uni}×) but follows lots of different words.
        Pick a context word and see how four estimators spread their probability. Note the <b>💸 mass for unseen words</b> row: smoothing must take it from somewhere.
      </p>
      <div className="presets">
        {SF_CTXS.map((c) => (
          <button key={c} className={`preset ${h === c ? 'on' : ''}`} onClick={() => { setH(c); setBet(null) }}>after “{c}”</button>
        ))}
      </div>
      {!ctxKnown && <p className="mission-hint">🕳️ “{h}” never appears in the corpus: MLE is 0/0 (undefined, shown as 0), and everything else backs off.</p>}
      <div className="smooth-grid">
        <div className="sg-head">
          <span>next word</span>
          {METHOD_COLS.map(([m, l, c]) => <span key={m} style={{ color: c }}>{l}</span>)}
        </div>
        {rows.shown.map((r) => (
          <div key={r.w} className={`sg-row ${r.w === 'glasses' || r.w === 'francisco' ? 'spot' : ''}`}>
            <span className="sg-word"><b>{r.w}</b><small>bigram {r.c} · unigram {r.uni} · continuation {r.cont}</small></span>
            {METHOD_COLS.map(([m, , c]) => (
              <span key={m} className="sg-cell">
                <span className="bar"><span style={{ width: `${(r[m] / rows.max) * 100}%`, background: c }} /></span>
                <em>{fmtP(r[m])}</em>
              </span>
            ))}
          </div>
        ))}
        <div className="sg-row mass">
          <span className="sg-word"><b>💸 mass for unseen words</b><small>{lm.V - rows.seenCount} of {lm.V} types never follow “{h}”</small></span>
          {METHOD_COLS.map(([m]) => <span key={m} className="sg-cell"><em>{m === 'mle' && !ctxKnown ? '0/0' : `${(rows.unseenMass[m] * 100).toFixed(1)}%`}</em></span>)}
        </div>
      </div>

      <div className="bet">
        <p><b>🎲 Your bet:</b> after “{h}”, which word is more plausible — <b>glasses</b> or <b>francisco</b>?</p>
        <div className="btn-row">
          <button className={`btn ${bet === 'glasses' ? 'primary' : ''}`} onClick={() => pick('glasses')}>glasses</button>
          <button className={`btn ${bet === 'francisco' ? 'primary' : ''}`} onClick={() => pick('francisco')}>francisco</button>
        </div>
        {bet && (
          <div className={`fix ${bet === 'glasses' ? 'good' : 'bad'}`}>
            {bet === 'glasses' ? '✅ Kneser–Ney agrees. ' : '❌ Raw unigram frequency would agree with you — but not Kneser–Ney. '}
            <span>
              Interpolating with the <i>unigram count</i> favours francisco ({fr.uni}× vs {gl.uni}×). Kneser–Ney uses the <b>continuation count</b> — in how many different contexts did we see
              the word? glasses: {gl.cont}, francisco: {fr.cont}. A word that only lives in one bigram should not get much back-off mass.
            </span>
          </div>
        )}
      </div>
      <Callout kind="tip" title="What the lecture says">
        State-of-the-art: <b>modified Kneser–Ney</b> — adaptive discounting (different discounts for n = 1, 2, ≥3 counts) plus <b>back-off</b>: weighted lower-order n-grams when
        needed. Chen &amp; Goodman (1999) is the classic survey. KenLM implements it.
      </Callout>
    </div>
  )
}

/* ------------------------------------------------------------------ sparsity on real data */
const V_REAL = ARPA_COUNTS[1]
const TOKENS_REAL = 1.16e6

function Sparsity() {
  const [k, setK] = useState(2)
  const mission = useMission()
  useEffect(() => {
    if (k >= 3) mission('w3-sparse')
  }, [k, mission])
  const possible = V_REAL ** k
  const observed = ARPA_COUNTS[k] ?? null
  const bound = observed ?? TOKENS_REAL
  const scale = (x) => Math.max(1.5, (Math.log10(x) / 24) * 100)

  return (
    <div className="card">
      <h3>🕳️ The weakness: sparseness (real numbers from <code>corpus.arpa</code>)</h3>
      <p className="muted">
        The 3-gram KenLM model of the lab was trained on the Brown corpus (≈ 1.16 M running tokens, vocabulary {V_REAL.toLocaleString('en-US')}). How much of the space of
        possible n-grams did the corpus actually fill?
      </p>
      <div className="presets">
        {[1, 2, 3, 4, 5].map((i) => (
          <button key={i} className={`preset ${k === i ? 'on' : ''}`} onClick={() => setK(i)}>{i}-grams</button>
        ))}
      </div>
      <div className="sparse">
        <div className="sp-row"><span>possible V<sup>{k}</sup></span><div className="bar"><div style={{ width: `${scale(possible)}%`, background: 'linear-gradient(90deg,var(--violet),var(--pink))' }} /></div><b><Sci x={possible} /></b></div>
        <div className="sp-row"><span>{observed ? 'observed in Brown' : 'observed (at most)'}</span><div className="bar"><div style={{ width: `${scale(bound)}%`, background: 'linear-gradient(90deg,var(--cyan),var(--green))' }} /></div><b>{observed ? '' : '≤ '}<Sci x={bound} /></b></div>
        <div className="sp-row"><span>filled</span><div className="bar"><div style={{ width: `${Math.min(100, (bound / possible) * 100)}%`, background: 'var(--yellow)' }} /></div><b>{k === 1 ? '100%' : `≈ ${((bound / possible) * 100).toExponential(1)} %`}</b></div>
      </div>
      <p className="take">
        {k === 1 && 'Every word type is, by definition, observed. This is the Zipf long tail from Week 2: many types were seen only once or twice.'}
        {k === 2 && 'Only a tiny fraction of word pairs ever occurs. Most grammatical bigrams are simply unseen — not impossible.'}
        {k === 3 && 'The corpus saw less than a millionth of one percent of all possible trigrams. A raw-count model would call almost every new sentence impossible.'}
        {k >= 4 && 'The count of observed n-grams can never exceed the number of tokens. Longer histories = astronomically sparser tables.'}
      </p>
      <Callout kind="story" title="How to fight it">
        (1) <b>Smoothing &amp; back-off</b> (above). (2) Cut rare forms into frequent <b>subwords</b> — hello, BPE — lengths of such elements are not fixed to n.
        (3) Use <b>mosaic n-grams</b> and vector representations (later lectures).
      </Callout>
    </div>
  )
}

export function ProbLab() {
  return (
    <Section id="prob" num="03" emoji="🎲" title="From counts to probabilities" tagline="Chain rule, MLE, sparsity, smoothing — why one unseen n-gram must not kill a sentence.">
      <SentenceLab />
      <SmoothLab />
      <Sparsity />
    </Section>
  )
}
