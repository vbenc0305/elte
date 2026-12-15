import React, { useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'

const DEFAULT = 'A Á ő Ű B e a ny gy z k 4 13'
const MODES = [
  { id: 'binary', label: 'Binary (C locale)', emoji: '⚡', note: 'Compare the first byte, move on only on equality. Fastest sorting.' },
  { id: 'hu', label: 'Hungarian (hu_HU)', emoji: '🇭🇺', note: 'Language-native order: accents, digraphs (gy, ny, sz, ...). Slower due to the extra rules.' },
  { id: 'en', label: 'English', emoji: '🇬🇧', note: 'Accents sort next to their base letter; digraphs are just two letters.' },
  { id: 'sv', label: 'Swedish', emoji: '🇸🇪', note: 'å, ä, ö come after z!' },
]
const ROW = 46

export function Collation() {
  const [input, setInput] = useState(DEFAULT)
  const [mode, setMode] = useState('binary')
  const mission = useMission()
  const words = useMemo(() => input.split(/[\s,]+/).filter(Boolean).slice(0, 24), [input])

  const sorted = useMemo(() => {
    const arr = [...words]
    if (mode === 'binary') return arr.sort((a, b) => (a < b ? -1 : a > b ? 1 : 0))
    const col = new Intl.Collator(mode)
    return arr.sort(col.compare)
  }, [words, mode])

  const pos = new Map()
  const used = new Map()
  sorted.forEach((w, i) => {
    const n = used.get(w) || 0
    used.set(w, n + 1)
    pos.set(`${w}#${n}`, i)
  })
  const seen = new Map()
  const items = words.map((w) => {
    const n = seen.get(w) || 0
    seen.set(w, n + 1)
    return { key: `${w}#${n}`, w, i: pos.get(`${w}#${n}`) }
  })
  const cur = MODES.find((m) => m.id === mode)

  const pick = (id) => {
    setMode(id)
    if (id === 'hu') mission('collation')
  }

  return (
    <Section id="collation" num="08" emoji="🔤" title="Sorting & locales" tagline="Alphabetical order is a cultural setting, not a law of nature.">
      <div className="card">
        <div className="btn-row">
          {MODES.map((m) => (
            <button key={m.id} className={`btn toggle ${mode === m.id ? 'on' : ''}`} onClick={() => pick(m.id)}>
              {m.emoji} {m.label}
            </button>
          ))}
        </div>
        <p className="muted">{cur.note}</p>
        <div className="sort-list" style={{ height: items.length * ROW }}>
          {items.map((it) => (
            <div key={it.key} className="sort-item" style={{ transform: `translateY(${it.i * ROW}px)` }}>
              <span className="sort-rank">{it.i + 1}</span>
              <b>{it.w}</b>
            </div>
          ))}
        </div>
        <label className="field-label">Your own words (space or comma separated)</label>
        <input className="wide" value={input} onChange={(e) => setInput(e.target.value)} spellCheck="false" />
        <p className="mission-hint">🎯 Mission: switch to the Hungarian locale and watch the digraphs <code>gy</code> and <code>ny</code> move.</p>
      </div>

      <div className="grid-2">
        <Callout kind="warn" title="Locale even affects regex!">
          <code>echo "egészen" | grep "[p-t]"</code> highlights only <b>s</b> under <code>C.UTF-8</code>, but the whole digraph <b>sz</b> under
          <code> hu_HU.UTF-8</code> — because the Hungarian alphabet goes <i>… p, q, r, s, sz, t, ty …</i>
        </Callout>
        <Callout kind="tip" title="Python note">
          <code>sorted(words)</code> is the bitwise order. For native order use <code>locale.setlocale(...)</code> and
          <code> key=locale.strxfrm</code> — the extra rules make it slower.
        </Callout>
      </div>
    </Section>
  )
}
