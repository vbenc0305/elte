import React, { useEffect, useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { classifyLang, normLang, profile, trainLang, rngFrom } from '../lib/ngram.js'
import { LANGS, LANG_NAMES, LANG_PRESETS, MYSTERY_LANGS } from '../lib/corpora.js'

const MODEL = trainLang(LANGS)
const FLAG = Object.fromEntries([...LANGS.map((l) => [l.id, l.flag]), ['lt', '🇱🇹']])
const ALL_IDS = [...LANGS.map((l) => l.id), 'lt']
const sp = (g) => g.replace(/ /g, '␣')

// the slide order is by language family — shuffle it so the order does not give the answer away
const ROUNDS = (() => {
  const r = rngFrom(5)
  const a = [...MYSTERY_LANGS]
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(r() * (i + 1))
    ;[a[i], a[j]] = [a[j], a[i]]
  }
  return a
})()

/* ------------------------------------------------------------------ the lecture game */
function Detective() {
  const [i, setI] = useState(0)
  const [guess, setGuess] = useState(null)
  const [score, setScore] = useState(0)
  const mission = useMission()
  const done = i >= ROUNDS.length
  const round = ROUNDS[Math.min(i, ROUNDS.length - 1)]
  const verdict = useMemo(() => classifyLang(MODEL, round.text), [round])

  useEffect(() => {
    if (score >= 5) mission('w3-langid')
  }, [score, mission])

  const choose = (id) => {
    if (guess) return
    setGuess(id)
    if (id === round.id) setScore(score + 1)
  }
  const next = () => {
    setGuess(null)
    setI(i + 1)
  }
  const restart = () => {
    setI(0)
    setGuess(null)
    setScore(0)
  }

  if (done) {
    return (
      <div className="card quiz result">
        <div className="trophy">{score >= 8 ? '🏆' : score >= 5 ? '🎉' : '💪'}</div>
        <h3>You identified {score} / {ROUNDS.length} languages</h3>
        <p className="muted">{score >= 5 ? 'Detective badge unlocked!' : 'Get 5 right for the badge.'}</p>
        <button className="btn primary" onClick={restart}>Play again 🔁</button>
      </div>
    )
  }

  const top = verdict[0]
  const right = guess === round.id
  return (
    <div className="card">
      <h3>🕵️ Which language is this?</h3>
      <p className="muted">
        The first sentence of the Universal Declaration of Human Rights, cut off exactly as on the lecture slide. Round {i + 1} / {ROUNDS.length} · ⭐ {score}.
        The machine looks only at <b>character trigrams</b>. (Beware: one of these languages is not in its training data.)
      </p>
      <blockquote className="mystery">{round.text} …</blockquote>
      <div className="lang-grid">
        {ALL_IDS.map((id) => (
          <button key={id} disabled={!!guess} className={`lang-btn ${guess ? (id === round.id ? 'right' : id === guess ? 'wrong' : 'dim') : ''}`} onClick={() => choose(id)}>
            <span>{FLAG[id]}</span> {LANG_NAMES[id]}
          </button>
        ))}
      </div>
      {guess && (
        <div className={`fix ${right ? 'good' : 'bad'}`}>
          <span>{right ? '✅ Correct!' : `❌ It is ${LANG_NAMES[round.id]}.`}</span>
          <span>
            🤖 The machine says <b>{FLAG[top.id]} {LANG_NAMES[top.id]}</b> ({(top.p * 100).toFixed(0)}%)
            {top.id === round.id ? '' : round.id === 'lt' ? ' — it has never seen Lithuanian, so it must pick the closest language it knows.' : ' — a miss!'}
          </span>
          <div className="tk-row" style={{ flexBasis: '100%' }}>
            <span className="muted small-note">evidence for {LANG_NAMES[top.id]}:</span>
            {top.hits.slice(0, 8).map(([g, c]) => <span key={g} className="tk" style={{ '--c': 'var(--cyan)' }}>{sp(g)}<small>{c}</small></span>)}
          </div>
          <button className="btn primary small" onClick={next}>{i === ROUNDS.length - 1 ? 'Finish' : 'Next →'}</button>
        </div>
      )}
    </div>
  )
}

/* ------------------------------------------------------------------ free lab */
function Lab() {
  const [text, setText] = useState('Hello, how are you today?')
  const [pl, setPl] = useState(null)
  const mission = useMission()
  const res = useMemo(() => classifyLang(MODEL, text), [text])
  const top = res[0]
  const shown = pl || top?.id
  const prof = useMemo(() => {
    const l = LANGS.find((x) => x.id === shown)
    return l ? profile(l.text, 10) : []
  }, [shown])
  const present = useMemo(() => new Set(Array.from({ length: Math.max(0, normLang(text).length - 2) }, (_, k) => normLang(text).slice(k, k + 3))), [text])

  useEffect(() => {
    if (top && normLang(text).trim().length >= 3 && top.p < 0.6) mission('w3-langfool')
  }, [top, text, mission])

  return (
    <div className="card">
      <h3>🔬 Language detective lab</h3>
      <p className="muted">
        Type anything — or poke the lab’s nastiest cases: ambiguous words, code-switching, similar languages, keyboard mash. The model is a naive-Bayes classifier over
        character trigrams with additive smoothing, trained on one short paragraph per language (11 languages). Mission: <b>fool it</b> (top answer under 60%).
      </p>
      <div className="presets">
        {LANG_PRESETS.map(([t, note]) => (
          <button key={t} className={`preset ${text === t ? 'on' : ''}`} onClick={() => { setText(t); setPl(null) }} title={note}>{t}</button>
        ))}
      </div>
      <textarea className="area" rows={2} value={text} onChange={(e) => { setText(e.target.value); setPl(null) }} spellCheck="false" aria-label="text to identify" />
      {res.length === 0 ? (
        <p className="muted">Type some letters…</p>
      ) : (
        <div className="bars lang-bars">
          {res.slice(0, 6).map((r, k) => (
            <button key={r.id} className={`bar-row lang-row ${shown === r.id ? 'cur' : ''} ${k === 0 ? 'top' : ''}`} onClick={() => setPl(r.id)}>
              <span>{FLAG[r.id]} {LANG_NAMES[r.id]}</span>
              <span className="bar"><span style={{ width: `${r.p * 100}%`, background: k === 0 ? 'linear-gradient(90deg,var(--cyan),var(--pink))' : 'var(--violet)' }} /></span>
              <b>{(r.p * 100).toFixed(0)}%</b>
              <small>{r.hits.length} trigrams known</small>
            </button>
          ))}
        </div>
      )}
      {shown && (
        <div className="profile">
          <div className="tok-head"><b>{FLAG[shown]} {LANG_NAMES[shown]} — “language profile”</b><span className="muted">10 most frequent character trigrams in its training text · click a bar above to compare</span></div>
          <div className="tk-row">
            {prof.map(([g, c]) => (
              <span key={g} className={`tk ${present.has(g) ? 'hit' : ''}`} style={{ '--c': present.has(g) ? 'var(--green)' : 'var(--violet)' }}>{sp(g)}<small>{c}</small></span>
            ))}
          </div>
        </div>
      )}
      <Callout kind="warn" title="When it breaks (and the lab shows it)">
        <b>Very short strings</b> (“Taxi”, “Hotel”) carry almost no trigram evidence. <b>Code switching</b> mixes two profiles in one sentence. <b>Similar languages</b> (es / pt / it)
        share many trigrams. And a classifier is <b>closed-set</b>: it always answers with one of the languages it knows — even for Lithuanian, emojis or keyboard mash.
        Too-common trigrams (“the”, “ent”) are misleading on their own; context is what clarifies them.
      </Callout>
    </div>
  )
}

export function LangId() {
  return (
    <Section id="langid" num="05" emoji="🕵️" title="Language ID by character trigrams" tagline="Fast, reliable, interpretable — the machine sees only the profile.">
      <div className="card">
        <h3>🧬 The idea</h3>
        <p>
          Every language has a <b>profile</b>: the distribution of its frequent character n-grams. Hungarian loves <code>tek eki kin</code>, English <code>the and whe</code>,
          German <code>der und die</code>, Czech <code>nýc důs věd</code>. To identify a text, compare its trigrams with each profile and pick the best fit. The same method is
          behind file-format detection (<code>libmagic</code>), and it is a cousin of the tools the lab uses (<code>py3langid</code>).
        </p>
      </div>
      <Detective />
      <Lab />
    </Section>
  )
}
