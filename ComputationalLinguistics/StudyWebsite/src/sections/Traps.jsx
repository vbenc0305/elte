import React, { useMemo, useState } from 'react'
import { Section, Callout, Tabs } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { hex, codePoints, utf8Bytes, graphemes, cellWidth, revealInvisible, script, category } from '../lib/text.js'

const cpList = (s) => codePoints(s).map((c) => `U+${hex(c, 4)}`).join(' ')

/* ---------------------------------------------------------------- invisible */
function Invisible() {
  const [a, setA] = useState('alma')
  const [b, setB] = useState('al\u00ADma')
  const mission = useMission()
  const eq = a === b
  const clean = () => {
    const nb = b.replace(/[\p{Cf}]/gu, '')
    setB(nb)
    if (nb === a) mission('trap-invisible')
  }
  return (
    <div>
      <p>Two strings that <b>print identically</b> but compare differently: the soft hyphen <code>U+00AD</code> is invisible.</p>
      <div className="duo">
        <label>A<input value={a} onChange={(e) => setA(e.target.value)} /></label>
        <label>B<input value={b} onChange={(e) => setB(e.target.value)} /></label>
      </div>
      <div className="compare">
        <div className="side"><b>A</b><span>{a}</span><code>{revealInvisible(a)}</code></div>
        <div className={`eq ${eq ? 'good' : 'bad'}`}>{eq ? 'A == B ✅' : 'A == B ❌'}</div>
        <div className="side"><b>B</b><span>{b}</span><code>{revealInvisible(b)}</code></div>
      </div>
      <div className="btn-row">
        <button className="btn primary" onClick={clean}>🧹 Strip format characters from B</button>
        <button className="btn" onClick={() => setB('al\u200Bma')}>Try zero-width space</button>
        <button className="btn" onClick={() => setB('al\u00ADma')}>Soft hyphen</button>
      </div>
      <p className="mission-hint">🎯 Mission: make B equal to A by removing the invisible character.</p>
    </div>
  )
}

/* ---------------------------------------------------------------- same? */
function SameOrNot() {
  const [a, setA] = useState('\u00e1')
  const [b, setB] = useState('a\u0301')
  const mission = useMission()
  const eq = a === b
  const na = a.normalize('NFC')
  const nb = b.normalize('NFC')
  const norm = (f) => {
    setA(a.normalize(f))
    setB(b.normalize(f))
    mission('trap-normal')
  }
  const Card = ({ s, n }) => (
    <div className="side">
      <b>{n}</b>
      <span>{s}</span>
      <code>{cpList(s)}</code>
      <small>{Array.from(s).length} code point(s) · {utf8Bytes(s).length} bytes</small>
    </div>
  )
  return (
    <div>
      <p><b>Are the following two strings the same?</b> One is a single precomposed character, the other is <code>a</code> + combining acute.</p>
      <div className="duo">
        <label>A<input value={a} onChange={(e) => setA(e.target.value)} /></label>
        <label>B<input value={b} onChange={(e) => setB(e.target.value)} /></label>
      </div>
      <div className="compare">
        <Card s={a} n="A" />
        <div>
          <div className={`eq ${eq ? 'good' : 'bad'}`}>{eq ? 'A === B ✅' : 'A === B ❌'}</div>
          <div className={`eq small ${na === nb ? 'good' : 'bad'}`}>after NFC: {na === nb ? 'equal ✅' : 'different ❌'}</div>
        </div>
        <Card s={b} n="B" />
      </div>
      <div className="btn-row">
        <button className="btn primary" onClick={() => norm('NFC')}>Normalise NFC (compose)</button>
        <button className="btn" onClick={() => norm('NFD')}>Normalise NFD (decompose)</button>
        <button className="btn" onClick={() => { setA('\u00e1'); setB('a\u0301') }}>Reset</button>
      </div>
      <p className="mission-hint">🎯 Mission: normalise the strings. Characters are separated from glyphs — so comparison needs <b>normalisation</b>.</p>
    </div>
  )
}

/* ---------------------------------------------------------------- case */
function CaseTricks() {
  const [word, setWord] = useState('Istanbul TITLE iıİI')
  const mission = useMission()
  return (
    <div>
      <div className="grid-2">
        <div className="card flat">
          <h4>German ß</h4>
          {(() => {
            const s = 'ß'
            const up = s.toUpperCase()
            return (
              <ul className="plain">
                <li><code>"ß".length</code> = {s.length}; uppercase = <b>{up}</b>, length {up.length}</li>
                <li>Upper and back: <code>{up.toLowerCase()}</code> {up.toLowerCase() === s ? '== ß' : '≠ ß ❌'}</li>
                <li>Compare via fold: <code>upper→lower</code> of both = <b>{String(s.toUpperCase().toLowerCase() === up.toUpperCase().toLowerCase())}</b> ✅ (Python: <code>casefold()</code>)</li>
                <li>A dot <code>"."</code> has no case: <code>isupper()</code> and <code>islower()</code> are both false.</li>
              </ul>
            )
          })()}
        </div>
        <div className="card flat">
          <h4>Locale-dependent case: Turkish İ / ı</h4>
          <input className="wide" value={word} onChange={(e) => setWord(e.target.value)} spellCheck="false" />
          <table className="mini-table">
            <tbody>
              <tr><th></th><th>English</th><th>Turkish</th></tr>
              <tr><th>UPPER</th><td>{word.toLocaleUpperCase('en')}</td><td>{word.toLocaleUpperCase('tr')}</td></tr>
              <tr><th>lower</th><td>{word.toLocaleLowerCase('en')}</td><td>{word.toLocaleLowerCase('tr')}</td></tr>
            </tbody>
          </table>
          <button className="btn primary" onClick={() => mission('trap-case')}>🇹🇷 Got it: i ↔ İ and I ↔ ı</button>
        </div>
      </div>
      <Callout kind="story" title="GitHub hacked, 2019">
        Locale-dependent case folding of the dotless i let attackers receive other users' password-reset mails. In Python there is, <i>by design</i>, no locale-aware
        case conversion without external libraries (e.g. ICU).
      </Callout>
    </div>
  )
}

/* ---------------------------------------------------------------- lookalike */
const ROUNDS = [
  { real: 'gov.hu', fake: 'qov.hu', note: 'q looks like g (2018)' },
  { real: 'apple.com', fake: '\u0430pple.com', note: 'Cyrillic а (U+0430) instead of Latin a' },
  { real: 'paypal.com', fake: 'p\u0430yp\u0430l.com', note: 'two Cyrillic а in disguise' },
]
const SCRIPT_COLOR = { Latin: '#36e2ff', Cyrillic: '#ff6bd6', Greek: '#ffd23f', Common: '#8b8fa8' }

function Lookalikes() {
  const [round, setRound] = useState(0)
  const [picked, setPicked] = useState(null)
  const [score, setScore] = useState(0)
  const [probe, setProbe] = useState('p\u0430ypal.com')
  const mission = useMission()
  const r = ROUNDS[round % ROUNDS.length]
  const order = useMemo(() => {
    const slot = (round * 2 + 1) % 4
    const arr = [r.real, r.real, r.real]
    arr.splice(slot, 0, r.fake)
    return arr
  }, [r, round])
  const fakeIdx = order.indexOf(r.fake)

  const choose = (i) => {
    if (picked !== null) return
    setPicked(i)
    if (i === fakeIdx) {
      const s = score + 1
      setScore(s)
      if (s >= ROUNDS.length) mission('trap-homoglyph')
    }
  }
  const next = () => { setPicked(null); setRound(round + 1) }

  return (
    <div>
      <p>🔎 <b>Spot the impostor</b> — one of these four addresses is not like the others. ({score}/{ROUNDS.length} found)</p>
      <div className="impostors">
        {order.map((o, i) => (
          <button key={i} className={`imp ${picked !== null ? (i === fakeIdx ? 'fake' : picked === i ? 'wrong' : '') : ''}`} onClick={() => choose(i)}>
            {o}
            {picked !== null && i === fakeIdx && <small>{r.note}</small>}
          </button>
        ))}
      </div>
      {picked !== null && (
        <div className={`fix ${picked === fakeIdx ? 'good' : 'bad'}`}>
          {picked === fakeIdx ? `✅ Found it: ${r.note}.` : `❌ Not that one — the impostor was “${r.fake}” (${r.note}).`}{' '}
          <button className="btn small" onClick={next}>Next round →</button>
        </div>
      )}
      <h4>Script probe</h4>
      <input className="wide" value={probe} onChange={(e) => setProbe(e.target.value)} spellCheck="false" />
      <div className="script-chips">
        {Array.from(probe).map((ch, i) => {
          const sc = script(ch)
          return (
            <span key={i} className="script-chip" style={{ borderColor: SCRIPT_COLOR[sc] || '#ffa64d', color: SCRIPT_COLOR[sc] || '#ffa64d' }}>
              <b>{ch}</b>
              <small>{sc}</small>
            </span>
          )
        })}
      </div>
    </div>
  )
}

/* ---------------------------------------------------------------- length */
function LengthLies() {
  const [text, setText] = useState('コンニチハ')
  const mission = useMission()
  const set = (v) => { setText(v); mission('trap-length') }
  const g = graphemes(text)
  const cols = Array.from(text).reduce((a, c) => a + cellWidth(c), 0)
  const stats = [
    ['UTF-16 units', text.length, 'JavaScript .length'],
    ['Code points', Array.from(text).length, 'Python len()'],
    ['Graphemes', g.length, 'what a human counts'],
    ['UTF-8 bytes', utf8Bytes(text).length, 'on disk'],
    ['Terminal columns', cols, 'wcwidth()'],
  ]
  return (
    <div>
      <input className="wide" value={text} onChange={(e) => set(e.target.value)} spellCheck="false" />
      <div className="btn-row">
        {['コンニチハ', 'e\u0301', '👨‍👩‍👧', '🇭🇺', 'árvíz', '\u00e1'].map((p) => (
          <button className="btn small" key={p} onClick={() => set(p)}>{p}</button>
        ))}
      </div>
      <div className="stats">
        {stats.map(([k, v, n]) => (
          <div className="stat" key={k}><b>{v}</b><span>{k}</span><small>{n}</small></div>
        ))}
      </div>
      <div className="ruler">
        <div className="ruler-text">
          {Array.from(text).map((c, i) => (
            <span key={i} style={{ width: `${cellWidth(c) * 1.2}em` }}>{c}</span>
          ))}
        </div>
        <div className="ruler-nums">0123456789012345678901234567890</div>
      </div>
      <small className="muted">The katakana text is 5 characters long but takes 10 terminal columns — the slide's "Character count vs. actual length".</small>
    </div>
  )
}

/* ---------------------------------------------------------------- spaces */
const SPACES = [
  [0x0020, 'SPACE'], [0x00a0, 'NO-BREAK SPACE'], [0x1680, 'OGHAM SPACE MARK'], [0x2000, 'EN QUAD'], [0x2001, 'EM QUAD'],
  [0x2002, 'EN SPACE'], [0x2003, 'EM SPACE'], [0x2004, 'THREE-PER-EM SPACE'], [0x2005, 'FOUR-PER-EM SPACE'], [0x2006, 'SIX-PER-EM SPACE'],
  [0x2007, 'FIGURE SPACE'], [0x2008, 'PUNCTUATION SPACE'], [0x2009, 'THIN SPACE'], [0x200a, 'HAIR SPACE'], [0x202f, 'NARROW NO-BREAK SPACE'],
  [0x205f, 'MEDIUM MATHEMATICAL SPACE'], [0x3000, 'IDEOGRAPHIC SPACE'],
]
const NEWLINES = [
  { name: 'Unix / macOS', esc: '\\n', bytes: [0x0a] },
  { name: 'Windows', esc: '\\r\\n', bytes: [0x0d, 0x0a] },
  { name: 'Classic Mac', esc: '\\r', bytes: [0x0d] },
]

function Spaces() {
  const mission = useMission()
  const [sel, setSel] = useState(0x00a0)
  const ch = String.fromCodePoint(sel)
  return (
    <div>
      <p>There are <b>{SPACES.length}</b> different spaces in Unicode — all in the “Space Separator” class <code>\p{'{Zs}'}</code>. Click one to test it against a normal space.</p>
      <div className="spaces">
        {SPACES.map(([c, n]) => (
          <button key={c} className={sel === c ? 'on' : ''} onClick={() => { setSel(c); mission('trap-space') }}>
            <code>U+{hex(c, 4)}</code>
            <span className="sp">[{String.fromCodePoint(c)}]</span>
            <small>{n}</small>
          </button>
        ))}
      </div>
      <div className="stats">
        <div className="stat"><b>{String(ch === ' ')}</b><span>== " "</span></div>
        <div className="stat"><b>{String(/^\p{Zs}$/u.test(ch))}</b><span>matches \p{'{Zs}'}</span></div>
        <div className="stat"><b>{String(/^\s$/.test(ch))}</b><span>matches \s</span></div>
        <div className="stat"><b>{category(ch).code}</b><span>category</span></div>
      </div>
      <h4>Newlines — a typewriter inheritance</h4>
      <div className="newlines">
        {NEWLINES.map((n) => (
          <div key={n.name} className="nl">
            <b>{n.name}</b>
            <code>{n.esc}</code>
            <span>{n.bytes.map((x) => hex(x)).join(' ')}</span>
          </div>
        ))}
      </div>
      <small className="muted">Python reads all of them as <code>\n</code> and writes the platform's convention — use <code>newline=""</code> to force exact bytes.</small>
    </div>
  )
}

const TABS = [
  { id: 'invisible', emoji: '👻', label: 'Invisible' },
  { id: 'same', emoji: '🧬', label: 'Same or not?' },
  { id: 'case', emoji: '🔠', label: 'Case tricks' },
  { id: 'look', emoji: '🎭', label: 'Look-alikes' },
  { id: 'length', emoji: '📏', label: 'Length lies' },
  { id: 'spaces', emoji: '␣', label: 'Spaces & newlines' },
]

export function Traps() {
  const [tab, setTab] = useState('invisible')
  return (
    <Section id="traps" num="07" emoji="🪤" title="Unicode trap house" tagline="The flip side of separating glyphs from characters: new ways to be wrong.">
      <Tabs tabs={TABS} active={tab} onChange={setTab} />
      <div className="card tab-body" key={tab}>
        {tab === 'invisible' && <Invisible />}
        {tab === 'same' && <SameOrNot />}
        {tab === 'case' && <CaseTricks />}
        {tab === 'look' && <Lookalikes />}
        {tab === 'length' && <LengthLies />}
        {tab === 'spaces' && <Spaces />}
      </div>
    </Section>
  )
}
