import React, { useEffect, useMemo, useState } from 'react'
import { Section, Callout, Tabs } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { bigramStats, words } from '../lib/ngram.js'
import { FUNCTION_WORDS, MASHUP, newsCorpus } from '../lib/corpora.js'

const NEWS = newsCorpus()
const CORPORA = [
  { id: 'news', emoji: '📰', label: 'Synthetic news (designed)', text: NEWS },
  { id: 'lit', emoji: '📚', label: 'Literary mashup', text: MASHUP },
  { id: 'custom', emoji: '✍️', label: 'Your own text', text: '' },
]
const MEASURES = [
  { id: 'f', emoji: '🔢', label: 'Raw frequency' },
  { id: 'pmi', emoji: '🧲', label: 'PMI' },
  { id: 't', emoji: '📏', label: 't-score' },
  { id: 'llr', emoji: '🎯', label: 'Likelihood ratio' },
]
const NOTES = {
  f: 'Raw counts mostly find grammar: of the, is a, that the. Frequent, but not interesting.',
  pmi: 'PMI asks: “do these two words co-occur much more than their individual frequencies predict?” It is biased towards LOW-frequency elements — one-off pairs shoot to the top.',
  t: 't-score asks whether the association is stronger than chance. It is biased towards HIGH-frequency elements, so it also rediscovers syntax.',
  llr: 'The likelihood ratio sits in between: it rewards both evidence (many observations) and surprise, which is why it is the workhorse for terminology extraction.',
}
const PAIRS = [['new', 'york'], ['mohamed', 'lee'], ['kuala', 'lumpur'], ['of', 'the'], ['the', 'york']]
const fmt = (m, v) => (m === 'f' ? v : m === 'llr' ? v.toFixed(0) : v.toFixed(1))

function Finder() {
  const [cid, setCid] = useState('news')
  const [custom, setCustom] = useState('')
  const [measure, setMeasure] = useState('pmi')
  const [minF, setMinF] = useState(1)
  const [noStop, setNoStop] = useState(false)
  const [viewed, setViewed] = useState(() => new Set(['pmi']))
  const mission = useMission()

  const text = cid === 'custom' ? custom : CORPORA.find((c) => c.id === cid).text
  const toks = useMemo(() => words(text), [text])
  const stats = useMemo(() => bigramStats(toks), [toks])
  const list = useMemo(() => {
    const rows = stats.rows
      .filter((r) => r.f >= minF && (!noStop || (!FUNCTION_WORDS.has(r.a) && !FUNCTION_WORDS.has(r.b))))
      .sort((x, y) => y[measure] - x[measure] || y.f - x.f)
    return rows.slice(0, 12)
  }, [stats, measure, minF, noStop])
  const max = Math.max(...list.map((r) => r[measure]), 1e-9)

  useEffect(() => {
    if (!viewed.has(measure)) setViewed(new Set(viewed).add(measure))
  }, [measure, viewed])
  useEffect(() => {
    if (viewed.size >= 4) mission('w3-measures')
  }, [viewed, mission])

  return (
    <div className="card">
      <h3>🏆 Collocation finder — four ways to rank bigrams</h3>
      <p className="muted">
        A <b>collocation</b> is a word pair that co-occurs more often than chance. The lab’s <code>BigramCollocationFinder</code> ranks pairs by PMI, t-score or likelihood ratio — and each gives a
        different top list. Try all four measures ({viewed.size}/4), then play with the frequency filter (<code>apply_freq_filter</code>) and stop-word filter (<code>apply_word_filter</code>).
      </p>
      <div className="presets">
        {CORPORA.map((c) => (
          <button key={c.id} className={`preset ${cid === c.id ? 'on' : ''}`} onClick={() => setCid(c.id)}>{c.emoji} {c.label}</button>
        ))}
      </div>
      {cid === 'custom' && <textarea className="area" rows={4} value={custom} placeholder="Paste at least a few hundred words…" onChange={(e) => setCustom(e.target.value)} spellCheck="false" />}
      <Tabs tabs={MEASURES} active={measure} onChange={setMeasure} />
      <div className="case-controls">
        <label className="sel inline"><span>min. frequency: <b>{minF}</b></span><input type="range" min="1" max="20" value={minF} onChange={(e) => setMinF(+e.target.value)} /></label>
        <label className="check"><input type="checkbox" checked={noStop} onChange={(e) => setNoStop(e.target.checked)} /> hide function words (stop words)</label>
        <span className="muted small-note">{toks.length.toLocaleString('en-US')} tokens · {stats.rows.length.toLocaleString('en-US')} distinct bigrams</span>
      </div>
      {list.length === 0 ? (
        <p className="muted">No bigram passes the filters — lower the minimum frequency or add text.</p>
      ) : (
        <div className="table-wrap">
          <table className="hall colloc-table">
            <thead>
              <tr><th>#</th><th>bigram</th><th>count</th><th className={measure === 'pmi' ? 'sorted' : ''}>PMI</th><th className={measure === 't' ? 'sorted' : ''}>t-score</th><th className={measure === 'llr' ? 'sorted' : ''}>LLR</th><th className="wide-col" /></tr>
            </thead>
            <tbody>
              {list.map((r, i) => (
                <tr key={r.k}>
                  <td className="muted">{i + 1}</td>
                  <td className="ch">{r.a} {r.b}</td>
                  <td className={measure === 'f' ? 'sorted' : ''}>{r.f}</td>
                  <td className={measure === 'pmi' ? 'sorted' : ''}>{r.pmi.toFixed(1)}</td>
                  <td className={measure === 't' ? 'sorted' : ''}>{r.t.toFixed(1)}</td>
                  <td className={measure === 'llr' ? 'sorted' : ''}>{r.llr.toFixed(0)}</td>
                  <td className="wide-col"><div className="bar"><div style={{ width: `${Math.max(2, (r[measure] / max) * 100)}%`, background: 'linear-gradient(90deg,var(--cyan),var(--pink))' }} /></div></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <p className="take">{NOTES[measure]}</p>
    </div>
  )
}

function PairCheck() {
  const [a, setA] = useState('new')
  const [b, setB] = useState('york')
  const mission = useMission()
  const toks = useMemo(() => words(NEWS), [])
  const st = useMemo(() => bigramStats(toks), [toks])
  const ca = st.uni.get(a.toLowerCase()) || 0
  const cb = st.uni.get(b.toLowerCase()) || 0
  const cab = st.bi.get(`${a.toLowerCase()} ${b.toLowerCase()}`) || 0
  const expected = (ca * cb) / st.N
  const pmi = cab ? Math.log2(cab / expected) : null

  useEffect(() => {
    if (cab === 0 && ca >= 20 && cb >= 20) mission('w3-mohamed')
  }, [cab, ca, cb, mission])

  return (
    <div className="card">
      <h3>🙅 The “Mohamed Lee” problem</h3>
      <p className="muted">
        “Mohamed” is the most common first name, “Lee” is a very common surname — but there is probably no person called Mohamed Lee. High-frequency words
        make high-frequency bigrams by chance; low-frequency words make high PMI by chance. <b>Where is the boundary of a phrase?</b> Check any pair in the synthetic news corpus:
      </p>
      <div className="presets">
        {PAIRS.map(([x, y]) => (
          <button key={x + y} className={`preset ${a === x && b === y ? 'on' : ''}`} onClick={() => { setA(x); setB(y) }}>{x} {y}</button>
        ))}
      </div>
      <div className="duo">
        <label className="sel">first word<input value={a} onChange={(e) => setA(e.target.value)} spellCheck="false" /></label>
        <label className="sel">second word<input value={b} onChange={(e) => setB(e.target.value)} spellCheck="false" /></label>
      </div>
      <div className="stats">
        <div className="stat"><b>{ca}</b><span>“{a}”</span><small>occurrences</small></div>
        <div className="stat"><b>{cb}</b><span>“{b}”</span><small>occurrences</small></div>
        <div className="stat"><b>{cab}</b><span>together</span><small>adjacent, in order</small></div>
        <div className="stat"><b>{expected.toFixed(2)}</b><span>expected</span><small>c(a)·c(b) / N</small></div>
      </div>
      <div className={`fix ${cab === 0 ? 'bad' : pmi > 3 ? 'good' : 'bad'}`}>
        {ca === 0 || cb === 0
          ? '🤷 One of the words never occurs in this corpus.'
          : cab === 0
            ? <span>🙅 <b>Never adjacent</b> although both words are common: PMI = log₂(0 / {expected.toFixed(2)}) = −∞. Frequent words ≠ a phrase.</span>
            : <span>PMI = log₂({cab} / {expected.toFixed(2)}) = <b>{pmi.toFixed(2)}</b> — {pmi > 5 ? 'a strong collocation: far more often together than chance allows.' : pmi > 1 ? 'some attraction.' : 'about what chance predicts.'}</span>}
      </div>
    </div>
  )
}

export function Colloc() {
  return (
    <Section id="colloc" num="06" emoji="🧲" title="Collocations" tagline="Word pairs that stick together — PMI, t-score and likelihood ratio on bigram counts.">
      <Finder />
      <PairCheck />
      <Callout kind="tip" title="Collocations vs. stylometry">
        Collocations are <b>local</b>, strong word associations (phrases, constructions: the “form and meaning pairs” of construction grammar). Stylometry is the opposite: <b>global</b>
        distributions over n-grams. In morphologically rich languages collocations are harder to capture — use lemmas, subwords or syntactic relations (case government,
        agreement, compounding…).
      </Callout>
    </Section>
  )
}
