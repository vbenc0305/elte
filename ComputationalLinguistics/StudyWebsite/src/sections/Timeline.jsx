import React, { useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'

const EVENTS = [
  {
    id: 'print', when: 'Printing era', emoji: '🖨️', title: 'Printing',
    text: 'The first "computerisation" of language: until then it was passed on from person to person through a medium. It started with Western Latin languages (German, English) and was not democratic — big machines controlled by few people.',
    take: 'First wave of standardisation. Printing used only uppercase letters at first; lowercase came later.',
  },
  {
    id: 'jacquard', when: '1804', emoji: '🧶', title: 'Jacquard punch cards',
    text: 'Punch cards were first industrialised in weaving, later picked up by IBM. Today IBM z/VM even offers virtual punch cards.',
    take: 'Binary encoding in groups of 6, 7 or 8 holes — memory was expensive (cf. quantization).',
  },
  {
    id: 'braille', when: '1815 · 1821', emoji: '⠃', title: 'Night writing & Braille',
    text: 'Ciphers bound to a medium: touch instead of sight. Night writing (1815) and the Braille code (1821).',
    take: 'Limited number of symbols, limited bandwidth, can be intercepted — the problem of noise and error correction was delegated to the medium.',
  },
  {
    id: 'morse', when: '1840', emoji: '📡', title: 'Morse code',
    text: 'Like smoke, flag, light signals or whistling: an encoding tied to a physical medium (air, cable, ...).',
    take: 'Hacks get invented to suit afterthoughts — just like design patterns in programming languages.',
  },
  {
    id: 'typewriter', when: 'Late 1800s', emoji: '⌨️', title: 'The typewriter',
    text: 'Made printing accessible to everyone. It gave us characters, keyboard layouts and key codes, plus (flow)control characters in the text. Automated typewriters became the telegraph exchange → telex.',
    take: 'Typography and text formatting were separated from encoding (or hacked afterwards, e.g. letter-spacing for emphasis). Fun fact: you can hook a Unix system to a Telex and use it as a terminal!',
  },
  {
    id: 'barcode', when: '1949 · 1971 · 1994', emoji: '▮▯▮', title: 'Barcode → UPC → QR',
    text: 'Optical codes keep the same story: a fixed set of symbols, a physical medium, noise, error correction.',
    take: 'This leads to networks, cryptography, steganography... but we resist following that lead.',
  },
  {
    id: 'ascii', when: '1961', emoji: '🔤', title: 'ASCII is born',
    text: 'The first wide-spread character encoding standard. 7-bit codes, including control characters to automate typewriters.',
    take: 'It relies heavily on bit-shifting magic: flipping bit 5 corresponds exactly to the US keyboard shift pairing.',
  },
  {
    id: '8bit', when: '1970s–80s', emoji: '🧱', title: 'The 8-bit codepage zoo',
    text: 'Computers settled on 8-bit bytes but ASCII used only 7. The spare bit invited hacking: ISO 8859, Windows, IBM (DOS) and Mac families, each with its own table.',
    take: 'Only 0XXXXXXX means the same everywhere. Different languages cannot share a document.',
  },
  {
    id: 'entities', when: 'SGML / HTML', emoji: '&;', title: 'Entities & escapes',
    text: 'Another afterthought: &aacute; = a + "acute". Does not solve the problem, just moves the complexity from vendor-wise to format-wise. ISO 8859-1 became the most-used 8-bit standard because other characters were added as references.',
    take: 'Combining accents came too late. And "8-bit clean" binary formats are non-standard, vendor-specific and proprietary.',
  },
  {
    id: 'unicode', when: '1991', emoji: '🌍', title: 'Unicode',
    text: 'Two competing standards (UCS and Unicode) join forces. Idea: separate characters from their representations; every character has a unique ID, a name and many features (casing, printable, LTR/RTL).',
    take: 'Keep compatibility, do not waste space, represent everything, be future-proof — without ruining it with afterthoughts.',
  },
  {
    id: 'emoji', when: '2010 → 2022', emoji: '😀', title: 'Emoji evolve',
    text: '2010: emoji arrive. 2012: users reinterpret them with slang meanings — like in a real language. 2015: modifiers (sex, skin tone). 2022: anti-vax groups use the carrot instead of a vaccine.',
    take: 'Language lives even in a standardised character set.',
  },
]

const LEGACY = ['Characters, keyboard layouts, key codes', 'Typography ≠ encoding', 'Books vs. scrolls', 'Control characters (CR, LF, TAB...)', 'Telex as terminal']

export function Timeline() {
  const [sel, setSel] = useState('print')
  const [seen, setSeen] = useState(() => new Set(['print']))
  const mission = useMission()
  const ev = EVENTS.find((e) => e.id === sel)

  const pick = (id) => {
    setSel(id)
    const s = new Set(seen).add(id)
    setSeen(s)
    if (s.size >= 5) mission('timeline')
  }

  return (
    <Section id="history" num="01" emoji="🕰️" title="From printing to Unicode" tagline="Click through the history of squeezing language into machines.">
      <div className="timeline" role="list">
        {EVENTS.map((e) => (
          <button key={e.id} role="listitem" className={`tl-node ${sel === e.id ? 'on' : ''} ${seen.has(e.id) ? 'seen' : ''}`} onClick={() => pick(e.id)}>
            <span className="tl-emoji">{e.emoji}</span>
            <span className="tl-when">{e.when}</span>
            <span className="tl-title">{e.title}</span>
          </button>
        ))}
      </div>
      <div className="card tl-detail" key={ev.id}>
        <h3>
          {ev.emoji} {ev.title} <small>{ev.when}</small>
        </h3>
        <p>{ev.text}</p>
        <p className="take">
          <b>Takeaway:</b> {ev.take}
        </p>
        <div className="progress-line">
          <div style={{ width: `${(seen.size / EVENTS.length) * 100}%` }} />
        </div>
        <small className="muted">{seen.size} / {EVENTS.length} events explored {seen.size >= 5 ? '✅' : '(open 5 for XP)'}</small>
      </div>

      <div className="card">
        <h3>⌨️ What the typewriter left us</h3>
        <div className="chips">
          {LEGACY.map((l) => (
            <span className="chip" key={l}>{l}</span>
          ))}
        </div>
      </div>

      <Callout kind="tip" title="Exam-style insight">
        Every encoding problem in this lecture is a <b>medium problem</b> or an <b>afterthought</b>. Ask of each standard:
        <i> what did it assume, and who got left out?</i>
      </Callout>
    </Section>
  )
}
