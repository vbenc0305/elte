import React, { useEffect, useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { arpaScore, arpaWalk } from '../lib/ngram.js'
import { ARPA, ARPA_AUTO, ARPA_COUNTS, ARPA_SENTENCES } from '../lib/arpaData.js'

const f = (x, d = 3) => (x >= 0 ? ' ' : '') + x.toFixed(d)
const short = (s) => (s.length > 34 ? `${s.slice(0, 31)}…` : s)

/* ------------------------------------------------------------------ ARPA peek */
const PREFER = [
  [1, ['<unk>', '<s>', 'to', 'be', 'cats']],
  [2, ['<s> to', 'to be', 'be or', 'or not', '<s> i', 'i love']],
  [3, ['to be or', 'be or not', 'or not to', '<s> to be']],
]
// only lines that are really part of the extracted excerpt
const PEEK = PREFER.map(([k, keys]) => {
  const have = keys.filter((x) => ARPA[k][x]).slice(0, 4)
  return [k, have.length >= 3 ? have : [...have, ...Object.keys(ARPA[k]).filter((x) => !have.includes(x))].slice(0, 4)]
})

function ArpaPeek() {
  return (
    <div className="card">
      <h3>📜 Peek inside an ARPA file</h3>
      <p className="muted">
        KenLM (<code>lmplz -o 3 &lt; corpus.txt &gt; corpus.arpa</code>) writes the model as plain text. These are <b>real lines</b> of the lab’s <code>corpus.arpa</code> (Brown corpus, lower-cased,
        3-gram, modified Kneser–Ney). Probabilities are <b>log₁₀</b>; the last column is the <b>back-off weight</b> the model adds when it must fall back to a shorter n-gram.
      </p>
      <pre className="code arpa">
{`\\data\\
ngram 1=${ARPA_COUNTS[1].toLocaleString('en-US')}
ngram 2=${ARPA_COUNTS[2].toLocaleString('en-US')}
ngram 3=${ARPA_COUNTS[3].toLocaleString('en-US')}
`}
        {PEEK.map(([k, keys]) => (
          <React.Fragment key={k}>
            {`\n\\${k}-grams:\n`}
            {keys.map((key) => {
              const e = ARPA[k][key]
              return (
                <span key={key} className="arpa-line">
                  <span className="a-lp" title="log10 P(w | context)">{e[0].toFixed(5).padStart(10)}</span>{'  '}
                  <span className="a-ng" title="the n-gram">{key.padEnd(10)}</span>
                  {e[1] !== undefined && <span className="a-bow" title="back-off weight (log10)">{'  '}{e[1].toFixed(5)}</span>}
                  {'\n'}
                </span>
              )
            })}
          </React.Fragment>
        ))}
      </pre>
      <div className="arpa-legend">
        <span><i className="a-lp">■</i> log₁₀ P(last word | the rest)</span>
        <span><i className="a-ng">■</i> n-gram</span>
        <span><i className="a-bow">■</i> back-off weight (not stored for the highest order)</span>
      </div>
      <p className="muted small-note">The real file has 1.35 M n-gram lines (≈ 41 MB of text). KenLM compiles it into a compact binary: prefix <b>tries</b> instead of hash tables, <b>quantised</b> probabilities, a <b>memory-mapped</b> file.</p>
    </div>
  )
}

/* ------------------------------------------------------------------ back-off walker */
function Step({ s }) {
  if (s.unk) return <span className="bo unk">❓ unknown word → &lt;unk&gt; {f(s.lp)}</span>
  if (s.found) return <span className="bo hit">✔ {s.order}-gram “{s.key}” {f(s.lp)}</span>
  return (
    <>
      <span className="bo miss">✘ {s.order}-gram “{s.key}” not in file</span>
      {s.bowKey !== undefined && <span className="bo bow">↩ back-off weight of “{s.bowKey}” {f(s.bow)}</span>}
    </>
  )
}

function Walker() {
  const [si, setSi] = useState(0)
  const [len, setLen] = useState(99)
  const [visited, setVisited] = useState(() => new Set([0]))
  const mission = useMission()
  const sentence = ARPA_SENTENCES[si]
  const all = sentence.split(' ')
  const cut = Math.min(len, all.length)
  const res = useMemo(() => arpaScore(ARPA, all.slice(0, cut)), [sentence, cut])
  const board = useMemo(
    () =>
      ARPA_SENTENCES.map((s, i) => {
        const r = arpaScore(ARPA, s.split(' '))
        return { i, s, ppl: r.ppl, total: r.total }
      }).sort((a, b) => a.ppl - b.ppl),
    [],
  )
  const maxLog = Math.log10(Math.max(...board.map((b) => b.ppl)))

  useEffect(() => {
    if (!visited.has(si)) setVisited(new Set(visited).add(si))
  }, [si, visited])
  useEffect(() => {
    if (res.rows.some((r) => r.order === 1)) mission('w3-backoff')
    if (res.rows.some((r) => r.order === 0)) mission('w3-unk')
  }, [res, mission])
  useEffect(() => {
    if (visited.size >= 4) mission('w3-compare')
  }, [visited, mission])

  return (
    <div className="card">
      <h3>🪜 Back-off walker — how KenLM scores a sentence</h3>
      <p className="muted">
        <code>kenlm_model.score(text, bos=True, eos=False)</code> sums log₁₀ probabilities. For every word it looks for the longest matching n-gram; if there is none it adds the
        <b> back-off weight</b> of the context and tries a shorter one. Pick a sentence and slide the prefix length — like the lab’s shrinking-prefix loop.
        ({Math.min(visited.size, 4)}/4 sentences scored)
      </p>
      <div className="presets">
        {ARPA_SENTENCES.map((s, i) => (
          <button key={s} className={`preset ${si === i ? 'on' : visited.has(i) ? 'seen' : ''}`} onClick={() => { setSi(i); setLen(99) }}>{short(s)}</button>
        ))}
      </div>
      <label className="sel inline">
        <span>use first {cut} of {all.length} words</span>
        <input type="range" min="1" max={all.length} value={cut} onChange={(e) => setLen(+e.target.value)} />
      </label>
      <div className="walk">
        {res.rows.map((r, i) => (
          <div key={i} className={`walk-row ord${r.order}`}>
            <b className="walk-w">{r.w}</b>
            <div className="walk-steps">
              {r.steps.map((s, k) => <Step key={k} s={s} />)}
            </div>
            <b className="walk-lp">{f(r.total, 2)}</b>
          </div>
        ))}
      </div>
      <div className="fix good">
        <span className="mono">{f(res.total)}</span>
        <span className="mono">{res.total > -12 ? '10^score = ' + (10 ** res.total).toExponential(2) : '10^score = ' + (10 ** res.total).toExponential(1)}</span>
        <span>perplexity 10<sup>−score/{cut}</sup> = <b>{res.ppl.toFixed(1)}</b> ≈ {Math.log2(res.ppl).toFixed(1)} bits per word</span>
      </div>
      <p className="muted small-note">Columns match the lab’s <code>print_score</code>: log score · probability · perplexity per word. The lab queries are whitespace-tokenised, so “cheeseburger?” with its question mark is unknown to the model.</p>

      <h4>Perplexity scoreboard — lower = less surprised</h4>
      <div className="bars">
        {board.map((b) => (
          <button key={b.i} className={`bar-row ppl-row ${b.i === si ? 'cur' : ''}`} onClick={() => { setSi(b.i); setLen(99) }}>
            <span className="ppl-s">{short(ARPA_SENTENCES[b.i])}</span>
            <span className="bar"><span style={{ width: `${Math.max(4, (Math.log10(b.ppl) / maxLog) * 100)}%`, background: b.i === 6 ? 'var(--green)' : 'linear-gradient(90deg,var(--cyan),var(--pink))' }} /></span>
            <b>{b.ppl < 100 ? b.ppl.toFixed(1) : Math.round(b.ppl).toLocaleString('en-US')}</b>
          </button>
        ))}
      </div>
      <p className="take">
        <b>i love cats</b> beats <b>i loves cats</b> and <b>i cat love</b> without any grammar rule — just counts. The Brown sentence in green sits <i>inside the training data</i>,
        so its trigrams are all found: that is memorisation, not understanding. Perplexity and entropy squeeze everything into one number — the real question is <b>what we do with it</b>.
      </p>
    </div>
  )
}

/* ------------------------------------------------------------------ autocomplete */
function Autocomplete() {
  const ctxs = Object.keys(ARPA_AUTO)
  const [ctx, setCtx] = useState(ctxs[0])
  const [seen, setSeen] = useState(() => new Set([ctxs[0]]))
  const mission = useMission()

  const rows = useMemo(() => {
    const r = ARPA_AUTO[ctx].cands.map((w) => {
      const walk = arpaWalk(ARPA, ['<s>', ...ctx.split(' ')], w)
      return { w, lp: walk.total, order: walk.order }
    })
    const Z = r.reduce((a, x) => a + 10 ** x.lp, 0)
    return r.map((x) => ({ ...x, p: 10 ** x.lp / Z })).sort((a, b) => b.lp - a.lp)
  }, [ctx])

  useEffect(() => {
    if (!seen.has(ctx)) setSeen(new Set(seen).add(ctx))
  }, [ctx, seen])
  useEffect(() => {
    if (seen.has('she went to') && seen.has('he went to')) mission('w3-heshe')
  }, [seen, mission])

  const label = (o) => (o === 3 ? '3-gram hit' : o === 2 ? 'backed off → 2-gram' : 'backed off → unigram')
  const twin = ctx === 'she went to' ? 'he went to' : ctx === 'he went to' ? 'she went to' : null

  return (
    <div className="card">
      <h3>⌨️ Autocomplete with a language model</h3>
      <p className="muted">
        Score <code>context + candidate</code> for eight candidate words, convert log₁₀ scores to probabilities and normalise — the lab’s <code>autocomplete()</code>. Try all four contexts
        (and spot the twins 👫).
      </p>
      <div className="presets">
        {ctxs.map((c) => (
          <button key={c} className={`preset ${ctx === c ? 'on' : seen.has(c) ? 'seen' : ''}`} onClick={() => setCtx(c)}>“{c} …”</button>
        ))}
      </div>
      <div className="bars">
        {rows.map((r, i) => (
          <div key={r.w} className={`bar-row ac-row ${i === 0 ? 'picked' : ''}`}>
            <b>{r.w}</b>
            <div className="bar"><div style={{ width: `${(r.p / rows[0].p) * 100}%`, background: i === 0 ? 'linear-gradient(90deg,var(--pink),var(--yellow))' : 'var(--violet)' }} /></div>
            <span>{(r.p * 100).toFixed(1)}%</span>
            <small className={`o${r.order}`}>{label(r.order)} · {f(r.lp, 2)}</small>
          </div>
        ))}
      </div>
      <p className="take">
        {twin
          ? `👫 “${ctx}” and “${twin}” give identical numbers: a trigram model only sees the last two words (“went to”), so the pronoun is forgotten. Local context only — a weakness the lecture lists.`
          : ctx === 'i would like some'
            ? '“some coffee/beer” is rare in 1960s Brown prose, so those candidates back off to the unigram — and the model prefers “work”. Know your corpus: it is the model’s whole world.'
            : ctx === 'i drink'
              ? 'A bigram context (“i drink”) is enough here: water and beer follow it in the corpus; the rest back off.'
              : ''}
      </p>
    </div>
  )
}

/* ------------------------------------------------------------------ KenLM facts */
function Facts() {
  return (
    <div className="card">
      <h3>🏎️ Why KenLM won</h3>
      <div className="grid-3">
        <div className="mini"><b>Trie storage</b><span>Common prefixes are stored once in a prefix tree (trie) instead of in hash tables.</span></div>
        <div className="mini"><b>Quantisation</b><span>Probabilities and back-off weights are stored in compressed form — a few bits each.</span></div>
        <div className="mini"><b>mmap</b><span>Build and query are separate steps; the binary model is memory-mapped, so it loads instantly and scales to 10⁹ n-grams.</span></div>
      </div>
      <Callout kind="story" title="Perplexity & entropy in one breath">
        <b>Perplexity</b> = 10<sup>−(1/N) Σ log₁₀ p(wᵢ | history)</sup> — “how many equally likely words does the model feel it is choosing between at each step?” <b>Entropy</b> is its log₂ in
        bits. Lower is better, but both reduce a whole model to a single number: they say how <i>predictable</i> a text is, not whether it is <i>right</i>.
      </Callout>
    </div>
  )
}

export function KenLM() {
  return (
    <Section id="kenlm" num="04" emoji="🏎️" title="KenLM in practice" tagline="Real ARPA numbers from the lab: back-off, perplexity and autocomplete.">
      <ArpaPeek />
      <Walker />
      <Autocomplete />
      <Facts />
    </Section>
  )
}
