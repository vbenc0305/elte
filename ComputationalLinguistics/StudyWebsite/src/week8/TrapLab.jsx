import React, { useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'

const TRAPS = [
  ['imbalance', 'Imbalance illusion', '⚖️'],
  ['aggregate', 'One score hides all', '📊'],
  ['small', 'Small-sample overconfidence', '🔬'],
  ['llm', 'Fluent = gold', '🤖'],
  ['wellbeing', 'Ignored well-being', '🫥'],
  ['confirm', 'Confirmation bias', '🧲'],
  ['keyword', 'Keyword reading', '🔑'],
  ['implicit', 'Ignoring implicit meaning', '🌫️'],
]

const CASES = [
  {
    trap: 'imbalance',
    text: 'Two annotators label 1,000 tweets as toxic / not toxic. They agree on 96% — yet κ = 0.18, and the 12 genuinely toxic tweets are mostly disputed.',
    fix: 'Per-class agreement, resampling, and reading κ together with the label distribution.',
  },
  {
    trap: 'aggregate',
    text: 'The report says “κ = 0.78 — above 0.75, ship it!” But the SARCASM label alone has κ = 0.21, and one annotator drives most disagreements.',
    fix: 'Per-class and per-slice quality, pairwise agreement, and adjudicated accuracy — never a universal threshold instead of error analysis.',
  },
  {
    trap: 'small',
    text: 'A pilot of 20 items gives 85% accuracy, so the team declares that the model beats the 80% baseline.',
    fix: 'Report confidence intervals: 17/20 → roughly [64%, 95%], overlapping the baseline.',
  },
  {
    trap: 'llm',
    text: 'A pre-annotation LLM writes confident, fluent labels with convincing rationales. Annotators accept them and the errors enter the gold set.',
    fix: 'Keep model suggestions separate from human labels; audit pre-annotations and swap default values constantly.',
  },
  {
    trap: 'wellbeing',
    text: 'Annotators on a toxic-content queue work 8 hours a day with no breaks or escalation route. Soon most items get labelled OTHER.',
    fix: 'Treat annotators as partners: exposure limits, opt-out routes, support and social management.',
  },
  {
    trap: 'confirm',
    text: 'An annotator decides within a second that the message is a complaint — then reads every later clue, even compliments, as supporting that view.',
    fix: 'Decision trees that force checking contradictory evidence; reviewers who see the rationale.',
  },
  {
    trap: 'keyword',
    text: 'Every message containing “kill” is labelled VIOLENT — including “this joke kills me”.',
    fix: 'Operational definitions + counter-examples; label the whole example, not individual elements.',
  },
  {
    trap: 'implicit',
    text: '“It would be a shame if something happened to your shop” is labelled NEUTRAL because it contains no explicit threat words.',
    fix: 'Guide sections on indirect meaning, with borderline and high-risk examples.',
  },
]

export function TrapLab() {
  const mission = useMission()
  const [i, setI] = useState(0)
  const [sel, setSel] = useState(null)
  const [score, setScore] = useState(0)
  const done = i >= CASES.length
  const c = CASES[i]

  const pick = (id) => {
    if (sel) return
    setSel(id)
    if (id === c.trap) {
      const s = score + 1
      setScore(s)
      if (s >= 6) mission('w8-traps')
    }
  }
  const next = () => {
    setSel(null)
    setI(i + 1)
  }
  const retry = () => {
    setI(0)
    setSel(null)
    setScore(0)
  }

  return (
    <Section
      id="traps"
      num="05"
      emoji="🪤"
      title="Interpretation traps"
      tagline="Eight ways good-looking annotation numbers mislead you. Name the trap for each case."
    >
      <div className="card">
        {done ? (
          <div className="quiz result">
            <div className="trophy">{score >= 7 ? '🏆' : score >= 6 ? '🎉' : '💪'}</div>
            <h3>{score} / {CASES.length} traps identified</h3>
            <p className="muted">{score >= 6 ? 'Statistics to the rescue!' : 'Reach 6 for the XP.'}</p>
            <button className="btn primary" onClick={retry}>Play again 🔁</button>
          </div>
        ) : (
          <>
            <div className="quiz-top">
              <span>Case {i + 1} / {CASES.length}</span>
              <span>⭐ {score}</span>
            </div>
            <div className="progress-line"><div style={{ width: `${(i / CASES.length) * 100}%` }} /></div>
            <div className="mystery"><b>🕵️ Case file:</b> {c.text}</div>
            <div className="trap-grid">
              {TRAPS.map(([id, label, emoji]) => (
                <button
                  key={id}
                  className={`opt ${sel ? (id === c.trap ? 'right' : id === sel ? 'wrong' : 'dim') : ''}`}
                  onClick={() => pick(id)}
                >
                  <span className="letter">{emoji}</span>
                  {label}
                </button>
              ))}
            </div>
            {sel && (
              <div className={`fix ${sel === c.trap ? 'good' : 'bad'}`}>
                {sel === c.trap ? '✅ Spot on! ' : `❌ It was “${TRAPS.find((t) => t[0] === c.trap)[1]}”. `}
                <span>Antidote: {c.fix}</span>
                <button className="btn primary small" onClick={next}>{i === CASES.length - 1 ? 'Finish' : 'Next →'}</button>
              </div>
            )}
          </>
        )}
        <p className="mission-hint">🎯 Mission: identify at least 6 of 8 traps (+20 XP).</p>
      </div>

      <div className="grid-2">
        <Callout kind="fun" title="Active learning has a dark side">
          Showing annotators only examples that are hard for the model speeds up fatigue, and what is hard for the model may be easy for humans (and vice versa).
          It can introduce systematic machine bias that slips through checks — so swap defaults constantly and keep checking for improvement to find the stopping condition.
        </Callout>
        <Callout kind="tip" title="Bias comes from everywhere">
          Annotator judgments reflect language, culture, domain assumptions and policy choices; machine annotation inherits the bias of its training data.
          Prefer multiple-choice, but offer free input as an option, too — pre-annotation discrepancies are easier to fix that way than by re-running the model.
        </Callout>
      </div>
    </Section>
  )
}
