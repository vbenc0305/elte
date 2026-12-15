import React, { useState } from 'react'
import { Section, CopyChip } from '../ui.jsx'
import { decodeBytes, encodeText, asciiEncode } from '../lib/text.js'

const W = 'árvíztűrőtükörfúrógép'

const SNIPPETS = [
  {
    id: 'types',
    title: 'str vs bytes',
    emoji: '🔀',
    code: `s = 'this is a string'      # characters (Unicode)
b = b'this is a string'     # bytes (ASCII + escapes only)
b2 = s.encode("UTF-8")      # str  -> bytes
s2 = b.decode("UTF-8")      # bytes -> str
open("input.txt", encoding="UTF-8")   # text mode: ALWAYS give the encoding
open("input.txt", "rb")               # binary mode: no encoding`,
    result: () => 'True True  — the types differ, the content is the same.',
    tip: 'Text mode accepts/yields str; binary mode accepts/yields bytes. If a function accepts both, the output type follows the input type (os.listdir(b".") → bytes).',
  },
  {
    id: 'errors',
    title: 'Error handlers',
    emoji: '🧯',
    code: `s = "árvíztűrőtükörfúrógép"
s.encode("ASCII", "xmlcharrefreplace")   # non-destructive
s.encode("ASCII", "ignore")             # destructive!
s.encode("ASCII", "replace")            # destructive!`,
    result: () => `${asciiEncode(W, 'xmlcharrefreplace')}\n${asciiEncode(W, 'ignore')}\n${asciiEncode(W, 'replace')}`,
    tip: 'Never use destructive handlers in production.',
  },
  {
    id: 'wrong',
    title: 'Wrong decoding',
    emoji: '🧟',
    code: `s.encode("latin2").decode("latin1")   # ő, ű break
s.encode("UTF-8").decode("latin1")    # mojibake`,
    result: () => `${decodeBytes(encodeText(W, 'latin2').bytes, 'latin1')}\n${decodeBytes(encodeText(W, 'utf8').bytes, 'latin1')}`,
    tip: 'Reversible: the bytes are the same, only the interpretation changed.',
  },
  {
    id: 'invisible',
    title: 'Invisible characters',
    emoji: '👻',
    code: `s_normal = "alma"
s = "al\\u00ADma"          # soft hyphen
s == s_normal             # False
s.replace("\\u00AD", "") == s_normal   # True`,
    result: () => 'False\nTrue',
    tip: 'Printed form looks the same, comparison does not.',
  },
  {
    id: 'unicodedata',
    title: 'unicodedata & regex',
    emoji: '🔬',
    code: `import unicodedata, re, regex
unicodedata.name("ő")        # 'LATIN SMALL LETTER O WITH DOUBLE ACUTE'
unicodedata.category("ő")    # 'Ll'
re.findall(r"\\d+", "Thai numbers: \\u0e55\\u0e57 , 57")   # \\d is Unicode-aware
re.findall(r"\\p{Decimal_Number}+", s)   # re.PatternError!
regex.findall(r"\\p{Decimal_Number}+", s) # works: third-party "regex"`,
    result: () => "['๕๗', '57']  ← \\d matches Thai digits too",
    tip: 'Python’s built-in re has no \\p{...} escapes — use the third-party regex module.',
  },
  {
    id: 'escapes',
    title: 'html / urllib / json',
    emoji: '📦',
    code: `html.unescape("&#225;&#114;&#118;...")      # decimal or hex references
html.escape("á & < > ' \\"")                 # only syntax chars!
urllib.parse.quote("árvíz & <")             # %C3%A1rv%C3%ADz...
json.dumps(["árvíz"])                       # "\\u00e1rv\\u00edz" (ASCII-safe)
json.dumps(["árvíz"], ensure_ascii=False)   # keeps real characters`,
    result: () => `"\\u00e1rv\\u00edz"   vs   "árvíz"`,
    tip: 'quote/unquote = URL; escape/unescape = HTML; dump(s)/load(s) = JSON.',
  },
  {
    id: 'casefold',
    title: 'Case oddities',
    emoji: '🔠',
    code: `s = "ß"
s.upper()                         # 'SS'  (length 1 -> 2)
s.upper().lower() == s            # False
s.casefold() == s.upper().casefold()   # True
".".isupper(), ".".islower()      # False, False`,
    result: () => `${'ß'.toUpperCase()}\n${String('ß'.toUpperCase().toLowerCase() === 'ß')}\nTrue\nFalse False`,
    tip: 'Use casefold() for caseless comparison. For locale-aware conversion use PyICU (UnicodeString(...).toUpper(Locale("TR"))).',
  },
  {
    id: 'sort',
    title: 'Locale sorting',
    emoji: '🔤',
    code: `sorted(["A","Á","ő","Ű","B","e","a","ny","gy","z","k","4","13"])  # binary
locale.setlocale(locale.LC_ALL, "hu_HU.UTF-8")
sorted(words, key=locale.strxfrm)                                   # Hungarian`,
    result: () => {
      const w = ['A', 'Á', 'ő', 'Ű', 'B', 'e', 'a', 'ny', 'gy', 'z', 'k', '4', '13']
      return `${[...w].sort().join(' ')}\n${[...w].sort(new Intl.Collator('hu').compare).join(' ')}`
    },
    tip: 'First line: binary order. Second line: Hungarian order (computed live in your browser via Intl.Collator).',
  },
  {
    id: 'detect',
    title: 'Encoding detection',
    emoji: '🕵️',
    code: `from chardet import detect                      # Latin-2/Hungarian support disabled long ago
from charset_normalizer import detect           # tries decoding, reports confidence
detect('árvíztűrőtükörfúrógép'.encode('latin2'))`,
    result: () => 'Detection is not an exact science — expect a guess plus a confidence score.',
    tip: 'Better approach: try to decode the text and choose the best encoding for it.',
  },
]

export function PyLab() {
  const [open, setOpen] = useState('errors')
  return (
    <Section id="lab" num="09" emoji="🐍" title="Python lab cheat-sheet" tagline="The practical consequences from lab1.py — with live results.">
      <div className="acc">
        {SNIPPETS.map((s) => {
          const on = open === s.id
          return (
            <div key={s.id} className={`acc-item ${on ? 'on' : ''}`}>
              <button className="acc-head" onClick={() => setOpen(on ? null : s.id)} aria-expanded={on}>
                <span>{s.emoji} {s.title}</span>
                <i>{on ? '–' : '+'}</i>
              </button>
              {on && (
                <div className="acc-body">
                  <div className="code-wrap">
                    <pre className="code">{s.code}</pre>
                    <CopyChip text={s.code} />
                  </div>
                  <div className="result"><span>▶ output</span><pre>{s.result()}</pre></div>
                  <p className="muted">💡 {s.tip}</p>
                </div>
              )}
            </div>
          )
        })}
      </div>
    </Section>
  )
}
