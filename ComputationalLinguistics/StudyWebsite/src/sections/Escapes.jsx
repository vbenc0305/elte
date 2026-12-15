import React, { useState } from 'react'
import { Section, Callout, CopyChip } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { escapers, unescapeAny, asciiEncode } from '../lib/text.js'

const SAMPLE = 'árvíztűrő 😀'

const HALL = [
  ['á', "a'", "\\'a", 'aa', 'a1', '&aacute;'],
  ['é', "e'", "\\'e", 'ee', 'e1', '&eacute;'],
  ['í', "i'", "\\'i", 'ii', 'i1', '&iacute;'],
  ['ó', "o'", "\\'o", 'oo', 'o1', '&oacute;'],
  ['ö', 'o:', '\\"o', 'oe', 'o2', '&ouml;'],
  ['ő', 'o"', '\\H{o}', 'ooe', 'o3', '&odblac;'],
  ['ü', 'u:', '\\"u', 'ue', 'u2', '&uuml;'],
  ['ű', 'u"', '\\H{u}', 'uue', 'u3', '&udblac;'],
]

const HANDLERS = [
  { id: 'xmlcharrefreplace', destructive: false, py: '"xmlcharrefreplace"' },
  { id: 'backslashreplace', destructive: false, py: '"backslashreplace"' },
  { id: 'ignore', destructive: true, py: '"ignore"' },
  { id: 'replace', destructive: true, py: '"replace"' },
]

export function Escapes() {
  const [text, setText] = useState(SAMPLE)
  const [raw, setRaw] = useState('&#369;r&#337; %C5%B1 \\u00e1 \\xc3\\xa1')
  const mission = useMission()
  const decoded = unescapeAny(raw)
  const [hot, setHot] = useState(null)

  return (
    <Section id="escapes" num="05" emoji="🎭" title="Escape workshop" tagline="Afterthoughts that make ASCII-only channels speak every language.">
      <div className="card">
        <label className="field-label">Your text</label>
        <input className="wide" value={text} onChange={(e) => setText(e.target.value)} spellCheck="false" />
        <div className="esc-list">
          {Object.entries(escapers).map(([k, e]) => {
            const out = e.run(text)
            return (
              <div className="esc-row" key={k}>
                <span className="esc-label">{e.label}</span>
                <code className="esc-val">{out || '∅'}</code>
                <CopyChip text={out} onCopy={() => mission('escape-copy')} />
              </div>
            )
          })}
        </div>
        <p className="mission-hint">🎯 Mission: copy any escape sequence.</p>
      </div>

      <div className="card">
        <h3>🔓 Unescape detective</h3>
        <p className="muted">Paste something escaped — all matching decoders try their luck.</p>
        <input className="wide" value={raw} onChange={(e) => setRaw(e.target.value)} spellCheck="false" />
        <div className="esc-list">
          {decoded.length === 0 && <p className="muted">Nothing to unescape here.</p>}
          {decoded.map((d) => (
            <div className="esc-row" key={d.kind}>
              <span className="esc-label">{d.kind}</span>
              <code className="esc-val good">{d.value}</code>
            </div>
          ))}
        </div>
        <small className="muted">
          Warning from the lab: a string that merely <i>looks</i> like an escape (e.g. a literal <code>\u0151</code>) gets "fixed" by
          decoders even if it was intended as text!
        </small>
      </div>

      <div className="card">
        <h3>🧯 Error handlers: encoding to ASCII</h3>
        <p className="muted">What happens to <code>"{text}"</code> when the target only knows 128 characters?</p>
        <div className="handlers">
          {HANDLERS.map((h) => (
            <div key={h.id} className={`handler ${h.destructive ? 'bad' : 'good'}`}>
              <div className="handler-top">
                <code>.encode("ASCII", {h.py})</code>
                <span>{h.destructive ? '☠️ destructive' : '🟢 non-destructive'}</span>
              </div>
              <code className="esc-val">{asciiEncode(text, h.id) || '∅'}</code>
            </div>
          ))}
        </div>
        <small className="muted">Never use destructive handlers in production — these problems can be solved easily.</small>
      </div>

      <div className="card">
        <h3>🏛️ Escaping hall of fame</h3>
        <p className="muted">Hungarian vowels in different ASCII workarounds. Hover to highlight a column.</p>
        <div className="table-wrap">
          <table className="hall">
            <thead>
              <tr>
                {['Char', 'Dead keys', '(La)TeX', 'Telegraphic', 'Prószéky', 'HTML'].map((h, i) => (
                  <th key={h} className={hot === i ? 'hot' : ''} onMouseEnter={() => setHot(i)} onMouseLeave={() => setHot(null)}>
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {HALL.map((row) => (
                <tr key={row[0]}>
                  {row.map((c, i) => (
                    <td key={i} className={`${i === 0 ? 'ch' : ''} ${hot === i ? 'hot' : ''}`} onMouseEnter={() => setHot(i)} onMouseLeave={() => setHot(null)}>
                      <code>{c}</code>
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <Callout kind="tip" title="Escape cheat-sheet">
        <b>HTML</b>: <code>html.escape</code> only touches syntax chars (<code>&amp; &lt; &gt;</code>); <code>unescape</code> decodes everything. <b>URL</b>: <code>quote / unquote</code> work on UTF-8 <i>bytes</i>.
        <b> JSON</b>: <code>dump(s)</code> / <code>load(s)</code> for files, <code>dumps / loads</code> for strings; <code>ensure_ascii=False</code> keeps real characters.
      </Callout>
    </Section>
  )
}
