import React, { useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'

function computeEditMatrix(a, b, damerau) {
  const m = a.length
  const n = b.length
  const dp = Array.from({ length: m + 1 }, () => Array(n + 1).fill(0))
  const op = Array.from({ length: m + 1 }, () => Array(n + 1).fill(''))

  for (let i = 0; i <= m; i++) {
    dp[i][0] = i
    if (i > 0) op[i][0] = 'del'
  }
  for (let j = 0; j <= n; j++) {
    dp[0][j] = j
    if (j > 0) op[0][j] = 'ins'
  }

  for (let i = 1; i <= m; i++) {
    for (let j = 1; j <= n; j++) {
      const cost = a[i - 1] === b[j - 1] ? 0 : 1
      let best = dp[i - 1][j - 1] + cost
      let bestOp = cost === 0 ? 'ok' : 'sub'

      if (dp[i - 1][j] + 1 < best) {
        best = dp[i - 1][j] + 1
        bestOp = 'del'
      }
      if (dp[i][j - 1] + 1 < best) {
        best = dp[i][j - 1] + 1
        bestOp = 'ins'
      }
      if (damerau && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) {
        const trans = dp[i - 2][j - 2] + 1
        if (trans < best) {
          best = trans
          bestOp = 'swap'
        }
      }
      dp[i][j] = best
      op[i][j] = bestOp
    }
  }

  // Backtrace optimal path
  const path = new Set()
  const steps = []
  let i = m
  let j = n
  while (i > 0 || j > 0) {
    path.add(`${i},${j}`)
    const curOp = op[i][j]
    if (curOp === 'swap') {
      steps.push({ type: 'swap', label: `swap '${a[i - 2]}${a[i - 1]}' → '${b[j - 2]}${b[j - 1]}'` })
      i -= 2
      j -= 2
    } else if (curOp === 'ok') {
      steps.push({ type: 'ok', label: `keep '${a[i - 1]}'` })
      i -= 1
      j -= 1
    } else if (curOp === 'sub') {
      steps.push({ type: 'sub', label: `sub '${a[i - 1]}' → '${b[j - 1]}'` })
      i -= 1
      j -= 1
    } else if (curOp === 'del') {
      steps.push({ type: 'del', label: `del '${a[i - 1]}'` })
      i -= 1
    } else {
      steps.push({ type: 'ins', label: `ins '${b[j - 1]}'` })
      j -= 1
    }
  }
  path.add('0,0')
  steps.reverse()

  return { dp, op, path, steps, dist: dp[m][n] }
}

const EDIT_PRESETS = [
  ['teh', 'the', 'Adjacent transposition: Damerau = 1, Levenshtein = 2!'],
  ['recieve', 'receive', 'Classic "ie/ei" swap: Damerau saves an edit.'],
  ['házakbann', 'házakban', 'Doubled consonant typo from lab4.py.'],
  ['runing', 'running', 'Missing double letter (1 insertion).'],
  ['kitten', 'sitting', 'Classic textbook example (3 edits).'],
]

const NOISY_CASES = [
  {
    id: 'housess',
    lang: 'EN',
    left: 'the',
    typo: 'housess',
    right: 'are small',
    kind: 'non-word',
    candidates: [
      { word: 'houses', dist: 1, logp: -1.42, winner: true },
      { word: 'house', dist: 2, logp: -4.85, winner: false },
      { word: 'hostess', dist: 2, logp: -6.10, winner: false },
    ],
    explain: 'Hunspell proposes edit-distance-1/2 candidates; the 5-gram LM sees "the houses are small" and picks "houses".',
  },
  {
    id: 'runing',
    lang: 'EN',
    left: 'they are',
    typo: 'runing',
    right: '',
    kind: 'non-word',
    candidates: [
      { word: 'running', dist: 1, logp: -1.65, winner: true },
      { word: 'ruining', dist: 1, logp: -4.92, winner: false },
      { word: 'tuning', dist: 1, logp: -5.30, winner: false },
    ],
    explain: 'All three candidates have edit distance 1, so Hunspell alone cannot rank them. Context ("they are ___") breaks the tie!',
  },
  {
    id: 'hazakbann',
    lang: 'HU',
    left: 'a',
    typo: 'házakbann',
    right: 'lakunk',
    kind: 'non-word',
    candidates: [
      { word: 'házakban', dist: 1, logp: -1.38, winner: true },
      { word: 'házaknak', dist: 3, logp: -3.74, winner: false },
      { word: 'házakból', dist: 3, logp: -4.11, winner: false },
    ],
    explain: 'Same noisy-channel pipeline in Hungarian: Hunspell generates valid inflected forms, KenLM scores the 5-gram.',
  },
  {
    id: 'runned',
    lang: 'EN',
    left: 'he',
    typo: 'runned',
    right: 'fast',
    kind: 'blind-spot',
    candidates: [
      { word: 'ruined', dist: 1, logp: -4.40, winner: false },
      { word: 'runner', dist: 1, logp: -5.12, winner: false },
      { word: 'tuned', dist: 2, logp: -5.85, winner: false },
    ],
    explain: 'Hunspell blind spot from lab4.py! The intended word is irregular "ran", which is 3+ edits away from "runned" — so Hunspell never even suggests it!',
  },
  {
    id: 'two',
    lang: 'EN',
    left: 'I went',
    typo: 'two',
    right: 'the shop',
    kind: 'real-word',
    candidates: [
      { word: 'two', dist: 0, logp: -5.45, winner: false },
      { word: 'to', dist: 1, logp: -1.12, winner: true },
      { word: 'too', dist: 1, logp: -4.70, winner: false },
    ],
    explain: 'Real-word error! A dictionary lookup says "two" ✓ is valid. Only a context model (n-gram or LLM) notices "went two the shop" is broken.',
  },
]

export function SpellLab() {
  const mission = useMission()
  const [src, setSrc] = useState('teh')
  const [tgt, setTgt] = useState('the')
  const [damerau, setDamerau] = useState(true)
  const [seenModes, setSeenModes] = useState(() => new Set(['damerau']))

  const a = src.slice(0, 12)
  const b = tgt.slice(0, 12)
  const lev = useMemo(() => computeEditMatrix(a, b, false), [a, b])
  const dam = useMemo(() => computeEditMatrix(a, b, true), [a, b])
  const active = damerau ? dam : lev

  const toggleDamerau = (val) => {
    setDamerau(val)
    const next = new Set(seenModes)
    next.add(val ? 'damerau' : 'lev')
    setSeenModes(next)
    if (next.size === 2 && dam.dist < lev.dist) mission('w4-damerau')
  }

  // Noisy channel state
  const [caseIdx, setCaseIdx] = useState(0)
  const [scored, setScored] = useState(() => new Set())
  const curCase = NOISY_CASES[caseIdx]
  const isScored = scored.has(curCase.id)

  const scoreCase = () => {
    const next = new Set(scored)
    next.add(curCase.id)
    setScored(next)
    if (next.size >= 3 && next.has('runned')) mission('w4-noisy')
  }

  return (
    <Section
      id="spell"
      num="01"
      emoji="⌨️"
      title="Spell checking &amp; the noisy channel"
      tagline="Edit distance generates candidates; context models rank them — and real-word errors fool dictionaries."
    >
      <div className="card">
        <h3>Levenshtein vs. Damerau–Levenshtein</h3>
        <p className="muted">
          Levenshtein counts <b>insertions</b>, <b>deletions</b>, and <b>substitutions</b>. Damerau–Levenshtein adds{' '}
          <b>adjacent transpositions</b> (like <code>teh → the</code>), which account for ~80% of human keyboard typos.
        </p>

        <div className="duo">
          <div>
            <span className="field-label">Typed (source)</span>
            <input value={src} onChange={(e) => setSrc(e.target.value)} maxLength={12} spellCheck="false" />
          </div>
          <div>
            <span className="field-label">Target (dictionary)</span>
            <input value={tgt} onChange={(e) => setTgt(e.target.value)} maxLength={12} spellCheck="false" />
          </div>
        </div>

        <div className="btn-row">
          {EDIT_PRESETS.map(([s, t, note]) => (
            <button
              key={`${s}-${t}`}
              className={`btn small toggle ${src === s && tgt === t ? 'on' : ''}`}
              onClick={() => { setSrc(s); setTgt(t) }}
              title={note}
            >
              {s} → {t}
            </button>
          ))}
        </div>

        <div className="btn-row">
          <button className={`btn small toggle ${!damerau ? 'on' : ''}`} onClick={() => toggleDamerau(false)}>
            Levenshtein: <b>{lev.dist}</b>
          </button>
          <button className={`btn small toggle ${damerau ? 'on' : ''}`} onClick={() => toggleDamerau(true)}>
            Damerau–Levenshtein: <b>{dam.dist}</b>
          </button>
          {dam.dist < lev.dist && (
            <span className="pill good">⚡ Transposition saved {lev.dist - dam.dist} edit!</span>
          )}
        </div>

        <div className="dp-wrap">
          <table className="dp-table">
            <thead>
              <tr>
                <th />
                <th>ε</th>
                {Array.from(b).map((ch, j) => (
                  <th key={j}>{ch}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {active.dp.map((row, i) => (
                <tr key={i}>
                  <th>{i === 0 ? 'ε' : a[i - 1]}</th>
                  {row.map((val, j) => {
                    const onPath = active.path.has(`${i},${j}`)
                    const cellOp = active.op[i][j]
                    return (
                      <td
                        key={j}
                        className={`${onPath ? 'on-path' : ''} ${cellOp === 'swap' && onPath ? 'swap-cell' : ''}`}
                        title={cellOp ? `op: ${cellOp}` : 'start'}
                      >
                        {val}
                      </td>
                    )
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="tk-row">
          {active.steps.map((st, idx) => (
            <span
              key={idx}
              className="tk"
              style={{
                '--c':
                  st.type === 'ok'
                    ? '#5cff9d'
                    : st.type === 'swap'
                      ? '#ffd23f'
                      : st.type === 'sub'
                        ? '#ff6bd6'
                        : '#36e2ff',
              }}
            >
              {st.label}
            </span>
          ))}
        </div>
        <p className="mission-hint">🎯 Mission: try <code>teh → the</code> and toggle between Levenshtein and Damerau–Levenshtein (+15 XP).</p>
      </div>

      <div className="card">
        <h3>The Noisy Channel: Hunspell + 5-gram KenLM</h3>
        <p className="muted">
          <code>argmax_w P(w | typo) = argmax_w P(typo | w) · P(w | context)</code>. Hunspell supplies candidates close in edit distance;
          a 5-gram KenLM scores how well each fits the sentence.
        </p>

        <div className="btn-row">
          {NOISY_CASES.map((c, idx) => (
            <button
              key={c.id}
              className={`btn small toggle ${caseIdx === idx ? 'on' : ''}`}
              onClick={() => setCaseIdx(idx)}
            >
              {c.lang} · {c.typo} {scored.has(c.id) ? '✓' : ''}
            </button>
          ))}
        </div>

        <div className="mystery">
          <span className="tag">{curCase.kind === 'real-word' ? 'real-word error' : curCase.kind === 'blind-spot' ? 'Hunspell blind spot' : 'non-word typo'}</span>
          <p className="noisy-sent">
            {curCase.left} <mark className="typo-mark">{curCase.typo}</mark> {curCase.right}
          </p>
        </div>

        <button className="btn primary" onClick={scoreCase}>
          {isScored ? '✓ Scored with 5-gram LM' : '📡 Score candidates with 5-gram LM'}
        </button>

        {isScored && (
          <div className="lang-bars">
            {curCase.candidates.map((cand) => {
              const pct = Math.max(8, Math.min(100, Math.round((cand.logp + 7) * 16)))
              return (
                <div key={cand.word} className={`lang-row ${cand.winner ? 'top' : ''}`}>
                  <span>
                    <code>{cand.word}</code> {cand.winner ? '🏆' : ''}
                  </span>
                  <div className="bar">
                    <div
                      style={{
                        width: `${pct}%`,
                        background: cand.winner ? 'var(--green)' : 'var(--violet)',
                      }}
                    />
                  </div>
                  <span className="mono">{cand.logp.toFixed(2)}</span>
                  <small>edit dist = {cand.dist}</small>
                </div>
              )
            })}
            <Callout kind={curCase.kind === 'blind-spot' ? 'warn' : 'tip'} title={curCase.kind === 'blind-spot' ? 'Why Hunspell missed it' : 'Noisy channel verdict'}>
              {curCase.explain}
            </Callout>
          </div>
        )}
        <p className="mission-hint">
          🎯 Mission: score at least 3 cases including <code>he runned fast</code> to unlock +15 XP ({scored.size}/3 scored).
        </p>
      </div>
    </Section>
  )
}
