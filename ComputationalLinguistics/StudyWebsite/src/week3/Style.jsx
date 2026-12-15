import React, { useEffect, useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { textFeatures, fwProfile, cosine, words } from '../lib/ngram.js'
import { AUTHORS, MYSTERY_TEXTS, FUNCTION_WORDS } from '../lib/corpora.js'

const FEATURES = [
  { id: 'ttr', label: 'Type–token ratio', hint: 'distinct words ÷ all words (depends on text length!)', fmt: (v) => v.toFixed(2) },
  { id: 'hapax', label: 'Hapax ratio', hint: 'words used exactly once ÷ all words', fmt: (v) => v.toFixed(2) },
  { id: 'entropy', label: 'Unigram entropy (bits)', hint: 'how unpredictable the word choice is', fmt: (v) => v.toFixed(2) },
  { id: 'avgSent', label: 'Words per sentence', hint: 'long periods vs. short punchy ones', fmt: (v) => v.toFixed(1) },
  { id: 'fwRatio', label: 'Function-word share', hint: 'the, of, and, to … ÷ all words', fmt: (v) => v.toFixed(2) },
  { id: 'yuleK', label: 'Yule’s K', hint: 'vocabulary repetitiveness; more stable across text lengths', fmt: (v) => v.toFixed(0) },
  { id: 'avgWord', label: 'Average word length', hint: 'characters per word', fmt: (v) => v.toFixed(2) },
  { id: 'commas', label: 'Commas per word', hint: 'punctuation habits', fmt: (v) => v.toFixed(3) },
]
const YOU = { id: 'you', emoji: '🫵', name: 'You', color: '#b794ff' }
const ORDER = [1, 3, 2, 0] // fixed "shuffle" of MYSTERY_TEXTS
const BY_ID = Object.fromEntries(AUTHORS.map((a) => [a.id, a]))

function Fingerprint() {
  const [mine, setMine] = useState('')
  const mission = useMission()
  const feats = useMemo(() => AUTHORS.map((a) => ({ ...a, f: textFeatures(a.text, FUNCTION_WORDS) })), [])
  const myWords = useMemo(() => words(mine).length, [mine])
  const myFeats = useMemo(() => (myWords >= 10 ? { ...YOU, f: textFeatures(mine, FUNCTION_WORDS) } : null), [mine, myWords])
  const rows = myFeats ? [...feats, myFeats] : feats

  useEffect(() => {
    if (myWords >= 40) mission('w3-fingerprint')
  }, [myWords, mission])

  return (
    <div className="card">
      <h3>🧬 Style fingerprints — numbers that describe how someone writes</h3>
      <p className="muted">
        <b>Stylometry</b> turns writing style into measurable features: vocabulary richness, sentence length, function-word habits… Below are eight classic features for ~250-word
        excerpts by four authors. Paste your own writing (≥ 40 words) to get a fifth fingerprint.
      </p>
      <div className="fp-legend">
        {AUTHORS.map((a) => (
          <span key={a.id} className="fp-key"><i style={{ background: a.color }} />{a.emoji} {a.name} <small>{a.work}</small></span>
        ))}
        {myFeats && <span className="fp-key"><i style={{ background: YOU.color }} />{YOU.emoji} You</span>}
      </div>
      <div className="fp-grid">
        {FEATURES.map((ft) => {
          const max = Math.max(...rows.map((r) => r.f[ft.id]), 1e-9)
          return (
            <div key={ft.id} className="fp-feature">
              <div className="fp-title"><b>{ft.label}</b><small>{ft.hint}</small></div>
              {rows.map((r) => (
                <div key={r.id} className="fp-row">
                  <span className="fp-name">{r.emoji}</span>
                  <div className="bar"><div style={{ width: `${Math.max(3, (r.f[ft.id] / max) * 100)}%`, background: r.color }} /></div>
                  <span className="fp-val">{ft.fmt(r.f[ft.id])}</span>
                </div>
              ))}
            </div>
          )
        })}
      </div>
      <label className="field-label">✍️ Your own text (optional)</label>
      <textarea className="area" rows={4} value={mine} placeholder="Paste an email, an essay paragraph, a chat log… at least 40 words." onChange={(e) => setMine(e.target.value)} spellCheck="false" />
      <p className="muted small-note">
        {myWords} words{myWords < 10 ? ' — need at least 10 to draw a bar, 40 for the mission' : ''}. Careful: the type–token ratio shrinks as texts get longer, so only compare texts of similar size
        (or prefer Yule’s K).
      </p>
    </div>
  )
}

function Unmask() {
  const [i, setI] = useState(0)
  const [pick, setPick] = useState(null)
  const [score, setScore] = useState(0)
  const [done, setDone] = useState(false)
  const mission = useMission()

  const item = MYSTERY_TEXTS[ORDER[i]]
  const profiles = useMemo(() => AUTHORS.map((a) => ({ a, p: fwProfile(a.text, FUNCTION_WORDS) })), [])
  const sims = useMemo(() => {
    const t = fwProfile(item.text, FUNCTION_WORDS)
    return profiles.map(({ a, p }) => ({ a, s: cosine(p, t) })).sort((x, y) => y.s - x.s)
  }, [item, profiles])
  const topSim = sims[0].s

  useEffect(() => {
    if (score >= 3) mission('w3-author')
  }, [score, mission])

  const choose = (id) => {
    if (pick) return
    setPick(id)
    if (id === item.author) setScore((s) => s + 1)
  }
  const next = () => {
    if (i + 1 >= ORDER.length) setDone(true)
    else {
      setI(i + 1)
      setPick(null)
    }
  }
  const restart = () => {
    setI(0)
    setPick(null)
    setScore(0)
    setDone(false)
  }

  return (
    <div className="card">
      <h3>🕵️ Unmask the author</h3>
      <p className="muted">
        Four unseen passages — each by one of the authors above. Trust your reading instinct first, then see what a dumb function-word counter thinks. Score:{' '}
        <b>{score}</b>/{ORDER.length} (3 correct completes the mission).
      </p>
      {done ? (
        <div className="quiz result">
          <div className="big">{score === 4 ? '🕵️‍♀️ Sherlock-level!' : score >= 3 ? '🔍 Sharp eye!' : '🌫️ Fog of style'}</div>
          <p>You identified {score} of {ORDER.length} authors.</p>
          <button className="btn primary" onClick={restart}>↺ Play again</button>
        </div>
      ) : (
        <>
          <div className="mystery">
            <span className="tag">passage {i + 1}/{ORDER.length}</span>
            <blockquote>{item.text}</blockquote>
          </div>
          <div className="lang-grid">
            {AUTHORS.map((a) => {
              const cls = pick ? (a.id === item.author ? 'right' : a.id === pick ? 'wrong' : 'dim') : ''
              return (
                <button key={a.id} className={`lang-btn ${cls}`} onClick={() => choose(a.id)} disabled={!!pick} style={{ '--c': a.color }}>
                  {a.emoji} {a.name}
                </button>
              )
            })}
          </div>
          {pick && (
            <>
              <div className={`fix ${pick === item.author ? 'good' : 'bad'}`}>
                {pick === item.author ? '✅ Correct!' : '❌ Not quite.'} It was <b>{BY_ID[item.author].name}</b> — the reference excerpt above is from {BY_ID[item.author].work}.
              </div>
              <div className="lang-bars">
                {sims.map(({ a, s }, k) => (
                  <div key={a.id} className={`lang-row ${k === 0 ? 'top' : ''}`}>
                    <span>{a.emoji} {a.name}</span>
                    <div className="bar"><div style={{ width: `${Math.max(2, (s / topSim) * 100)}%`, background: a.color }} /></div>
                    <span className="mono">{s.toFixed(3)}</span>
                  </div>
                ))}
              </div>
              <p className="take">
                🤖 The machine (cosine similarity of function-word profiles) says <b>{sims[0].a.name}</b>
                {sims[0].a.id === item.author ? ' — and it is right.' : ' — and it is wrong. Samples this tiny are noisy.'}
              </p>
              <div className="btn-row"><button className="btn primary" onClick={next}>{i + 1 >= ORDER.length ? 'See result →' : 'Next passage →'}</button></div>
            </>
          )}
        </>
      )}
      <Callout kind="warn" title="An honest caveat">
        Real stylometry never works from 250 words. Genre and topic confound style (a dialogue-heavy chapter looks different from narration by the same author), and reference samples
        this small are very noisy. Serious studies use whole novels, the 100–1000 most frequent words and a distance such as <b>Burrows’ Delta</b> (z-scored word frequencies). It is still
        remarkable how far counting “the”, “of” and “and” gets you.
      </Callout>
    </div>
  )
}

export function Style() {
  return (
    <Section id="style" num="07" emoji="🖋️" title="Stylometry" tagline="Who wrote this? Counting small words can betray an author.">
      <Fingerprint />
      <Unmask />
      <Callout kind="tip" title="Why function words?">
        Content words (<i>whale</i>, <i>Holmes</i>) follow the topic; function words (<i>the</i>, <i>of</i>, <i>but</i>) are used unconsciously, so they leak personal habit.
        This is how authorship disputes (the Federalist Papers, J. K. Rowling’s pseudonym) have been tackled.
      </Callout>
    </Section>
  )
}
