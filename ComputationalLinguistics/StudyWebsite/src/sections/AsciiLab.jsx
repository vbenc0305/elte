import React, { useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { bin, hex, controlName, visibleChar, decodeBytes } from '../lib/text.js'

const isLetter = (n) => (n >= 65 && n <= 90) || (n >= 97 && n <= 122)

function describe(v) {
  const ctl = controlName(v)
  if (ctl) return { glyph: visibleChar(v), note: `Control character ${ctl}` }
  if (v === 32) return { glyph: '␣', note: 'SPACE — also the case-folding bit on its own!' }
  if (v < 128) return { glyph: String.fromCharCode(v), note: 'Printable ASCII — means the same everywhere' }
  return { glyph: decodeBytes([v], 'latin1'), note: 'Not ASCII! Its meaning depends on the codepage (see next section)' }
}

export function AsciiLab() {
  const [v, setV] = useState(65)
  const [text, setText] = useState('Hello World')
  const mission = useMission()
  const d = describe(v)

  const flip = (bit) => {
    const nv = v ^ (1 << bit)
    if (bit === 5 && isLetter(v) && isLetter(nv)) mission('ascii-flip')
    setV(nv)
  }

  const xored = Array.from(text).map((ch) => {
    const c = ch.codePointAt(0)
    return c < 128 ? { from: ch, to: c ^ 0x20 } : { from: ch, to: null }
  })
  const onText = (e) => {
    setText(e.target.value)
    if (e.target.value.includes(' ')) mission('ascii-xor')
  }

  return (
    <Section id="ascii" num="02" emoji="🔧" title="ASCII bit lab" tagline="7 bits, 128 codes — and a famous trick hiding in bit 5.">
      <div className="card">
        <div className="bit-row">
          {[7, 6, 5, 4, 3, 2, 1, 0].map((i) => {
            const on = (v >> i) & 1
            return (
              <button key={i} className={`bit ${on ? 'on' : ''} ${i === 5 ? 'special' : ''} ${i === 7 ? 'free' : ''}`} onClick={() => flip(i)} aria-label={`bit ${i}`}>
                <b>{on}</b>
                <small>bit {i}</small>
                {i === 5 && <em>0x20</em>}
                {i === 7 && <em>not ASCII</em>}
              </button>
            )
          })}
        </div>
        <div className="ascii-out">
          <div className="glyph-big" key={v}>{d.glyph}</div>
          <div className="ascii-facts">
            <div><span>Decimal</span><b>{v}</b></div>
            <div><span>Hex</span><b>0x{hex(v)}</b></div>
            <div><span>Binary</span><b>{bin(v).replace(/(\d{4})(\d{4})/, '$1 $2')}</b></div>
          </div>
        </div>
        <p className="muted">{d.note}</p>
        <div className="btn-row">
          <button className="btn primary" onClick={() => flip(5)}>✨ Flip bit 5 (0x20)</button>
          <button className="btn" onClick={() => setV(v ^ 0x80)}>Flip the 8th bit 😈</button>
          <button className="btn" onClick={() => setV(65)}>Reset to “A”</button>
        </div>
        <p className="mission-hint">🎯 Mission: turn a letter into its opposite case with a single flip.</p>
      </div>

      <div className="card">
        <h3>The case-folding table</h3>
        <p className="muted">
          Every upper/lower pair differs in <b>exactly one bit</b>. Click a letter to load it above.
        </p>
        <div className="pair-grid">
          {Array.from({ length: 26 }, (_, i) => 65 + i).map((c) => (
            <button key={c} className={`pair ${v === c || v === c + 32 ? 'on' : ''}`} onClick={() => setV(c)}>
              <span>{String.fromCharCode(c)}{String.fromCharCode(c + 32)}</span>
              <small>{bin(c).slice(0, 2)}<i>{bin(c)[2]}</i>{bin(c).slice(3)}<br />{bin(c + 32).slice(0, 2)}<i>{bin(c + 32)[2]}</i>{bin(c + 32).slice(3)}</small>
            </button>
          ))}
        </div>
      </div>

      <div className="card">
        <h3>🧪 XOR with 0x20 — the "SHOUT" machine</h3>
        <input className="wide" value={text} onChange={onText} spellCheck="false" />
        <div className="xor-row">
          {xored.map((x, i) => (
            <div key={i} className={`xor-cell ${x.to !== null && x.to < 32 ? 'ctl' : ''}`}>
              <span>{x.from === ' ' ? '␣' : x.from}</span>
              <i>↓</i>
              <b>{x.to === null ? '—' : visibleChar(x.to)}</b>
              <small>{x.to === null ? 'non-ASCII' : x.to < 32 ? controlName(x.to) : '\u00a0'}</small>
            </div>
          ))}
        </div>
        <p className="mission-hint">🎯 Mission: include a space in the text — what does it become?</p>
      </div>

      <Callout kind="fun" title="Coincidence?">
        ASCII was designed so that flipping bit 5 corresponds exactly to the <b>Shift</b> pairing on a US keyboard.
        It also means a space (0x20) XOR 0x20 becomes <b>NUL</b> — a classic source of bugs in "clever" bit tricks.
      </Callout>
    </Section>
  )
}
