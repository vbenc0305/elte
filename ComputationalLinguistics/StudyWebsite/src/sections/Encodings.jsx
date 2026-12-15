import React, { useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { ENCODINGS, ALL_ENCODINGS, decodeBytes, encodeText, encById, hex } from '../lib/text.js'

const JUMPS = [
  { b: 0x41, label: 'A (ASCII)' },
  { b: 0xe1, label: 'á?' },
  { b: 0xf5, label: 'ő?' },
  { b: 0xfb, label: 'ű?' },
  { b: 0xc0, label: '0xC0' },
]

export function Codepages() {
  const [b, setB] = useState(0xe1)
  const mission = useMission()
  const rows = ENCODINGS.map((e) => ({ e, ch: decodeBytes([b], e.id) }))
  const unique = new Set(rows.map((r) => r.ch)).size
  const latin2 = rows.find((r) => r.e.id === 'latin2').ch

  const set = (n) => {
    setB(n)
    const l2 = decodeBytes([n], 'latin2')
    if (l2 === 'ő' || l2 === 'ű') mission('codepage-hu')
  }

  return (
    <Section id="codepages" num="03" emoji="🥘" title="Codepage chaos" tagline="One byte, many meanings: the 8th bit became a free-for-all.">
      <div className="card">
        <div className="cp-top">
          <div className="cp-byte">
            <span>byte</span>
            <b>0x{hex(b)}</b>
            <small>{b.toString(2).padStart(8, '0')}</small>
          </div>
          <div className="cp-slider">
            <input type="range" min="33" max="255" value={b} onChange={(e) => set(Number(e.target.value))} aria-label="byte value" />
            <div className="btn-row">
              {JUMPS.map((j) => (
                <button key={j.b} className="btn small" onClick={() => set(j.b)}>
                  {j.label}
                </button>
              ))}
            </div>
          </div>
          <div className={`cp-verdict ${unique === 1 ? 'good' : 'bad'}`}>
            {unique === 1 ? (
              <>✅ All {ENCODINGS.length} tables agree</>
            ) : (
              <>
                😵 <b>{unique}</b> different characters
              </>
            )}
          </div>
        </div>

        <div className="cp-grid">
          {rows.map(({ e, ch }) => (
            <div key={e.id} className={`cp-cell ${ch === 'ő' || ch === 'ű' ? 'hu' : ''}`}>
              <span className="cp-ch">{ch.length ? (ch.trim() ? ch : visibleChar(ch.charCodeAt(0))) : '·'}</span>
              <span className="cp-name">{e.label}</span>
              <span className="cp-region">{e.region}</span>
            </div>
          ))}
        </div>
        <p className="mission-hint">
          🎯 Mission: find the byte where <b>ISO 8859-2</b> shows <b>ő</b> or <b>ű</b>
          {latin2 === 'ő' || latin2 === 'ű' ? ' — found it! 🎉' : ' (hint: use the buttons)'}
        </p>
      </div>

      <div className="grid-2">
        <Callout kind="warn" title="Why this broke documents">
          Only the <code>0XXXXXXX</code> half means the same in every table. You cannot use the <code>1XXXXXXX</code> half of
          different codepages in one document, so accented letters of different languages cannot be mixed.
        </Callout>
        <Callout kind="story" title="The 8-bit families">
          <b>ISO 8859-*</b>, <b>Windows</b> (CP125x), <b>IBM / DOS</b> (CP8xx) and <b>Mac</b> — plus Unix <b>KOI8-R/U</b> for Cyrillic.
          Even for Russian there were four+ incompatible tables!
        </Callout>
      </div>
    </Section>
  )
}

/* ------------------------------------------------------------------ Mojibake */

const WORD = 'árvíztűrőtükörfúrógép'
const SELECT_ENCS = ALL_ENCODINGS.filter((e) => ['utf8', 'latin1', 'latin2', 'cp1250', 'cp1251', 'koi8r'].includes(e.id))

const CASES = [
  { id: 'moji-1', text: WORD, written: 'utf8', read: 'latin1', hint: 'Every accented letter turned into 2 junk characters.' },
  { id: 'moji-2', text: WORD, written: 'latin2', read: 'latin1', hint: 'Only ő and ű broke — the rest of the accents survived.' },
  { id: 'moji-3', text: 'Привет, мир!', written: 'cp1251', read: 'latin1', hint: 'Russian turned into accented Latin letters.' },
]
const run = (text, w, r) => decodeBytes(encodeText(text, w).bytes, r)

function Select({ value, onChange, label }) {
  return (
    <label className="sel">
      <span>{label}</span>
      <select value={value} onChange={(e) => onChange(e.target.value)}>
        {SELECT_ENCS.map((e) => (
          <option key={e.id} value={e.id}>
            {e.label}
          </option>
        ))}
      </select>
    </label>
  )
}

function Detective() {
  const [guess, setGuess] = useState({})
  const [solved, setSolved] = useState({})
  const mission = useMission()
  const broken = useMemo(() => CASES.map((c) => run(c.text, c.written, c.read)), [])

  const check = (i) => {
    const c = CASES[i]
    const g = guess[c.id] || { w: 'utf8', r: 'utf8' }
    const ok = run(c.text, g.w, g.r) === broken[i]
    setSolved((s) => ({ ...s, [c.id]: ok ? 'ok' : 'no' }))
    if (ok) mission(c.id)
  }
  const upd = (id, k, v) => setGuess((g) => ({ ...g, [id]: { w: 'utf8', r: 'utf8', ...g[id], [k]: v } }))

  return (
    <div className="card">
      <h3>🕵️ Mojibake detective</h3>
      <p className="muted">
        Each text below was broken by encoding it one way and reading it another. Choose the pair that reproduces the damage.
      </p>
      {CASES.map((c, i) => {
        const g = guess[c.id] || { w: 'utf8', r: 'utf8' }
        return (
          <div className={`case ${solved[c.id] === 'ok' ? 'solved' : ''}`} key={c.id}>
            <div className="case-text">
              <span className="case-n">#{i + 1}</span>
              <span className="broken">{broken[i]}</span>
            </div>
            <small className="muted">Hint: {c.hint}</small>
            <div className="case-controls">
              <Select label="Written as" value={g.w} onChange={(v) => upd(c.id, 'w', v)} />
              <Select label="…but read as" value={g.r} onChange={(v) => upd(c.id, 'r', v)} />
              <button className="btn primary" onClick={() => check(i)}>Check</button>
              <span className={`verdict ${solved[c.id]}`}>
                {solved[c.id] === 'ok' ? `✅ Solved! Original: “${c.text}”` : solved[c.id] === 'no' ? '❌ Not quite — try again' : ''}
              </span>
            </div>
          </div>
        )
      })}
    </div>
  )
}

export function Mojibake() {
  const [text, setText] = useState(WORD)
  const [w, setW] = useState('utf8')
  const [r, setR] = useState('latin1')
  const { bytes, lost } = useMemo(() => encodeText(text, w), [text, w])
  const out = decodeBytes(bytes, r)
  const back = decodeBytes(encodeText(out, r).bytes, w)
  const reversible = back === text && lost.length === 0

  return (
    <Section id="mojibake" num="04" emoji="🧟" title="Mojibake lab" tagline="Where there is conversion, there are conversion errors.">
      <div className="card">
        <input className="wide" value={text} onChange={(e) => setText(e.target.value)} spellCheck="false" />
        <div className="case-controls">
          <Select label="Bytes written as" value={w} onChange={setW} />
          <button className="btn" onClick={() => { setW(r); setR(w) }} title="swap">⇄</button>
          <Select label="Bytes read as" value={r} onChange={setR} />
        </div>
        <div className="btn-row">
          <button className="btn small" onClick={() => { setText(WORD); setW('utf8'); setR('latin1') }}>UTF-8 → Latin-1 (classic mojibake)</button>
          <button className="btn small" onClick={() => { setText(WORD); setW('latin2'); setR('latin1') }}>Latin-2 → Latin-1 (ő ű break)</button>
          <button className="btn small" onClick={() => { setText('Привет'); setW('cp1251'); setR('latin1') }}>Cyrillic → Latin-1</button>
        </div>
        <div className="bytes-line">
          {bytes.slice(0, 48).map((x, i) => (
            <span key={i} className={x > 127 ? 'hi' : ''}>{hex(x)}</span>
          ))}
          {bytes.length > 48 && <span>…</span>}
        </div>
        <div className="mojibake-out">
          <span className="label">Result</span>
          <span className={out === text ? 'ok' : 'broken'}>{out || '∅'}</span>
        </div>
        <div className={`fix ${reversible ? 'good' : 'bad'}`}>
          {out === text
            ? '✅ Perfect: no damage.'
            : reversible
              ? `🩹 Reversible! The bytes are intact — only the interpretation changed. Re-encode as ${encById(r).label} and decode as ${encById(w).label}.`
              : `☠️ Destructive: ${lost.length ? `“${lost.join('')}” cannot be represented (became ?)` : 'some bytes are invalid in the target encoding (� is permanent)'}.`}
        </div>
      </div>
      <Detective />
      <Callout kind="tip" title="Key idea">
        The <b>bytes</b> stay the same between encode and decode — only the <b>interpretation</b> changes. That is why many
        mojibake errors are reversible, while <code>ignore</code> and <code>replace</code> error handlers destroy information.
      </Callout>
    </Section>
  )
}
