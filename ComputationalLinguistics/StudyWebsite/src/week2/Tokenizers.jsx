import React, { useEffect, useMemo, useState } from 'react'
import { Section, Callout, Tabs } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { ABBREVS, LEXER_GOALS, LEXER_RULES, LEXER_TEXT, lexTokenize, regexpTok, splitSentences, splitWs, tokenizeBasic, wordpunct } from '../lib/tok.js'

const PALETTE = ['#36e2ff', '#7c5cff', '#ff6bd6', '#ffd23f', '#5cff9d', '#ff9f43']

function Chips({ tokens, tone }) {
  return (
    <div className="tk-row">
      {tokens.map((t, i) => (
        <span key={i} className={`tk ${tone || ''}`} style={tone ? undefined : { '--c': PALETTE[i % PALETTE.length] }}>{t}</span>
      ))}
    </div>
  )
}

/* ------------------------------------------------------------------ basic */
function Basic() {
  const [text, setText] = useState("Dr. Smith bought 3.14kg of apples. I can't believe it's not butter! Visit https://example.com now. NLP is fun 🤖!")
  const rows = [
    ['text.split()', splitWs(text), 'Punctuation stays glued to words.'],
    ['re.findall(r"\\w+|[^\\w\\s]", t)', tokenizeBasic(text), 'Punctuation split — but also “3.14”, “can’t”, “https://…”, “Dr.”.'],
    ['wordpunct_tokenize  \\w+|[^\\w\\s]+', wordpunct(text), 'Pure regex split; runs of punctuation stay together ("!!!").'],
  ]
  return (
    <div>
      <label className="field-label" htmlFor="basic-in">text</label>
      <input id="basic-in" className="wide" value={text} onChange={(e) => setText(e.target.value)} spellCheck="false" />
      {rows.map(([name, toks, note]) => (
        <div key={name} className="tok-card">
          <div className="tok-head"><code>{name}</code><b>{toks.length} tokens</b></div>
          <Chips tokens={toks} />
          <small className="muted">{note}</small>
        </div>
      ))}
      <Callout kind="warn" title="Known problems of simple regex tokenizers">
        “can't” → <code>can</code> <code>'</code> <code>t</code> · emoji handling is inconsistent · URLs are split · abbreviations (U.S.A.) are split ·
        and the dreaded <code>2026. szept.</code> … An uphill battle, as the lab says.
      </Callout>
    </div>
  )
}

/* ------------------------------------------------------------------ lexer builder */
const SAMPLES = [
  ['🎯 Challenge', LEXER_TEXT],
  ['🤖 Lab edge cases', 'NLP is fun 🤖! Prices rose by 12.5% today. Email me at test@mail.com or visit https://example.com'],
  ['🇭🇺 Hungarian', 'Az 1 000 000,00 Ft-os csekk 2026. szept. 17-én érkezett Dr. Kovácshoz.'],
  ['🇯🇵 Japanese', '今日はいい天気ですね。'],
]

function Builder() {
  const [rules, setRules] = useState(() => LEXER_RULES.map((r) => ({ ...r })))
  const [text, setText] = useState(LEXER_TEXT)
  const [actions, setActions] = useState(false)
  const mission = useMission()

  const { tokens, lost } = useMemo(() => {
    try {
      return lexTokenize(text, rules)
    } catch {
      return { tokens: [], lost: [] }
    }
  }, [text, rules])

  const isChallenge = text === LEXER_TEXT
  const got = new Set(tokens.map((t) => t.text))
  const goalsMet = LEXER_GOALS.filter((g) => got.has(g))
  useEffect(() => {
    if (isChallenge && goalsMet.length === LEXER_GOALS.length) mission('w2-lexer')
  }, [isChallenge, goalsMet.length, mission])

  const move = (i, d) => {
    const j = i + d
    if (j < 0 || j >= rules.length) return
    const next = [...rules]
    ;[next[i], next[j]] = [next[j], next[i]]
    setRules(next)
  }
  const toggle = (i) => setRules(rules.map((r, k) => (k === i ? { ...r, on: !r.on } : r)))
  const shuffle = () => setRules([...rules].sort(() => Math.random() - 0.5))

  return (
    <div>
      <p className="muted">
        A <b>lexer</b> runs ordered <i>pattern–action</i> rules: the first rule that matches at a position wins. <b>Earlier = more specific.</b> Enable rules, drag
        them up and down, and watch the tokens change.
      </p>
      <div className="presets">
        {SAMPLES.map(([label, t]) => (
          <button key={label} className={`preset ${text === t ? 'on' : ''}`} onClick={() => setText(t)}>{label}</button>
        ))}
      </div>
      <input className="wide" value={text} onChange={(e) => setText(e.target.value)} spellCheck="false" aria-label="Text to tokenise" />

      <div className="lexer-grid">
        <div className="rules">
          {rules.map((r, i) => (
            <div key={r.id} className={`rule ${r.on ? 'on' : ''}`} style={{ '--c': r.color }}>
              <span className="rule-n">{i + 1}</span>
              <button className="rule-toggle" onClick={() => toggle(i)} aria-pressed={r.on} title={r.on ? 'disable' : 'enable'}>{r.on ? '✔' : '○'}</button>
              <div className="rule-main">
                <b>{r.name}</b>
                <code>{r.pattern}</code>
              </div>
              <div className="rule-move">
                <button onClick={() => move(i, -1)} aria-label={`Move ${r.name} up`}>▲</button>
                <button onClick={() => move(i, 1)} aria-label={`Move ${r.name} down`}>▼</button>
              </div>
            </div>
          ))}
          <div className="btn-row">
            <button className="btn small" onClick={() => setRules(LEXER_RULES.map((r) => ({ ...r })))}>↺ Reset rules</button>
            <button className="btn small" onClick={shuffle}>🎲 Shuffle order</button>
          </div>
        </div>

        <div>
          <div className="tok-card">
            <div className="tok-head"><b>{tokens.length} tokens</b>{lost.length > 0 && <span className="lost-note">⚠ {lost.length} char(s) lost: no rule matched</span>}</div>
            <div className="tk-row">
              {tokens.map((t, i) => (
                <span key={i} className="tk rule-tk" style={{ '--c': t.rule.color }} title={`${t.rule.type} — rule ${rules.findIndex((r) => r.id === t.rule.id) + 1}`}>
                  {t.text}
                  <i>{t.rule.type}</i>
                </span>
              ))}
              {lost.map((l, i) => <span key={`l${i}`} className="tk lost">{l.ch}</span>)}
            </div>
          </div>
          <label className="check"><input type="checkbox" checked={actions} onChange={(e) => setActions(e.target.checked)} /> apply actions (normalise values: <code>NUM → float</code>, <code>WORD → lower()</code>)</label>
          {actions && (
            <pre className="code">{`[${tokens.map((t) => `(${JSON.stringify(t.rule.type)}, ${typeof t.value === 'number' ? t.value : JSON.stringify(t.value)})`).join(', ')}]`}</pre>
          )}
          {isChallenge && (
            <div className="goals">
              <b>🎯 Challenge — make these come out as ONE token each ({goalsMet.length}/{LEXER_GOALS.length})</b>
              <div className="goal-list">
                {LEXER_GOALS.map((g) => (
                  <span key={g} className={`goal ${got.has(g) ? 'ok' : ''}`}>{got.has(g) ? '✅' : '⬜'} {g}</span>
                ))}
              </div>
              <small className="muted">Hints: some rules are switched off · the domain rule happily eats “U.S” out of “U.S.A.” · only <code>\p{'{'}Extended_Pictographic{'}'}</code> is a real emoji class (<code>\p{'{'}Emoji{'}'}</code> includes the digits!).</small>
            </div>
          )}
        </div>
      </div>
      {text === SAMPLES[3][1] && (
        <Callout kind="warn" title="No whitespace, no word boundaries">
          <code>\w+</code> happily glues <b>今日はいい天気ですね</b> into a single “word”. Languages without spaces need a statistical segmenter — which is where
          subword tokenisation shines.
        </Callout>
      )}
    </div>
  )
}

/* ------------------------------------------------------------------ nltk */
function Nltk() {
  const a = "Dr. Smith can't attend the meeting at 3.14pm."
  const b = 'The price is $12.50!!!'
  return (
    <div>
      <p className="muted">NLTK ships hybrid tokenizers: regex rules plus learned abbreviation statistics. Compare on one sentence:</p>
      <div className="tok-card"><div className="tok-head"><b>Input</b></div><code className="plainc">{a}</code></div>
      <div className="tok-card">
        <div className="tok-head"><code>wordpunct_tokenize</code><b>live</b></div>
        <Chips tokens={wordpunct(a)} />
        <small className="muted">Pure regex: “Dr.” and “3.14pm.” are torn apart.</small>
      </div>
      <div className="tok-card">
        <div className="tok-head"><code>word_tokenize / TreebankWordTokenizer</code><b>expected output</b></div>
        <Chips tokens={['Dr.', 'Smith', 'ca', "n't", 'attend', 'the', 'meeting', 'at', '3.14pm', '.']} tone="good" />
        <small className="muted">Linguistically informed: keeps “Dr.”, splits the clitic “ca|n't”, only the final period is separated.</small>
      </div>
      <div className="tok-card">
        <div className="tok-head"><code>RegexpTokenizer(r"\w+|\$[\d\.]+|\S+")</code><b>live</b></div>
        <code className="plainc">{b}</code>
        <Chips tokens={regexpTok(b)} />
        <small className="muted">Your own tokenizer: a currency rule keeps “$12.50” together.</small>
      </div>
      <Callout kind="tip" title="Solution vs. remark">
        <code>word_tokenize</code>: Punkt + Treebank rules · <code>wordpunct_tokenize</code>: pure regex split · <code>TreebankWordTokenizer</code>: linguistically informed rules.
        All of them are hybrids of regex and learned abbreviations. Weak spot: emoji, URLs and domains such as <code>OMG😂!!! www.test-site.ai</code>.
      </Callout>
    </div>
  )
}

/* ------------------------------------------------------------------ sentences */
const SENT_TEXT = 'Dr. Smith went home. He arrived at 3.14 p.m. It was late.'
const SENT_GOAL = ['Dr. Smith went home.', 'He arrived at 3.14 p.m.', 'It was late.']

function Sentences() {
  const [text, setText] = useState(SENT_TEXT)
  const [abbr, setAbbr] = useState(() => new Set())
  const mission = useMission()
  const sents = useMemo(() => splitSentences(text, new Set([...abbr].map((x) => x.toLowerCase()))), [text, abbr])
  const solved = text === SENT_TEXT && sents.length === SENT_GOAL.length && sents.every((s, i) => s === SENT_GOAL[i])
  useEffect(() => {
    if (solved) mission('w2-sent')
  }, [solved, mission])
  const flip = (a) => {
    const n = new Set(abbr)
    if (n.has(a)) n.delete(a)
    else n.add(a)
    setAbbr(n)
  }
  return (
    <div>
      <p className="muted">
        A naive splitter breaks after every <code>. ! ?</code> followed by a space. Tell it which abbreviations to respect (this is what Punkt learns from data) — and
        notice the trade-off.
      </p>
      <input className="wide" value={text} onChange={(e) => setText(e.target.value)} spellCheck="false" aria-label="Text to split into sentences" />
      <div className="presets">
        <span className="muted small-note">Known abbreviations:</span>
        {ABBREVS.map((a) => (
          <button key={a} className={`preset ${abbr.has(a) ? 'on' : ''}`} onClick={() => flip(a)}>{a}.</button>
        ))}
      </div>
      <ol className="sents">
        {sents.map((s, i) => <li key={i}>{s}</li>)}
      </ol>
      {text === SENT_TEXT && (
        <p className={`mission-hint ${solved ? 'solved' : ''}`}>
          {solved ? '✅ Perfect split: 3 sentences!' : `🎯 Mission: get exactly 3 sentences — currently ${sents.length}. Careful: “p.m.” can also END a sentence.`}
        </p>
      )}
    </div>
  )
}

/* ------------------------------------------------------------------ section */
export function LexerLab() {
  const [tab, setTab] = useState('basic')
  return (
    <Section id="lexer" num="04" emoji="🛠️" title="Lexer lab" tagline="From one regex to a cascade of pattern–action rules (lab: simple_re_tokenizer, lexer_example, nltk_tokenizers).">
      <Tabs
        tabs={[
          { id: 'basic', emoji: '🔪', label: 'Simple regex' },
          { id: 'lexer', emoji: '🛠️', label: 'Lexer builder' },
          { id: 'nltk', emoji: '📚', label: 'NLTK' },
          { id: 'sent', emoji: '✂️', label: 'Sentences' },
        ]}
        active={tab}
        onChange={setTab}
      />
      <div className="card tab-body" key={tab}>
        {tab === 'basic' && <Basic />}
        {tab === 'lexer' && <Builder />}
        {tab === 'nltk' && <Nltk />}
        {tab === 'sent' && <Sentences />}
      </div>
      <Callout kind="story" title="Why regex tokenisers eventually hit a wall">
        Language-specific rules are hard to maintain and not robust to noise or mixtures (HTML/XML/CSS attributes). Stripping prefixes and suffixes is a
        different (morphological) task, and the text's statistical properties are ignored. Real lexers (AWK, (F)lex, Quex) generate highly optimised code from such rule lists.
      </Callout>
    </Section>
  )
}
