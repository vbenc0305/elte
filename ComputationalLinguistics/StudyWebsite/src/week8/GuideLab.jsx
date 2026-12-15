import React, { useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'
import { cohen, kappaVerdict } from '../lib/agree.js'

const LABELS = ['COMPLAINT', 'QUESTION', 'PRAISE', 'OTHER']
const COLORS = { COMPLAINT: '#ff6b7a', QUESTION: '#36e2ff', PRAISE: '#5cff9d', OTHER: '#a4a8cc' }
const C = 'COMPLAINT'
const Q = 'QUESTION'
const P = 'PRAISE'
const O = 'OTHER'

// a / b = what the two annotators did with guide v0; gold = adjudicated label; rule = the guide rule that settles it
const ITEMS = [
  { text: 'Where is my order #4412?', gold: Q, a: Q, b: Q },
  { text: 'Thanks, the new update is fantastic!', gold: P, a: P, b: P },
  { text: 'Hi there 👋', gold: O, a: O, b: O },
  { text: 'My card was charged twice. Can you refund me?', gold: C, a: C, b: Q, rule: 'tie' },
  { text: 'Great, another crash. Really love this app.', gold: C, a: P, b: C, rule: 'sarcasm' },
  { text: 'Your email said “We value you!” but my account is still locked.', gold: C, a: P, b: C, rule: 'quote' },
  { text: '👍👍👍', gold: O, a: P, b: O, rule: 'emoji' },
  { text: 'teh pasword reset dosnt work', gold: C, a: O, b: C, rule: 'typo' },
  { text: 'Is the premium plan worth it?', gold: Q, a: Q, b: Q },
  { text: 'ok.', gold: O, a: O, b: P, rule: 'other' },
  { text: 'Love the dark mode, but the export button is broken.', gold: C, a: P, b: C, rule: 'tie' },
  { text: 'Support was quick and polite.', gold: P, a: P, b: P },
  { text: 'Where can I download my invoice?', gold: Q, a: Q, b: Q },
  { text: 'Best customer service ever', gold: P, a: P, b: P },
]

const RULES = [
  { id: 'tie', emoji: '⚖️', title: 'Precedence & tie-breaker', text: 'If a message mixes dimensions, check in order: COMPLAINT > QUESTION > PRAISE.' },
  { id: 'sarcasm', emoji: '🙃', title: 'Sarcasm', text: 'Label the intended meaning, not the surface words. Add 5 worked examples.' },
  { id: 'quote', emoji: '❝', title: 'Quoted text', text: 'Never label quoted text; judge only the author’s own words.' },
  { id: 'emoji', emoji: '👍', title: 'Emoji-only messages', text: 'No text evidence → OTHER. With text, follow the text.' },
  { id: 'typo', emoji: '⌨️', title: 'Typos & noise', text: 'Read through typos and code-switching; label as if the text were normalised.' },
  { id: 'other', emoji: '🗃️', title: 'Decision rule for OTHER', text: 'OTHER = greeting, spam, acknowledgement or insufficient context — never “unclear but long”.' },
  { id: 'discuss', emoji: '🗣️', title: 'Annotators discuss every item together', text: 'Looks friendly… but it breaks independence.', bad: true },
]

export function GuideLab() {
  const mission = useMission()
  const [order, setOrder] = useState([])
  const on = new Set(order)
  const discuss = on.has('discuss')

  const labelsFor = (who) =>
    ITEMS.map((it) => {
      if (discuss) return it.a
      if (it.rule && on.has(it.rule)) return it.gold
      return it[who]
    })
  const A = labelsFor('a')
  const B = labelsFor('b')
  const stats = cohen(A, B, LABELS)
  const accA = A.filter((l, i) => l === ITEMS[i].gold).length
  const accB = B.filter((l, i) => l === ITEMS[i].gold).length
  const disagree = A.filter((l, i) => l !== B[i]).length
  const [verdict, tone] = kappaVerdict(stats.kappa)

  const toggle = (id) => {
    const next = on.has(id) ? order.filter((x) => x !== id) : [...order, id]
    setOrder(next)
    const nd = new Set(next)
    const a = ITEMS.map((it) => (it.rule && nd.has(it.rule) ? it.gold : it.a))
    const b = ITEMS.map((it) => (it.rule && nd.has(it.rule) ? it.gold : it.b))
    if (!nd.has('discuss') && cohen(a, b, LABELS).kappa >= 0.8) mission('w8-pilot')
  }

  return (
    <Section
      id="guide"
      num="01"
      emoji="📜"
      title="The annotation guide"
      tagline="Run a pilot, read the disagreements, patch the guide — and watch κ climb. Independence is sacred."
    >
      <div className="card">
        <h3>Pilot round: 14 support messages, 2 independent annotators</h3>
        <p className="muted">
          Task: label each message <code>COMPLAINT</code> / <code>QUESTION</code> / <code>PRAISE</code> / <code>OTHER</code>. Every red row is a
          disagreement. Add guide rules from the right to settle them — each rule turns a rationale into a guideline example.
        </p>

        <div className="grid-2">
          <div>
            <div className="guide-items">
              {ITEMS.map((it, i) => {
                const ok = A[i] === B[i]
                const fixed = it.rule && on.has(it.rule)
                return (
                  <div key={i} className={`guide-item ${ok ? 'agree' : 'dis'}`}>
                    <span className="g-text">{it.text}</span>
                    <span className="g-chips">
                      <span className="tk" style={{ '--c': COLORS[A[i]] }}>A: {A[i]}</span>
                      <span className="tk" style={{ '--c': COLORS[B[i]] }}>B: {B[i]}</span>
                      <span className={`pill ${ok ? 'good' : 'bad'}`}>{ok ? '✓' : '✗'}</span>
                    </span>
                    {fixed && <small className="g-note">📘 settled by “{RULES.find((r) => r.id === it.rule).title}”</small>}
                  </div>
                )
              })}
            </div>
          </div>

          <div>
            <h4>Guide rules (click to add / remove)</h4>
            <div className="rule-list">
              {RULES.map((r) => (
                <button key={r.id} className={`rule ${on.has(r.id) ? 'on' : ''} ${r.bad ? 'bad' : ''}`} onClick={() => toggle(r.id)}>
                  <b>{r.emoji} {r.title}</b>
                  <span>{r.text}</span>
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="kappa-meter">
          <div className="km-track">
            <div className={`km-fill ${tone}`} style={{ width: `${Math.max(0, stats.kappa) * 100}%` }} />
            <i className="km-mark" style={{ left: '80%' }} title="the famous 0.80 line" />
          </div>
          <div className="morph-meta">
            <span>Guide <b>v0.{order.length}</b></span>
            <span>Raw agreement: <b>{(stats.po * 100).toFixed(0)}%</b></span>
            <span>Cohen’s κ: <b className={tone === 'good' ? 'green' : 'yellow'}>{stats.kappa.toFixed(2)}</b></span>
            <span>Disagreements: <b>{disagree}</b></span>
            <span>Accuracy vs. adjudicated gold: A <b>{accA}/14</b> · B <b>{accB}/14</b></span>
          </div>
          <p className="muted small-note">{verdict}. The 0.80 mark is a rule of thumb, never a substitute for error analysis.</p>
        </div>

        {discuss && (
          <Callout kind="warn" title="Inflated by mutual influence!">
            Agreement shot up to κ = {stats.kappa.toFixed(2)}, yet accuracy against the adjudicated gold is only {accA}/14 — the annotators now share the
            same mistakes. Discussion is only allowed <b>after</b> the guide has been tested; until then the coordinator mediates and updates the guide.
          </Callout>
        )}

        {order.length > 0 && (
          <div className="changelog">
            <h4>Change log (version everything → Git)</h4>
            {order.map((id, i) => {
              const r = RULES.find((x) => x.id === id)
              return (
                <div key={id}><code>v0.{i + 1}</code> {r.emoji} {r.title}{r.bad ? ' — ⚠️ reverted by the coordinator?' : ''}</div>
              )
            })}
          </div>
        )}
        <p className="mission-hint">🎯 Mission: reach κ ≥ 0.80 by fixing the guide — without letting annotators discuss (+20 XP).</p>
      </div>

      <div className="grid-3">
        <div className="mini"><b>🎯 Operational labels</b><span>Define every label by observable behaviour — “contains a request for information”, not “sounds curious”.</span></div>
        <div className="mini"><b>🌳 Decision tree</b><span>Order of checks, tie-breakers and escalation. Make it mechanic — annotators overthink everything.</span></div>
        <div className="mini"><b>💎 Rationales</b><span>Record why a hard item got its label, then turn it into a guideline example. The most precious part.</span></div>
      </div>
      <Callout kind="tip" title="Avoid labels that mix dimensions">
        Don’t create <code>NEGATIVE-URGENT</code>. Split it into two dimensions (sentiment + urgency), or define a hierarchy and decide whether you go
        top-down or bottom-up. Use <code>OTHER</code> / <code>UNKNOWN</code> / <code>INSUFFICIENT CONTEXT</code> only with clear decision rules.
      </Callout>
    </Section>
  )
}
