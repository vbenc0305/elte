import React, { useEffect, useState } from 'react'
import { Section } from '../ui.jsx'
import { useMission, useXP, MISSIONS, levelOf, titleOf, LEVEL_STEP, fireConfetti } from '../xp.jsx'

/* ------------------------------------------------------------------ flashcards */
const CARDS = [
  ['ASCII', '1961, 7-bit codes incl. control characters for automating typewriters. Bit 5 (0x20) folds case.'],
  ['Control character', 'A flow-control code inside the text (LF, CR, TAB, ESC...), inherited from typewriters and telex.'],
  ['Codepage', 'A vendor-specific 8-bit table (ISO 8859, Windows, IBM/DOS, Mac). Only 0XXXXXXX agrees between all of them.'],
  ['8-bit clean', 'A non-standard, vendor-specific binary format that passes all 8 bits unharmed. Proprietary.'],
  ['Character reference / entity', 'An escape such as &aacute; or &#225; that spells a character with ASCII only. An afterthought of SGML/HTML/XML.'],
  ['Combining accent', 'A separate code point (e.g. U+0301) that attaches to the previous letter. Came too late for ISO 8859-1.'],
  ['Code point', 'The unique ID of a Unicode character, written U+XXXX. Independent of how it is stored.'],
  ['Glyph', 'The visual form of a character. Unicode separates glyphs, characters and their stored representations.'],
  ['UTF-8', 'Multi-byte (1–4) encoding. ASCII-compatible and space-efficient → the primary format today.'],
  ['UTF-16 / UTF-32', 'Wide encodings with 2 / 4-byte units. Indexable, but space-hungry and not ASCII compatible.'],
  ['Endianness', 'Byte order on different architectures: “YOU SAID BIG-ENDIAN?” → “SUOY BDIA NE-GI NAID?”'],
  ['Mojibake', 'A byte soup produced by a failed conversion — e.g. UTF-8 bytes read as Latin-1.'],
  ['Normalisation', 'Converting equivalent character sequences to one form (NFC/NFD) so that strings compare equal.'],
  ['Case folding', 'Caseless comparison that handles ß → ss. Depends on the locale (Turkish İ/ı!).'],
  ['Collation', 'The language-specific sort order. Hungarian: ..., s, sz, t, ty ...'],
  ['Homoglyph attack', 'Visually similar characters (gov.hu vs qov.hu, Cyrillic а vs Latin a) used to deceive.'],
]

export function Flashcards({ cards = CARDS, missionId = 'flashcards' }) {
  const [flipped, setFlipped] = useState(null)
  const [known, setKnown] = useState(() => new Set())
  const mission = useMission()
  useEffect(() => {
    if (known.size === cards.length) mission(missionId)
  }, [known, mission, cards, missionId])

  return (
    <div>
      <div className="fc-head">
        <h3>🃏 Flashcards</h3>
        <span className="muted">{known.size} / {cards.length} mastered — click a card to flip it</span>
      </div>
      <div className="fc-grid">
        {cards.map(([term, def], i) => (
          <div key={term} className={`fc ${flipped === i ? 'flip' : ''} ${known.has(i) ? 'known' : ''}`}>
            <div className="fc-inner" onClick={() => setFlipped(flipped === i ? null : i)} role="button" tabIndex={0} onKeyDown={(e) => e.key === 'Enter' && setFlipped(flipped === i ? null : i)}>
              <div className="fc-face front">
                <b>{term}</b>
                {known.has(i) && <span className="check">✓</span>}
              </div>
              <div className="fc-face back">
                <p>{def}</p>
                <button
                  className="btn small primary"
                  onClick={(e) => {
                    e.stopPropagation()
                    setKnown(new Set(known).add(i))
                    setFlipped(null)
                  }}
                >
                  I know it ✓
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

/* ------------------------------------------------------------------ quiz */
const QUIZ = [
  { q: 'Which bit flips an ASCII letter between upper and lower case?', o: ['Bit 7', 'Bit 5 (0x20)', 'Bit 0', 'Bit 3'], a: 1, why: 'A = 0100 0001 and a = 0110 0001 differ only in bit 5 — matching the US keyboard shift pairing.' },
  { q: 'ASCII was born in 1961. How long are its codes?', o: ['6 bits', '8 bits', '7 bits', '16 bits'], a: 2, why: '7-bit codes, which left the 8th bit of the byte free for hacking.' },
  { q: 'What happened to the spare 8th bit?', o: ['Vendors made incompatible 8-bit codepages', 'It became a parity bit everywhere', 'Unicode took it over', 'It was removed'], a: 0, why: 'ISO 8859, Windows, IBM/DOS and Mac families each defined their own upper half.' },
  { q: 'Which byte values mean the same in every 8-bit codepage?', o: ['1XXXXXXX', 'Only letters', '0XXXXXXX', 'None of them'], a: 2, why: 'Only the ASCII half is shared; the 1XXXXXXX half differs per table.' },
  { q: 'Why did UTF-8 become the primary format?', o: ['Every character takes exactly 4 bytes', 'It is ASCII-compatible and saves space', 'It avoids endianness by being 16-bit', 'It was the first standard'], a: 1, why: 'ASCII compatibility + space efficiency, with efficient conversion to wide forms.' },
  { q: 'What is mojibake?', o: ['A Japanese encoding', 'A byte soup from a failed conversion', 'An HTML entity', 'A Unicode normal form'], a: 1, why: 'E.g. UTF-8 bytes interpreted as Latin-1: árvíz → Ã¡rvÃ­z.' },
  { q: 'What is the main idea of Unicode?', o: ['Make every character 8 bits long', 'Replace ASCII with a different table', 'Separate characters from their representations', 'Store text as images'], a: 2, why: 'Every character gets a unique ID, name and features; representations are separate.' },
  { q: 'gov.hu vs. qov.hu (2018) is an example of…', o: ['A visually-similar-character (homoglyph) attack', 'A mojibake bug', 'A UTF-16 BOM issue', 'A locale sort error'], a: 0, why: 'Separating glyphs from characters opens attack surfaces such as look-alike letters.' },
  { q: 'The 2019 GitHub hack involved…', o: ['Soft hyphens', 'Locale-dependent case folding (dotless i)', 'Big-endian UTF-32', 'A broken URL encoder'], a: 1, why: 'Turkish i/İ/ı/I mappings made two different addresses collide after case conversion.' },
  { q: 'Why is "al\\u00ADma" != "alma" although they print the same?', o: ['Python bug', 'Different locale', 'Invisible soft hyphen in the first string', 'Different encodings'], a: 2, why: 'Non-printable characters are invisible but still part of the string.' },
  { q: 'Which Python error handler is NON-destructive?', o: ['ignore', 'replace', 'xmlcharrefreplace', 'none of them'], a: 2, why: '“ignore” drops characters, “replace” writes ?, but xmlcharrefreplace keeps the information as &#NNN;.' },
  { q: 'What does "ß".upper() give, and what should you use to compare caselessly?', o: ['"ß", lower()', '"SS", casefold()', '"SS", upper()', '"ss", title()'], a: 1, why: 'Length changes from 1 to 2; casefold() is designed for caseless comparison.' },
]

export function Quiz({ items = QUIZ, prefix = 'q', missionId = 'quiz-done' }) {
  const [i, setI] = useState(0)
  const [sel, setSel] = useState(null)
  const [score, setScore] = useState(0)
  const [streak, setStreak] = useState(0)
  const [best, setBest] = useState(0)
  const { award } = useXP()
  const mission = useMission()
  const done = i >= items.length
  const q = items[i]

  useEffect(() => {
    if (done && score / items.length >= 0.7) {
      mission(missionId)
      fireConfetti()
    }
  }, [done, score, mission, items, missionId])

  const answer = (k) => {
    if (sel !== null) return
    setSel(k)
    if (k === q.a) {
      setScore(score + 1)
      const s = streak + 1
      setStreak(s)
      setBest(Math.max(best, s))
      award(`${prefix}-${i}`, 5, `Warm-up question ${i + 1}`)
    } else setStreak(0)
  }
  const next = () => { setSel(null); setI(i + 1) }
  const retry = () => { setI(0); setSel(null); setScore(0); setStreak(0); setBest(0) }

  if (done) {
    const pct = Math.round((score / items.length) * 100)
    return (
      <div className="card quiz result">
        <div className="trophy">{pct >= 90 ? '🏆' : pct >= 70 ? '🎉' : '💪'}</div>
        <h3>{score} / {items.length} ({pct}%)</h3>
        <p className="muted">Best streak: {best} 🔥 — {pct >= 70 ? 'Bonus XP unlocked!' : 'Reach 70% for the bonus XP.'}</p>
        <button className="btn primary" onClick={retry}>Try again 🔁</button>
      </div>
    )
  }

  return (
    <div className="card quiz">
      <div className="quiz-top">
        <span>Question {i + 1} / {items.length}</span>
        <span className="streak">🔥 {streak}</span>
        <span>⭐ {score}</span>
      </div>
      <div className="progress-line"><div style={{ width: `${(i / items.length) * 100}%` }} /></div>
      <h3>{q.q}</h3>
      <div className="opts">
        {q.o.map((o, k) => (
          <button key={k} className={`opt ${sel !== null ? (k === q.a ? 'right' : k === sel ? 'wrong' : 'dim') : ''}`} onClick={() => answer(k)}>
            <span className="letter">{'ABCD'[k]}</span>
            {o}
          </button>
        ))}
      </div>
      {sel !== null && (
        <div className={`fix ${sel === q.a ? 'good' : 'bad'}`}>
          {sel === q.a ? '✅ Correct! ' : '❌ Not quite. '}{q.why}
          <button className="btn primary small" onClick={next}>{i === items.length - 1 ? 'Finish' : 'Next →'}</button>
        </div>
      )}
    </div>
  )
}

export function Study() {
  return (
    <Section id="study" num="10" emoji="🎯" title="Warm-up arena" tagline="Lock in the knowledge: flashcards first, then a 12-question quiz.">
      <Flashcards />
      <Quiz />
    </Section>
  )
}

/* ------------------------------------------------------------------ trophies */
export function Trophies({ week = 1, num = '11', quizLength = QUIZ.length, quizPrefix = 'q' }) {
  const { done, xp, reset } = useXP()
  const level = levelOf(xp)
  const missions = MISSIONS.filter((m) => (m.week || 1) === week)
  const maxXp = missions.reduce((a, m) => a + m.xp, 0) + quizLength * 5
  const weekIds = new Set(missions.map((m) => m.id))
  const weekXp = Object.entries(done)
    .filter(([id]) => weekIds.has(id) || id.startsWith(`${quizPrefix}-`))
    .reduce((a, [, v]) => a + v.xp, 0)
  const count = missions.filter((m) => done[m.id]).length
  return (
    <Section id="trophies" num={num} emoji="🏅" title="Trophy room" tagline="Everything you've unlocked so far.">
      <div className="card">
        <div className="trophy-head">
          <div>
            <b className="big-num">{weekXp}</b> <span className="muted">/ {maxXp} XP this week · {xp} XP in total</span>
            <p>Level {level} — <b>{titleOf(level)}</b> · {count}/{missions.length} missions</p>
          </div>
          <div className="level-ring" style={{ '--p': `${((xp % LEVEL_STEP) / LEVEL_STEP) * 100}%` }}><span>{level}</span></div>
        </div>
        <div className="missions">
          {missions.map((m) => (
            <div key={m.id} className={`mission ${done[m.id] ? 'done' : ''}`}>
              <span className="m-emoji">{done[m.id] ? m.emoji : '🔒'}</span>
              <span className="m-label">{m.label}</span>
              <b>+{m.xp}</b>
            </div>
          ))}
        </div>
        <button className="btn" onClick={() => { if (window.confirm('Reset all progress?')) reset() }}>Reset progress</button>
      </div>
    </Section>
  )
}
