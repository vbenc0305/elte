import React, { useEffect, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { hex, bin, utf8Bytes, category } from '../lib/text.js'

const PRESETS = ['árvíz', 'ő', '日本語', '😀', '👍🏽', 'ß', 'Привет', '€']

/** Return [{bits, prefixLen}] for each UTF-8 byte of a code point. */
function utf8Layout(cp) {
  const bytes = utf8Bytes(String.fromCodePoint(cp))
  return bytes.map((b, i) => {
    const prefix = bytes.length === 1 ? 1 : i === 0 ? bytes.length + 1 : 2
    return { bits: bin(b), prefix }
  })
}

function utf16Of(cp) {
  if (cp <= 0xffff) return [cp]
  const v = cp - 0x10000
  return [0xd800 + (v >> 10), 0xdc00 + (v & 0x3ff)]
}

function CharCard({ ch, be }) {
  const cp = ch.codePointAt(0)
  const layout = utf8Layout(cp)
  const u16 = utf16Of(cp)
  const cat = category(ch)
  const u16bytes = u16.flatMap((u) => (be ? [u >> 8, u & 255] : [u & 255, u >> 8]))
  return (
    <div className="ucard">
      <div className="ucard-head">
        <span className="ucard-ch">{/^\p{Mn}$/u.test(ch) ? `◌${ch}` : ch}</span>
        <div>
          <b>U+{hex(cp, 4)}</b>
          <small>{cat.code} · {cat.name}</small>
        </div>
      </div>
      <div className="ucard-row">
        <span className="tag">UTF-8</span>
        <div className="u8">
          {layout.map((l, i) => (
            <span key={i} className="u8-byte">
              <i>{l.bits.slice(0, l.prefix)}</i>
              {l.bits.slice(l.prefix)}
              <small>{hex(parseInt(l.bits, 2))}</small>
            </span>
          ))}
        </div>
      </div>
      <div className="ucard-row">
        <span className="tag">UTF-16 {be ? 'BE' : 'LE'}</span>
        <div className="hexline">
          {u16bytes.map((b, i) => (
            <span key={i}>{hex(b)}</span>
          ))}
          {u16.length === 2 && <em>surrogate pair</em>}
        </div>
      </div>
      <div className="ucard-row">
        <span className="tag">UTF-32 {be ? 'BE' : 'LE'}</span>
        <div className="hexline">
          {(be ? [cp >> 24, (cp >> 16) & 255, (cp >> 8) & 255, cp & 255] : [cp & 255, (cp >> 8) & 255, (cp >> 16) & 255, cp >> 24]).map((b, i) => (
            <span key={i}>{hex(b)}</span>
          ))}
        </div>
      </div>
    </div>
  )
}

export function Utf8Explorer() {
  const [text, setText] = useState('aő日😀')
  const [be, setBe] = useState(true)
  const mission = useMission()
  const chars = Array.from(text)
  const astral = chars.some((c) => c.codePointAt(0) > 0xffff)
  useEffect(() => {
    if (astral) mission('utf8-emoji')
  }, [astral, mission])

  const sizes = [
    { k: 'UTF-8', n: chars.reduce((a, c) => a + utf8Bytes(c).length, 0), note: 'ASCII-compatible ✅', color: '#36e2ff' },
    { k: 'UTF-16', n: chars.reduce((a, c) => a + (c.codePointAt(0) > 0xffff ? 4 : 2), 0), note: 'Not ASCII-compatible', color: '#7c5cff' },
    { k: 'UTF-32', n: chars.length * 4, note: 'Fully indexable', color: '#ff6bd6' },
  ]
  const max = Math.max(...sizes.map((s) => s.n), 1)

  return (
    <Section id="unicode" num="06" emoji="🌍" title="Unicode & UTF-8 explorer" tagline="Separate the character from its representation — then pick a representation.">
      <div className="grid-3">
        <div className="mini"><b>Code point</b><span>The unique ID of a character, e.g. U+0151 for ő.</span></div>
        <div className="mini"><b>Glyph</b><span>What you see. Many glyphs can be one character, and vice-versa.</span></div>
        <div className="mini"><b>Encoding</b><span>How the code point is stored as bytes: UTF-8, -16 or -32.</span></div>
      </div>

      <div className="card">
        <input className="wide" value={text} onChange={(e) => setText(e.target.value)} spellCheck="false" />
        <div className="btn-row">
          {PRESETS.map((p) => (
            <button key={p} className="btn small" onClick={() => setText(p)}>{p}</button>
          ))}
          <button className={`btn small toggle ${be ? 'on' : ''}`} onClick={() => setBe(!be)}>
            Byte order: {be ? 'big-endian' : 'little-endian'}
          </button>
        </div>
        <p className="mission-hint">🎯 Mission: inspect a character beyond U+FFFF — try 😀.</p>

        <div className="ucards">
          {chars.slice(0, 12).map((c, i) => (
            <CharCard key={i} ch={c} be={be} />
          ))}
        </div>
        {chars.length > 12 && <small className="muted">…showing the first 12 of {chars.length} code points.</small>}

        <h4>Space used</h4>
        <div className="bars">
          {sizes.map((s) => (
            <div className="bar-row" key={s.k}>
              <span>{s.k}</span>
              <div className="bar"><div style={{ width: `${(s.n / max) * 100}%`, background: s.color }} /></div>
              <b>{s.n} B</b>
              <small>{s.note}</small>
            </div>
          ))}
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3>UTF-8 recipe</h3>
          <table className="recipe">
            <tbody>
              <tr><td>U+0000–007F</td><td><code><i>0</i>xxxxxxx</code></td></tr>
              <tr><td>U+0080–07FF</td><td><code><i>110</i>xxxxx <i>10</i>xxxxxx</code></td></tr>
              <tr><td>U+0800–FFFF</td><td><code><i>1110</i>xxxx <i>10</i>xxxxxx <i>10</i>xxxxxx</code></td></tr>
              <tr><td>U+10000–10FFFF</td><td><code><i>11110</i>xxx <i>10</i>xxxxxx <i>10</i>xxxxxx <i>10</i>xxxxxx</code></td></tr>
            </tbody>
          </table>
          <small className="muted">Highlighted bits are the structure; the rest carry the code point.</small>
        </div>
        <div className="card">
          <h3>Wide vs. multi-byte</h3>
          <ul className="plain">
            <li><b>UTF-16 / UTF-32</b>: 2 / 4 byte units. Index-able and easy to manipulate, but waste space and break ASCII compatibility. Byte order must be defined.</li>
            <li><b>UTF-8</b>: saves space, converts efficiently to wide forms and back, and is ASCII compatible → now the primary format.</li>
          </ul>
          <p className="endian">“SUOY BDIA NE-GI NAID?” ⟲ “YOUS AIDB IG-EN DIAN?” → <i>YOU SAID BIG-ENDIAN?</i></p>
        </div>
      </div>

      <Callout kind="story" title="Emoji are language too">
        2010 emoji arrive · 2012 users give them slang meanings · 2015 modifiers (sex, skin tone) — try <button className="linklike" onClick={() => setText('👍🏽')}>👍🏽</button> and see it's two code points · 2022 the carrot 🥕 becomes a symbol in anti-vax groups.
      </Callout>
    </Section>
  )
}
