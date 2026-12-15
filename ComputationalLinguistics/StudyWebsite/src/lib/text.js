// Small text / encoding toolbox used by all interactive sections.

const safeCp = (n) => {
  try {
    return String.fromCodePoint(n)
  } catch {
    return '\uFFFD'
  }
}

export const hex = (n, pad = 2) => n.toString(16).toUpperCase().padStart(pad, '0')
export const bin = (n, pad = 8) => n.toString(2).padStart(pad, '0')

export const codePoints = (s) => Array.from(s).map((c) => c.codePointAt(0))
export const utf8Bytes = (s) => Array.from(new TextEncoder().encode(s))

export function utf16Units(s) {
  const u = []
  for (let i = 0; i < s.length; i++) u.push(s.charCodeAt(i))
  return u
}

// ---------------------------------------------------------------- control chars
const CONTROL_NAMES = [
  'NUL', 'SOH', 'STX', 'ETX', 'EOT', 'ENQ', 'ACK', 'BEL', 'BS', 'TAB', 'LF', 'VT', 'FF', 'CR', 'SO', 'SI',
  'DLE', 'DC1', 'DC2', 'DC3', 'DC4', 'NAK', 'SYN', 'ETB', 'CAN', 'EM', 'SUB', 'ESC', 'FS', 'GS', 'RS', 'US',
]
export function controlName(n) {
  if (n < 32) return CONTROL_NAMES[n]
  if (n === 127) return 'DEL'
  return null
}
/** Visible stand-in for a byte value (control pictures for invisible ones). */
export function visibleChar(n) {
  if (n < 32) return String.fromCharCode(0x2400 + n)
  if (n === 32) return '␣'
  if (n === 127) return '␡'
  return String.fromCharCode(n)
}

// ---------------------------------------------------------------- 8-bit encodings
export const ENCODINGS = [
  { id: 'latin1', td: 'windows-1252', label: 'Latin-1 / Win-1252', region: 'Western Europe' },
  { id: 'latin2', td: 'iso-8859-2', label: 'ISO 8859-2 (Latin-2)', region: 'Central Europe 🇭🇺' },
  { id: 'cp1250', td: 'windows-1250', label: 'Windows-1250', region: 'Central Europe (Windows)' },
  { id: 'iso5', td: 'iso-8859-5', label: 'ISO 8859-5', region: 'Cyrillic' },
  { id: 'cp1251', td: 'windows-1251', label: 'Windows-1251', region: 'Cyrillic (Windows)' },
  { id: 'koi8r', td: 'koi8-r', label: 'KOI8-R', region: 'Russian (Unix/Linux)' },
  { id: 'cp866', td: 'ibm866', label: 'IBM CP866', region: 'Russian (DOS)' },
  { id: 'greek', td: 'iso-8859-7', label: 'ISO 8859-7', region: 'Greek' },
  { id: 'hebrew', td: 'iso-8859-8', label: 'ISO 8859-8', region: 'Hebrew' },
  { id: 'arabic', td: 'iso-8859-6', label: 'ISO 8859-6', region: 'Arabic' },
  { id: 'turkish', td: 'windows-1254', label: 'Windows-1254', region: 'Turkish' },
  { id: 'macroman', td: 'macintosh', label: 'Mac Roman', region: 'Western Europe (Mac)' },
]
export const UTF8 = { id: 'utf8', td: 'utf-8', label: 'UTF-8', region: 'Everything 🌍' }
export const ALL_ENCODINGS = [UTF8, ...ENCODINGS]
export const encById = (id) => ALL_ENCODINGS.find((e) => e.id === id)

const reverseCache = {}
function reverseTable(enc) {
  if (reverseCache[enc.id]) return reverseCache[enc.id]
  const dec = new TextDecoder(enc.td)
  const map = new Map()
  for (let b = 0; b < 256; b++) {
    const ch = dec.decode(new Uint8Array([b]))
    if (ch.length === 1 && ch !== '\uFFFD' && !map.has(ch)) map.set(ch, b)
  }
  reverseCache[enc.id] = map
  return map
}

/** Decode bytes with an encoding id (never throws; bad bytes become U+FFFD). */
export function decodeBytes(bytes, encId) {
  return new TextDecoder(encById(encId).td).decode(new Uint8Array(bytes))
}

/** Encode text. Characters the codepage cannot represent become '?' (0x3F). */
export function encodeText(str, encId) {
  if (encId === 'utf8') return { bytes: utf8Bytes(str), lost: [] }
  const table = reverseTable(encById(encId))
  const bytes = []
  const lost = []
  for (const ch of str) {
    if (table.has(ch)) bytes.push(table.get(ch))
    else {
      bytes.push(0x3f)
      lost.push(ch)
    }
  }
  return { bytes, lost }
}

// ---------------------------------------------------------------- unicode properties
const CATEGORIES = {
  Lu: 'Uppercase letter', Ll: 'Lowercase letter', Lt: 'Titlecase letter', Lm: 'Modifier letter', Lo: 'Other letter',
  Mn: 'Nonspacing mark (combining)', Mc: 'Spacing mark', Me: 'Enclosing mark',
  Nd: 'Decimal digit', Nl: 'Letter number', No: 'Other number',
  Pc: 'Connector punctuation', Pd: 'Dash punctuation', Ps: 'Open punctuation', Pe: 'Close punctuation',
  Pi: 'Initial quote', Pf: 'Final quote', Po: 'Other punctuation',
  Sm: 'Math symbol', Sc: 'Currency symbol', Sk: 'Modifier symbol', So: 'Other symbol',
  Zs: 'Space separator', Zl: 'Line separator', Zp: 'Paragraph separator',
  Cc: 'Control', Cf: 'Format (invisible)', Co: 'Private use', Cn: 'Unassigned',
}
const catRegexes = Object.keys(CATEGORIES).map((c) => [c, new RegExp(`^\\p{${c}}$`, 'u')])
export function category(ch) {
  for (const [c, re] of catRegexes) if (re.test(ch)) return { code: c, name: CATEGORIES[c] }
  return { code: '??', name: 'Unknown' }
}

const SCRIPTS = ['Latin', 'Cyrillic', 'Greek', 'Han', 'Hiragana', 'Katakana', 'Hangul', 'Arabic', 'Hebrew', 'Thai', 'Armenian', 'Devanagari']
const scriptRegexes = SCRIPTS.map((s) => [s, new RegExp(`^\\p{Script=${s}}$`, 'u')])
export function script(ch) {
  for (const [s, re] of scriptRegexes) if (re.test(ch)) return s
  return 'Common'
}

/** Rough East-Asian-width (like Python's wcwidth) – enough for the demo. */
export function cellWidth(ch) {
  const c = ch.codePointAt(0)
  if (/^\p{Mn}$/u.test(ch) || c === 0x200d) return 0
  const wide =
    (c >= 0x1100 && c <= 0x115f) || (c >= 0x2e80 && c <= 0xa4cf) || (c >= 0xac00 && c <= 0xd7a3) ||
    (c >= 0xf900 && c <= 0xfaff) || (c >= 0xfe30 && c <= 0xfe6f) || (c >= 0xff00 && c <= 0xff60) ||
    (c >= 0xffe0 && c <= 0xffe6) || (c >= 0x1f300 && c <= 0x1f64f) || (c >= 0x1f900 && c <= 0x1f9ff) ||
    (c >= 0x20000 && c <= 0x3fffd)
  return wide ? 2 : 1
}

export function graphemes(s) {
  if (typeof Intl !== 'undefined' && Intl.Segmenter) {
    return Array.from(new Intl.Segmenter(undefined, { granularity: 'grapheme' }).segment(s), (x) => x.segment)
  }
  return Array.from(s)
}

/** Replace invisible / confusing chars with a visible ⟨U+XXXX⟩ tag. */
export function revealInvisible(s) {
  return Array.from(s)
    .map((ch) => {
      const c = ch.codePointAt(0)
      if (c < 32 || (c >= 0x7f && c <= 0xa0) || /^[\p{Cf}\p{Zs}\p{Zl}\p{Zp}]$/u.test(ch) && ch !== ' ') {
        return `⟨U+${hex(c, 4)}⟩`
      }
      return ch
    })
    .join('')
}

// ---------------------------------------------------------------- escapes
export const HTML_NAMED = {
  á: 'aacute', Á: 'Aacute', é: 'eacute', É: 'Eacute', í: 'iacute', Í: 'Iacute', ó: 'oacute', Ó: 'Oacute',
  ö: 'ouml', Ö: 'Ouml', ő: 'odblac', Ő: 'Odblac', ú: 'uacute', Ú: 'Uacute', ü: 'uuml', Ü: 'Uuml',
  ű: 'udblac', Ű: 'Udblac', à: 'agrave', À: 'Agrave', ß: 'szlig', ñ: 'ntilde', ç: 'ccedil',
  '&': 'amp', '<': 'lt', '>': 'gt', '"': 'quot',
}
const HTML_NAMED_REV = Object.fromEntries(Object.entries(HTML_NAMED).map(([k, v]) => [v, k]))

const mapChars = (s, f) => Array.from(s).map(f).join('')
const isAscii = (ch) => ch.codePointAt(0) < 128

export const escapers = {
  pyU: {
    label: 'Python / JS  \\uXXXX · \\UXXXXXXXX',
    run: (s) =>
      mapChars(s, (ch) => {
        const c = ch.codePointAt(0)
        if (isAscii(ch)) return ch
        return c > 0xffff ? `\\U${hex(c, 8).toLowerCase()}` : `\\u${hex(c, 4).toLowerCase()}`
      }),
  },
  pyBytes: {
    label: 'UTF-8 byte escapes  \\xC3\\xA1',
    run: (s) =>
      mapChars(s, (ch) =>
        isAscii(ch) ? ch : utf8Bytes(ch).map((b) => `\\x${hex(b).toLowerCase()}`).join(''),
      ),
  },
  htmlDec: {
    label: 'HTML decimal  &#225;',
    run: (s) => mapChars(s, (ch) => (isAscii(ch) ? ch : `&#${ch.codePointAt(0)};`)),
  },
  htmlHex: {
    label: 'HTML hex  &#xe1;',
    run: (s) => mapChars(s, (ch) => (isAscii(ch) ? ch : `&#x${ch.codePointAt(0).toString(16)};`)),
  },
  htmlNamed: {
    label: 'HTML named  &aacute;',
    run: (s) => mapChars(s, (ch) => (HTML_NAMED[ch] ? `&${HTML_NAMED[ch]};` : isAscii(ch) ? ch : `&#${ch.codePointAt(0)};`)),
  },
  url: { label: 'URL percent-encoding  %C3%A1', run: (s) => encodeURIComponent(s) },
  json: {
    label: 'JSON (ensure_ascii=True)',
    run: (s) => JSON.stringify(s).replace(/[\u0080-\uffff]/g, (m) => `\\u${m.charCodeAt(0).toString(16).padStart(4, '0')}`),
  },
}

export function unescapeAny(s) {
  const results = []
  const html = s
    .replace(/&#x([0-9a-f]+);/gi, (_, h) => safeCp(parseInt(h, 16)))
    .replace(/&#(\d+);/g, (_, d) => safeCp(parseInt(d, 10)))
    .replace(/&([A-Za-z]+);/g, (m, n) => HTML_NAMED_REV[n] ?? m)
  if (html !== s) results.push({ kind: 'HTML entities', value: html })
  try {
    const u = decodeURIComponent(s)
    if (u !== s) results.push({ kind: 'URL percent-encoding', value: u })
  } catch {
    /* not valid percent-encoding */
  }
  const py = s
    .replace(/\\U([0-9a-f]{8})/gi, (_, h) => safeCp(parseInt(h, 16)))
    .replace(/\\u([0-9a-f]{4})/gi, (_, h) => String.fromCharCode(parseInt(h, 16)))
  if (py !== s) results.push({ kind: '\\u / \\U escapes', value: py })
  const bytesRe = /(?:\\x[0-9a-f]{2})+/gi
  const pyb = s.replace(bytesRe, (m) => {
    const bytes = m.match(/\\x([0-9a-f]{2})/gi).map((x) => parseInt(x.slice(2), 16))
    return new TextDecoder().decode(new Uint8Array(bytes))
  })
  if (pyb !== s) results.push({ kind: '\\x UTF-8 byte escapes', value: pyb })
  return results
}

/** Python-style `str.encode("ascii", handler)` for a few handlers. */
export function asciiEncode(s, handler) {
  return mapChars(s, (ch) => {
    if (isAscii(ch)) return ch
    const c = ch.codePointAt(0)
    switch (handler) {
      case 'xmlcharrefreplace':
        return `&#${c};`
      case 'backslashreplace':
        return c > 0xffff ? `\\U${hex(c, 8).toLowerCase()}` : c > 0xff ? `\\u${hex(c, 4).toLowerCase()}` : `\\x${hex(c).toLowerCase()}`
      case 'ignore':
        return ''
      default:
        return '?'
    }
  })
}
