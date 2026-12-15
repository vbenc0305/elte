import React, { useMemo, useState } from 'react'
import { Section } from '../ui.jsx'
import { hex, utf8Bytes } from '../lib/text.js'

const FLOATERS = ['A', 'á', 'ő', 'ű', 'ß', 'İ', 'ı', 'Ж', 'λ', 'あ', '日', 'ع', '😀', '👍', '0x41', '1011', '&aacute;', '%C3%A1', 'U+1F600', '\\n', '€', '¿', 'ñ', 'ø']

export function Hero() {
  const [text, setText] = useState('Árvíztűrő 😀 ß')
  const floaters = useMemo(
    () =>
      FLOATERS.map((g, i) => ({
        g,
        left: (i * 37) % 100,
        top: (i * 53) % 100,
        size: 18 + ((i * 7) % 34),
        delay: -((i * 1.7) % 12),
        dur: 10 + ((i * 3) % 9),
      })),
    [],
  )
  const chars = Array.from(text).slice(0, 24)

  return (
    <header className="hero" id="top">
      <div className="floaters" aria-hidden="true">
        {floaters.map((f, i) => (
          <span
            key={i}
            style={{ left: `${f.left}%`, top: `${f.top}%`, fontSize: f.size, animationDelay: `${f.delay}s`, animationDuration: `${f.dur}s` }}
          >
            {f.g}
          </span>
        ))}
      </div>
      <div className="hero-inner">
        <p className="eyebrow">Computational Linguistics · Week 1</p>
        <h1>
          Characters <span className="amp">&amp;</span> <span className="grad">Encodings</span> Quest
        </h1>
        <p className="lead">
          How did we get from typewriters to emoji? Poke, flip, break and fix text — and earn XP while you learn
          why <code>"ő" == "ő"</code> is sometimes <em>False</em>.
        </p>

        <div className="poke">
          <label htmlFor="poke-input">✏️ Type anything, then hover over the characters:</label>
          <input id="poke-input" value={text} onChange={(e) => setText(e.target.value)} spellCheck="false" />
          <div className="poke-chips">
            {chars.map((ch, i) => {
              const cp = ch.codePointAt(0)
              const bytes = utf8Bytes(ch)
              return (
                <div className="poke-chip" key={i} tabIndex={0}>
                  <span className="big">{ch === ' ' ? '␣' : ch}</span>
                  <span className="cp">U+{hex(cp, 4)}</span>
                  <span className="tip">
                    UTF-8: {bytes.map((b) => hex(b)).join(' ')}
                    <br />
                    {bytes.length} byte{bytes.length > 1 ? 's' : ''}
                  </span>
                </div>
              )
            })}
          </div>
        </div>

        <a className="cta" href="#briefing">
          Start the quest ↓
        </a>
      </div>
    </header>
  )
}

const GRADES = [
  { id: 'w', label: 'Warm-ups', color: '#36e2ff', desc: 'Every week in Canvas: 10 short questions.' },
  { id: 'm', label: 'Midterm', color: '#7c5cff', desc: '30 questions in Canvas (tentative: March 27th).' },
  { id: 'e', label: 'Endterm', color: '#ff6bd6', desc: '30 questions in Canvas (tentative: May 15th).' },
  { id: 'p', label: 'Project / Exam', color: '#ffd23f', desc: 'Project with an oral report, or an oral exam.' },
]
const TOPICS = [
  'Characters & Encodings',
  'Tokenisation & regex',
  'Morphology, POS & n-grams',
  'Corpus querying, mosaic n-grams',
  'Parsing & its problems',
  'Lexical resources & constructions',
  'Analogy & embeddings',
]

export function Briefing() {
  const [hot, setHot] = useState('w')
  const active = GRADES.find((g) => g.id === hot)
  const stops = GRADES.map((g, i) => `${g.color} ${i * 25}% ${(i + 1) * 25}%`).join(', ')

  return (
    <Section id="briefing" num="00" emoji="🧭" title="Mission briefing" tagline="What this course is about and how you'll be graded.">
      <div className="grid-2">
        <div className="card">
          <h3>Grading — 4 × 25%</h3>
          <div className="donut-wrap">
            <div className="donut" style={{ background: `conic-gradient(${stops})` }}>
              <div className="donut-hole">
                <b>25%</b>
                <span>{active.label}</span>
              </div>
            </div>
            <ul className="legend">
              {GRADES.map((g) => (
                <li key={g.id}>
                  <button className={hot === g.id ? 'on' : ''} onMouseEnter={() => setHot(g.id)} onFocus={() => setHot(g.id)} onClick={() => setHot(g.id)}>
                    <i style={{ background: g.color }} /> {g.label}
                  </button>
                </li>
              ))}
            </ul>
          </div>
          <p className="muted">{active.desc}</p>
          <ul className="plain">
            <li>🏫 Lab attendance is <b>compulsory</b>; lectures are recommended.</li>
            <li>📅 11 weeks, one with substitution (check Canvas for dates).</li>
          </ul>
        </div>
        <div className="card">
          <h3>The road ahead</h3>
          <ol className="roadmap">
            {TOPICS.map((t, i) => (
              <li key={t} className={i === 0 ? 'now' : ''}>
                <span className="dot">{i === 0 ? '📍' : i + 1}</span> {t}
              </li>
            ))}
          </ol>
          <p className="muted">
            Strong linguistic focus, mainly on <b>Hungarian</b>, generalised to other languages. The course focuses on
            <i> problems</i> rather than solutions: <q>If large language models are the solution, what was the problem again?</q>
          </p>
        </div>
      </div>
    </Section>
  )
}
