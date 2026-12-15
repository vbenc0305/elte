import React, { useEffect, useMemo, useRef, useState } from 'react'
import { Section, Callout, Tabs } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { pyToJs, runRegex } from '../lib/tok.js'

/* ------------------------------------------------------------------ playground */
const PRESETS = [
  { id: 'greedy', emoji: '🐘', title: 'Greedy', pattern: '<b>.*</b>', text: '<b>Hello</b><b>World</b>', note: 'Greedy .* grabs as much as possible, then backs off just enough to let </b> match — so everything between the first <b> and the LAST </b> is one match.' },
  { id: 'lazy', emoji: '🐭', title: 'Lazy', pattern: '<b>.*?</b>', text: '<b>Hello</b><b>World</b>', note: 'Adding ? makes the quantifier lazy: it takes as little as possible. Two matches now. Even better: <b>[^<]*</b> avoids backtracking altogether.' },
  { id: 'look+', emoji: '👀', title: 'Lookahead', pattern: '\\d+(?= USD)', text: '100 USD 200 EUR 300 USD', note: '(?=…) peeks ahead without consuming. We get the numbers that are followed by " USD", but not the " USD" itself.' },
  { id: 'look-', emoji: '🙈', title: 'Neg. lookahead gotcha', pattern: '\\d+(?! USD)', text: '100 USD 200 EUR 300 USD', note: 'Surprise! \\d+ can give back digits: "100" backs off to "10", which is followed by "0", not " USD". Result: 10, 200, 30. Anchor it: \\d+\\b(?! USD).' },
  { id: 'morph', emoji: '🐱', title: 'Linguistic: cat but not catalog', pattern: 'cat(?!alog)', text: 'cat catalog car', note: 'Think of morphological suffixes: match a stem only when it is not followed by a specific continuation.' },
  { id: 'behind+', emoji: '💲', title: 'Lookbehind', pattern: '(?<=\\$)\\d+', text: 'Price: $100, €250, $50', note: '(?<=…) looks backwards. Only amounts preceded by a dollar sign — the $ is not part of the match.' },
  { id: 'behind-', emoji: '🤯', title: 'Neg. lookbehind gotcha', pattern: '(?<!\\$)\\d+', text: 'Price: $100, €250, $50', note: 'Same trap: "100" is preceded by $, but the match can start one digit later ("00"), where the previous character is a digit, not $.' },
  { id: 'twin', emoji: '👯', title: 'Twin words (backreference)', pattern: '(?P<word>\\w+)\\s+(?P=word)', text: 'hello hello world', note: '(?P<name>…) defines a named group, (?P=name) refers back to it. The "twin language" ww is NOT regular — backreferences go beyond finite automata.' },
  { id: 'quote', emoji: '💬', title: 'Matching quotes', pattern: "(?P<quote>['\\\"])(?P<word>\\w+)(?P=quote)", text: `'hello' and "world" but 'oops"`, note: 'The closing quote must be the same character as the opening quote.' },
  { id: 'sed', emoji: '🪄', title: 'sed-style delimiters', pattern: 's(?P<delim>[^A-Za-z0-9\\s])(?P<old>.*?)(?P=delim)(?P<new>.*?)(?P=delim)', text: "s/foo/bar/ s'foo'bar' s#foo#bar# s|foo|bar| s@foo@bar@", note: 'Any non-alphanumeric character may be the delimiter. The group captures it, the backreference reuses it.' },
]

const pyStr = (s) => {
  const q = s.includes("'") && !s.includes('"') ? '"' : "'"
  return q + s.replace(/\\/g, '\\\\').split(q).join(`\\${q}`) + q
}
const pyFindall = (matches) =>
  `[${matches
    .map((m) => {
      const g = m.groups.map((x) => pyStr(x ?? ''))
      return g.length === 0 ? pyStr(m.text) : g.length === 1 ? g[0] : `(${g.join(', ')})`
    })
    .join(', ')}]`

function Highlighted({ text, matches }) {
  const parts = []
  let last = 0
  matches.forEach((m, k) => {
    if (m.index < last) return
    if (m.index > last) parts.push(text.slice(last, m.index))
    if (m.text === '') parts.push(<span key={k} className="zl" title="empty match" />)
    else parts.push(<mark key={k} className={`m m${k % 3}`}>{m.text}</mark>)
    last = m.index + m.text.length
  })
  parts.push(text.slice(last))
  return <pre className="hl">{parts.map((p, i) => (typeof p === 'string' ? <React.Fragment key={`t${i}`}>{p}</React.Fragment> : p))}</pre>
}

function Playground() {
  const [preset, setPreset] = useState('greedy')
  const [pattern, setPattern] = useState(PRESETS[0].pattern)
  const [text, setText] = useState(PRESETS[0].text)
  const [flags, setFlags] = useState({ i: false, m: false, s: false })
  const [res, setRes] = useState(null)
  const [visited, setVisited] = useState(() => new Set(['greedy']))
  const mission = useMission()

  const src = useMemo(() => pyToJs(pattern), [pattern])
  const flagStr = useMemo(() => Object.entries(flags).filter(([, v]) => v).map(([k]) => k).join('') + (src.includes('\\p{') ? 'u' : ''), [flags, src])
  const cur = PRESETS.find((p) => p.id === preset)

  useEffect(() => {
    let job = null
    const t = setTimeout(() => {
      job = runRegex({ src, flags: flagStr, text, timeout: 500 })
      job.promise.then((r) => {
        if (!r.cancelled) setRes(r)
      })
    }, 150)
    return () => {
      clearTimeout(t)
      if (job) job.cancel()
    }
  }, [src, flagStr, text])

  const pick = (p) => {
    setPreset(p.id)
    setPattern(p.pattern)
    setText(p.text)
    const v = new Set(visited).add(p.id)
    setVisited(v)
    if (v.size >= 5) mission('w2-regex-play')
  }

  return (
    <div className="card">
      <h3>🧪 Regex playground (Python syntax)</h3>
      <div className="presets">
        {PRESETS.map((p) => (
          <button key={p.id} className={`preset ${preset === p.id ? 'on' : ''} ${visited.has(p.id) ? 'seen' : ''}`} onClick={() => pick(p)}>
            <span>{p.emoji}</span> {p.title}
          </button>
        ))}
      </div>
      <label className="field-label" htmlFor="re-pat">pattern — re.findall(r"…", text)</label>
      <input id="re-pat" className="wide mono-in" value={pattern} onChange={(e) => { setPattern(e.target.value); setPreset('') }} spellCheck="false" />
      <label className="field-label" htmlFor="re-text">text</label>
      <input id="re-text" className="wide mono-in" value={text} onChange={(e) => { setText(e.target.value); setPreset('') }} spellCheck="false" />
      <div className="btn-row">
        {[['i', 'IGNORECASE'], ['m', 'MULTILINE'], ['s', 'DOTALL']].map(([k, label]) => (
          <button key={k} className={`btn small toggle ${flags[k] ? 'on' : ''}`} onClick={() => setFlags({ ...flags, [k]: !flags[k] })}>re.{label}</button>
        ))}
        {src !== pattern && <span className="muted small-note">JS form: <code>{src}</code></span>}
      </div>

      {!res && <div className="result"><span>▶ running…</span></div>}
      {res && res.ok && (
        <>
          <Highlighted text={text} matches={res.matches} />
          <div className="result">
            <span>▶ findall → {res.matches.length} match{res.matches.length === 1 ? '' : 'es'} · {res.ms.toFixed(2)} ms</span>
            <pre>{pyFindall(res.matches)}</pre>
          </div>
          {res.matches.some((m) => m.groups.length) && (
            <div className="table-wrap">
              <table className="mini-table">
                <thead><tr><th>#</th><th>span</th><th>match</th><th>groups</th></tr></thead>
                <tbody>
                  {res.matches.slice(0, 12).map((m, k) => (
                    <tr key={k}>
                      <td>{k}</td>
                      <td>{m.index}–{m.index + m.text.length}</td>
                      <td>{m.text}</td>
                      <td>{m.named ? JSON.stringify(m.named) : JSON.stringify(m.groups)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}
      {res && !res.ok && res.timeout && (
        <div className="fix bad">💥 Timed out after 500 ms — the engine is stuck in backtracking hell. The page survived because the regex runs in a worker. See the next section!</div>
      )}
      {res && !res.ok && res.error && <div className="fix bad">⚠️ {res.error}</div>}
      {cur && <div className="take"><b>{cur.emoji} {cur.title}:</b> {cur.note}</div>}
      <p className="mission-hint">🎯 Mission: open at least 5 different presets. ({Math.min(visited.size, 5)}/5)</p>
      <details className="details">
        <summary>📋 Cheat sheet</summary>
        <table className="recipe">
          <tbody>
            {[['(?P<name>…)', 'define a named group'], ['(?P=name)', 'backreference to that group'], ['(?=…)', 'positive lookahead'], ['(?!…)', 'negative lookahead'], ['(?<=…)', 'positive lookbehind'], ['(?<!…)', 'negative lookbehind'], ['(?:…)', 'non-capturing group'], ['*?  +?  ??', 'lazy quantifiers']].map(([a, b]) => (
              <tr key={a}><td><code>{a}</code></td><td>{b}</td></tr>
            ))}
          </tbody>
        </table>
      </details>
    </div>
  )
}

/* ------------------------------------------------------------------ guess the output */
const GUESSES = [
  { code: 're.findall(r"<b>.*</b>", "<b>Hello</b><b>World</b>")', o: ["['<b>Hello</b>', '<b>World</b>']", "['<b>Hello</b><b>World</b>']", "['Hello', 'World']", '[]'], a: 1, why: 'Greedy: .* swallows everything up to the last </b>.' },
  { code: 're.findall(r"\\d+(?! USD)", "100 USD 200 EUR 300 USD")', o: ["['200']", "['100', '300']", "['10', '200', '30']", "['200', '300']"], a: 2, why: '\\d+ backs off: "10" is followed by "0", which is not " USD".' },
  { code: 're.findall(r"cat(?!alog)", "cat catalog car")', o: ["['cat']", "['cat', 'cat']", "['cat', 'cat', 'car']", '[]'], a: 0, why: 'Only the standalone “cat” survives: in “catalog” the lookahead fails.' },
  { code: 're.findall(r"(?<!\\$)\\d+", "Price: $100, €250, $50")', o: ["['250']", "['00', '250', '0']", "['100', '50']", "['€250']"], a: 1, why: 'The match may start after the first digit: “00” is preceded by “1”, not “$”.' },
  { code: 're.findall(r"\\w+|[^\\w\\s]", "can\'t")', o: ["[\"can't\"]", "['can', 't']", "['can', \"'\", 't']", "['ca', \"n't\"]"], a: 2, why: 'The apostrophe is punctuation, so the contraction splits into three tokens — a known problem of this simple tokenizer.' },
]

function Guess() {
  const [i, setI] = useState(0)
  const [sel, setSel] = useState(null)
  const [score, setScore] = useState(0)
  const mission = useMission()
  const done = i >= GUESSES.length
  const q = GUESSES[i]
  useEffect(() => {
    if (done && score >= 4) mission('w2-guess')
  }, [done, score, mission])

  if (done) {
    return (
      <div className="card quiz result">
        <div className="trophy">{score >= 4 ? '🔮' : '🤔'}</div>
        <h3>{score} / {GUESSES.length} correct</h3>
        <p className="muted">{score >= 4 ? 'You think like a regex engine!' : 'Regexes are sneaky. Play with the lookaround presets above and try again.'}</p>
        <button className="btn primary" onClick={() => { setI(0); setSel(null); setScore(0) }}>Play again 🔁</button>
      </div>
    )
  }
  return (
    <div className="card quiz">
      <div className="quiz-top"><span>🔮 Can you guess the output? {i + 1} / {GUESSES.length}</span><span>⭐ {score}</span></div>
      <div className="progress-line"><div style={{ width: `${(i / GUESSES.length) * 100}%` }} /></div>
      <pre className="code">{q.code}</pre>
      <div className="opts">
        {q.o.map((o, k) => (
          <button key={k} className={`opt ${sel !== null ? (k === q.a ? 'right' : k === sel ? 'wrong' : 'dim') : ''}`} onClick={() => { if (sel === null) { setSel(k); if (k === q.a) setScore(score + 1) } }}>
            <span className="letter">{'ABCD'[k]}</span>
            <code className="plainc">{o}</code>
          </button>
        ))}
      </div>
      {sel !== null && (
        <div className={`fix ${sel === q.a ? 'good' : 'bad'}`}>
          {sel === q.a ? '✅ ' : '❌ '}{q.why}
          <button className="btn primary small" onClick={() => { setSel(null); setI(i + 1) }}>{i === GUESSES.length - 1 ? 'Finish' : 'Next →'}</button>
        </div>
      )}
    </div>
  )
}

export function RegexLab() {
  return (
    <Section id="regex" num="02" emoji="🧪" title="Regex lab" tagline="The right tool for linear structures: simple, fast — and full of traps.">
      <Callout kind="fun" title="Why regexes?">
        They describe <b>linear</b> structures in O(n) (if not ruined), while context-free grammars are kept for syntax trees (O(n³)).
        Regular languages are closed under concatenation, alternation, Kleene star — and under intersection and complement.
      </Callout>
      <Playground />
      <Guess />
    </Section>
  )
}

/* ------------------------------------------------------------------ backtracking */
function Compose() {
  const [n, setN] = useState(4)
  const mission = useMission()
  const rows = useMemo(() => {
    const out = []
    for (let mask = 0; mask < 1 << (n - 1); mask++) {
      const groups = []
      let cur = 1
      for (let k = 0; k < n - 1; k++) {
        if (mask & (1 << k)) {
          groups.push(cur)
          cur = 1
        } else cur++
      }
      groups.push(cur)
      out.push(groups)
    }
    return out
  }, [n])
  useEffect(() => {
    if (n >= 5) mission('w2-bt-compose')
  }, [n, mission])

  return (
    <div className="card">
      <h3>🧮 Why <code>^(a+)+$</code> explodes</h3>
      <p className="muted">
        On <code>{'a'.repeat(n)}X</code> the final X makes the match fail. The engine then tries <b>every way</b> to partition the a's between
        the inner and the outer <code>+</code>: that is 2<sup>n−1</sup> ways.
      </p>
      <label className="sel">n = {n} letters <input type="range" min="1" max="7" value={n} onChange={(e) => setN(+e.target.value)} /></label>
      <div className="comp-grid">
        {rows.map((g, i) => (
          <div key={i} className="comp">
            {g.map((len, k) => <span key={k} className="comp-grp" style={{ '--c': ['#36e2ff', '#ff6bd6', '#ffd23f', '#5cff9d'][k % 4] }}>{'a'.repeat(len)}</span>)}
            <i>X ✗</i>
          </div>
        ))}
      </div>
      <div className="stats">
        <div className="stat"><b>{rows.length}</b><span>ways for n = {n}</span></div>
        <div className="stat"><b>{(2 ** 19).toLocaleString()}</b><span>n = 20</span></div>
        <div className="stat"><b>{(2 ** 29).toLocaleString()}</b><span>n = 30</span></div>
        <div className="stat"><b>{(2 ** 39).toExponential(1)}</b><span>n = 40</span></div>
      </div>
    </div>
  )
}

const BT = [
  { id: 'nested', label: '^(a+)+$', src: '^(a+)+$', sizes: [10, 14, 18, 20, 22, 24, 26, 28, 30], kind: 'exponential', note: 'Nested quantifiers: classic catastrophic backtracking.' },
  { id: 'alt', label: '^(a|aa)+$', src: '^(a|aa)+$', sizes: [10, 14, 18, 22, 26, 30, 34], kind: 'exponential', note: 'Overlapping alternatives: Fibonacci-many ways to cover the a’s.' },
  { id: 'dota', label: '^(.*a){10}$', src: '^(.*a){10}$', sizes: [10, 14, 18, 22, 26, 30], kind: 'polynomial', note: 'The sneaky one: every .* can give back many different amounts.' },
  { id: 'backref', label: '^(.*)\\1$', src: '^(.*)\\1$', sizes: [100, 500, 1000, 2000, 5000, 10000], kind: 'quadratic', note: 'Backreference: quadratic, not exponential (cf. cubic for context-free grammars).' },
  { id: 'safe', label: '^a+$', src: '^a+$', sizes: [1000, 10000, 100000, 1000000], kind: 'linear', note: 'The sane version: linear time, even for a million characters.' },
]

function Timing() {
  const [pid, setPid] = useState('nested')
  const [rows, setRows] = useState([])
  const [busy, setBusy] = useState(false)
  const stop = useRef(false)
  const mission = useMission()
  const pat = BT.find((p) => p.id === pid)

  useEffect(() => () => { stop.current = true }, [])

  const sweep = async () => {
    setRows([])
    setBusy(true)
    stop.current = false
    for (const n of pat.sizes) {
      if (stop.current) break
      const job = runRegex({ src: pat.src, flags: '', text: 'a'.repeat(n) + 'X', mode: 'test', timeout: 1500 })
      const r = await job.promise
      if (r.cancelled) break
      const ms = r.timeout ? null : r.ms
      setRows((old) => [...old, { n, ms }])
      if (ms === null || ms > 150) mission('w2-bt-boom')
      if (ms === null) break
    }
    setBusy(false)
  }
  const widthOf = (ms) => (ms === null ? 100 : Math.min(100, (Math.log10(ms * 100 + 1) / Math.log10(150000)) * 100))

  return (
    <div className="card">
      <h3>⏱️ Real timings (your browser's regex engine)</h3>
      <Tabs tabs={BT.map((p) => ({ id: p.id, emoji: p.kind === 'linear' ? '🟢' : '🔥', label: p.label }))} active={pid} onChange={(id) => { if (!busy) { setPid(id); setRows([]) } }} />
      <p className="muted">{pat.note} Complexity: <b>{pat.kind}</b>. Each run has a 1.5 s time-out (the worker is killed, so the page never freezes).</p>
      <div className="btn-row">
        <button className="btn primary" disabled={busy} onClick={sweep}>{busy ? '⏳ running…' : '▶ Run the sweep'}</button>
        <span className="muted small-note">input: <code>a</code>×n + <code>X</code> (fullmatch fails)</span>
      </div>
      <div className="bars">
        {rows.map((r) => (
          <div key={r.n} className="bar-row bt-row">
            <b>n={r.n.toLocaleString()}</b>
            <div className="bar"><div style={{ width: `${widthOf(r.ms)}%`, background: r.ms === null ? 'linear-gradient(90deg,#ff6b7a,#ff6bd6)' : r.ms > 150 ? 'linear-gradient(90deg,#ffd23f,#ff6b7a)' : 'linear-gradient(90deg,#36e2ff,#7c5cff)' }} /></div>
            <span>{r.ms === null ? '💥 > 1.5 s' : `${r.ms < 10 ? r.ms.toFixed(2) : Math.round(r.ms)} ms`}</span>
          </div>
        ))}
        {!rows.length && <p className="muted">Press run to watch the time grow.</p>}
      </div>
      <p className="mission-hint">🎯 Mission: make the engine take more than 150 ms (or time out).</p>
    </div>
  )
}

const FLAGS = [
  { p: '(a+)+', bad: true, why: 'Nested quantifier over the same character class: exponential.' },
  { p: '(.*)+', bad: true, why: 'Any string can be split into groups in exponentially many ways.' },
  { p: '(.*a)+', bad: true, why: 'Each iteration can consume a different amount before giving the “a” back.' },
  { p: '(a|aa)+', bad: true, why: 'Overlapping alternatives inside a repetition.' },
  { p: '(.+)*', bad: true, why: 'Star over a plus: the same ambiguity as (a+)+.' },
  { p: '^\\d{3}-\\d{4}$', bad: false, why: 'Fixed repetition and anchors — exactly one way to match.' },
  { p: '<[^>]*>', bad: false, why: 'A negated character class cannot overlap with the closing > — no backtracking needed.' },
  { p: '(?:ab)+', bad: false, why: 'The repeated unit is unambiguous: every position has one possible path.' },
]

function RedFlags() {
  const [ans, setAns] = useState({})
  const mission = useMission()
  const right = Object.entries(ans).filter(([k, v]) => FLAGS[k].bad === v).length
  const answered = Object.keys(ans).length
  useEffect(() => {
    if (answered === FLAGS.length && right >= 6) mission('w2-redflags')
  }, [answered, right, mission])
  return (
    <div className="card">
      <h3>🚩 Red-flag detector</h3>
      <p className="muted">Is this pattern a ticking bomb when the match fails? Decide fast.</p>
      <div className="flags">
        {FLAGS.map((f, k) => {
          const a = ans[k]
          const ok = a !== undefined && a === f.bad
          return (
            <div key={f.p} className={`flag ${a === undefined ? '' : ok ? 'ok' : 'no'}`}>
              <code>{f.p}</code>
              {a === undefined ? (
                <div className="btn-row">
                  <button className="btn small" onClick={() => setAns({ ...ans, [k]: true })}>🔥 dangerous</button>
                  <button className="btn small" onClick={() => setAns({ ...ans, [k]: false })}>✅ safe</button>
                </div>
              ) : (
                <small>{ok ? '✅' : '❌'} {f.bad ? 'Dangerous. ' : 'Safe. '}{f.why}</small>
              )}
            </div>
          )
        })}
      </div>
      <p className="muted">Score: {right} / {answered} {answered === FLAGS.length && <button className="linklike" onClick={() => setAns({})}>play again</button>}</p>
    </div>
  )
}

export function Backtracking() {
  return (
    <Section id="boom" num="03" emoji="💥" title="Catastrophic backtracking" tagline="The regex engine does not optimise your pattern or read your thoughts.">
      <Compose />
      <Timing />
      <RedFlags />
      <div className="grid-3">
        <div className="mini"><b>Non-capturing groups</b><span>No need for the value? Use <code>(?:pattern)</code>.</span></div>
        <div className="mini"><b>Use anchors</b><span><code>^admin$</code> instead of <code>admin</code> when you can.</span></div>
        <div className="mini"><b>Negate, don't lazy</b><span>Skip a substring with a negated class (<code>[^&gt;]*</code>) instead of <code>.*?</code>.</span></div>
      </div>
      <Callout kind="warn" title="Lookahead is not magic">
        <code>(?=(.*a)){'{10}'}</code> repeats the lookahead at the <i>same position</i>, so in CPython it is <b>not</b> equivalent to the exponential
        example. Always measure instead of guessing.
      </Callout>
    </Section>
  )
}
