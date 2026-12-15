import React, { useEffect, useMemo, useState } from 'react'
import { Section, Callout, CopyChip } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { buildStream, copyRate, detok, generate, startContexts, tokens } from '../lib/ngram.js'
import { AUTHORS, MASHUP } from '../lib/corpora.js'

const NAMES = ['unigram', 'bigram', 'trigram', '4-gram', '5-gram']
const CORPORA = [
  { id: 'mashup', emoji: '🥣', label: 'Mashup (all four)', text: MASHUP },
  ...AUTHORS.map((a) => ({ id: a.id, emoji: a.emoji, label: a.name, text: a.text })),
  { id: 'custom', emoji: '✍️', label: 'Your own text', text: '' },
]

function verdict(rate, n) {
  if (n === 1) return ['🥴', 'Word salad', 'No context at all: only word frequencies.']
  if (rate >= 0.7) return ['🦜', 'Parrot!', 'Almost every 4-word window is copied from the corpus — the model memorised it.']
  if (rate >= 0.25) return ['🎨', 'Remixing', 'Local patterns are real, the big picture is made up.']
  return ['🎪', 'Creative chaos', 'Locally plausible, globally nonsense — the Markov blind spot.']
}

export function Babble() {
  const [cid, setCid] = useState('mashup')
  const [custom, setCustom] = useState('Natural language processing is fun. Natural language is about words and words are about meaning. Processing meaning is hard but processing words is fun.')
  const [n, setN] = useState(2)
  const [length, setLength] = useState(60)
  const [seed, setSeed] = useState(42)
  const [start, setStart] = useState('')
  const [step, setStep] = useState(0)
  const mission = useMission()

  const text = cid === 'custom' ? custom : CORPORA.find((c) => c.id === cid).text
  const toks = useMemo(() => tokens(text), [text])
  const model = useMemo(() => buildStream(toks, n), [toks, n])
  const auto = useMemo(() => startContexts(toks, n), [toks, n])
  const userStart = tokens(start).slice(-(n - 1))
  const useUser = n > 1 && userStart.length === n - 1
  const begin = n === 1 ? [] : useUser ? userStart : auto[seed % Math.max(auto.length, 1)] || []

  const gen = useMemo(() => generate(model, n, begin, length, seed, toks), [model, n, begin.join('|'), length, seed, toks])
  const rate = copyRate(gen.out, toks, 4)
  const [emoji, title, blurb] = verdict(rate, n)
  const sel = Math.min(step, Math.max(gen.steps.length - 1, 0))
  const st = gen.steps[sel]

  useEffect(() => {
    if (n >= 3 && rate >= 0.7 && gen.out.length > 25) mission('w3-parrot')
  }, [n, rate, gen.out.length, mission])

  const roll = () => {
    setSeed((s) => s + 1)
    setStep(0)
    if (n >= 2) mission('w3-babble')
  }

  // the trade-off table: how n changes branching and copying (same corpus, same seed)
  const trade = useMemo(
    () =>
      [1, 2, 3, 4, 5].map((k) => {
        const m = buildStream(toks, k)
        const ctxs = [...m.values()]
        const branch = ctxs.reduce((a, c) => a + c.size, 0) / Math.max(ctxs.length, 1)
        const g = generate(m, k, k === 1 ? [] : startContexts(toks, k)[seed % Math.max(startContexts(toks, k).length, 1)] || [], 80, seed, toks)
        return { k, contexts: m.size, branch, copy: copyRate(g.out, toks, 4) }
      }),
    [toks, seed],
  )

  return (
    <Section id="babble" num="02" emoji="🎰" title="The babble machine" tagline="A Markov text generator, exactly like ngram_text_generator() in lab3.py.">
      <div className="card">
        <h3>🎰 Teach a Markov model to talk</h3>
        <p className="muted">
          The model stores <code>model[(w₁…wₙ₋₁)][wₙ] += 1</code> and then samples the next word with <code>random.choices(weights=counts)</code>, sliding the
          context window one word to the right each time. Choose a corpus, slide <b>n</b> up and watch it go from word salad to <b>parrot</b>.
        </p>
        <div className="presets">
          {CORPORA.map((c) => (
            <button key={c.id} className={`preset ${cid === c.id ? 'on' : ''}`} onClick={() => { setCid(c.id); setStep(0) }}>{c.emoji} {c.label}</button>
          ))}
        </div>
        {cid === 'custom' && <textarea className="area" rows={3} value={custom} onChange={(e) => setCustom(e.target.value)} spellCheck="false" aria-label="your corpus" />}
        <div className="case-controls">
          <label className="sel inline">
            <span>model: <b>{NAMES[n - 1]}</b></span>
            <input type="range" min="1" max="5" value={n} onChange={(e) => { setN(+e.target.value); setStep(0) }} />
          </label>
          <label className="sel inline">
            <span>length: {length}</span>
            <input type="range" min="20" max="120" step="10" value={length} onChange={(e) => setLength(+e.target.value)} />
          </label>
          <label className="sel inline">
            <span>start with</span>
            <input className="mono-in" value={start} placeholder={n > 1 ? `${n - 1} word${n > 2 ? 's' : ''}…` : 'n/a'} disabled={n === 1} onChange={(e) => setStart(e.target.value)} />
          </label>
          <button className="btn primary" onClick={roll}>🎲 Babble again</button>
        </div>
        {n > 1 && start && !useUser && <p className="muted small-note">Type exactly {n - 1} word{n > 2 ? 's' : ''} to choose the start, or leave it empty for a random sentence opening.</p>}
        {useUser && !model.has(userStart.join('\u0001')) && <p className="mission-hint">🤷 The model has never seen “{userStart.join(' ')}” — it will restart from a random sentence opening.</p>}

        <div className="babble-out">
          {gen.out.map((t, i) => {
            const m = gen.marks[i] || { kind: 'seed' }
            return (
              <button key={i} className={`gt ${m.kind} ${m.step === sel && m.step !== undefined ? 'cur' : ''}`} onClick={() => m.step !== undefined && setStep(m.step)} title={m.kind === 'free' ? 'a real choice — click to see the odds' : m.kind === 'forced' ? 'only one option existed' : m.kind}>
                {t}
              </button>
            )
          })}
        </div>
        <div className="btn-row"><CopyChip text={detok(gen.out)} /></div>

        <p className="muted small-note">
          <span className="gt free sample">pink</span> = the model had a real choice (click to see the odds) · <span className="gt forced sample">green</span> = only one continuation seen ·{' '}
          <span className="gt seed sample">grey</span> = start · <span className="gt restart sample">dashed</span> = dead end, restarted.
        </p>

        <div className="stats">
          <div className="stat"><b>{emoji}</b><span>{title}</span><small>{Math.round(rate * 100)}% of 4-grams copied</small></div>
          <div className="stat"><b>{model.size}</b><span>contexts</span><small>distinct histories</small></div>
          <div className="stat"><b>{gen.steps.length ? (gen.steps.reduce((a, s) => a + s.opts.length, 0) / gen.steps.length).toFixed(1) : 0}</b><span>avg choices</span><small>per step</small></div>
          <div className="stat"><b>{gen.restarts}</b><span>dead ends</span><small>context unseen</small></div>
        </div>
        <p className="take">{emoji} <b>{title}.</b> {blurb}</p>

        {st && (
          <div className="step-box">
            <div className="tok-head">
              <b>🔬 Under the hood — step {sel + 1} of {gen.steps.length}</b>
              <span className="muted">context → <span className="mono">{st.ctx.length ? st.ctx.join(' ') : '(nothing: unigram)'}</span></span>
            </div>
            <input type="range" min="0" max={Math.max(gen.steps.length - 1, 0)} value={sel} onChange={(e) => setStep(+e.target.value)} aria-label="generation step" />
            <div className="bars">
              {st.opts.slice(0, 8).map(([w, c]) => {
                const total = st.opts.reduce((a, [, x]) => a + x, 0)
                return (
                  <div key={w} className={`bar-row opt-row ${w === st.w ? 'picked' : ''}`}>
                    <b className="mono-in">{w}</b>
                    <div className="bar"><div style={{ width: `${(c / st.opts[0][1]) * 100}%`, background: w === st.w ? 'linear-gradient(90deg,var(--pink),var(--yellow))' : 'var(--violet)' }} /></div>
                    <span>{c}/{total} = {((c / total) * 100).toFixed(0)}%</span>
                  </div>
                )
              })}
              {st.opts.length > 8 && <small className="muted">… and {st.opts.length - 8} more options</small>}
            </div>
            <small className="muted">The sampled word is highlighted: the same context can lead to different words — that is what <code>random.choices</code> with weights does.</small>
          </div>
        )}
      </div>

      <div className="card">
        <h3>⚖️ The trade-off: longer memory vs. originality</h3>
        <p className="muted">Same corpus, same seed, n = 1…5. More context means fewer choices per step — and more copying.</p>
        <div className="table-wrap">
          <table className="hall">
            <thead><tr><th>model</th><th>contexts</th><th>avg. choices</th><th>copied 4-grams</th></tr></thead>
            <tbody>
              {trade.map((r) => (
                <tr key={r.k} className={r.k === n ? 'hot' : ''}>
                  <td className="ch">{NAMES[r.k - 1]}</td>
                  <td>{r.contexts}</td>
                  <td>{r.branch.toFixed(2)}</td>
                  <td>
                    <div className="bar"><div style={{ width: `${r.copy * 100}%`, background: r.copy > 0.7 ? 'var(--red)' : 'linear-gradient(90deg,var(--cyan),var(--pink))' }} /></div>
                    <small>{Math.round(r.copy * 100)}%</small>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <Callout kind="warn" title="Mission: make it parrot">
          Pick a trigram (or higher) model: with only ~1 000 words of training text nearly every context has exactly one continuation, so the “generated” text is just
          the corpus read back. Real models need <b>billions</b> of words for a 5-gram to be useful — and smoothing for what is still unseen.
        </Callout>
        <Callout kind="fun" title="Lab questions">
          <code>five_gram = False</code> → 3-gram with context <code>("This", "is")</code>; <code>five_gram = True</code> → 5-gram with <code>("This", "is", "one", "of")</code> on the
          Brown corpus. Try the same idea above: the larger n, the more fluent <i>and</i> the more plagiarised.
        </Callout>
      </div>
    </Section>
  )
}
