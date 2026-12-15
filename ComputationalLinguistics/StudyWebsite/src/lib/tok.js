// Tokenisation toolbox used by the Week 2 sections:
// regex runner (in a Worker, so catastrophic patterns cannot freeze the page), lexer, sentence splitter, BPE, WordPiece, Unigram.

/* ------------------------------------------------------------------ regex running */

/** Python flavoured named groups -> JavaScript ones. */
export function pyToJs(src) {
  return src.replace(/\(\?P<([A-Za-z_]\w*)>/g, '(?<$1>').replace(/\(\?P=([A-Za-z_]\w*)\)/g, '\\k<$1>')
}

const WORKER_SRC = `
onmessage = (e) => {
  const { src, flags, text, mode } = e.data
  const t0 = performance.now()
  try {
    const re = new RegExp(src, flags)
    if (mode === 'test') {
      const matched = re.test(text)
      postMessage({ ok: true, ms: performance.now() - t0, matched })
      return
    }
    const g = new RegExp(src, flags.includes('g') ? flags : flags + 'g')
    const matches = []
    for (const m of text.matchAll(g)) {
      matches.push({ index: m.index, text: m[0], groups: Array.from(m).slice(1), named: m.groups ? { ...m.groups } : null })
      if (matches.length >= 500) break
    }
    postMessage({ ok: true, ms: performance.now() - t0, matches })
  } catch (err) {
    postMessage({ ok: false, error: String(err && err.message ? err.message : err) })
  }
}`

let workerUrl = null

function runInline({ src, flags, text, mode }) {
  const t0 = performance.now()
  try {
    const re = new RegExp(src, flags)
    if (mode === 'test') return { ok: true, ms: performance.now() - t0, matched: re.test(text) }
    const g = new RegExp(src, flags.includes('g') ? flags : flags + 'g')
    const matches = []
    for (const m of text.matchAll(g)) {
      matches.push({ index: m.index, text: m[0], groups: Array.from(m).slice(1), named: m.groups ? { ...m.groups } : null })
      if (matches.length >= 500) break
    }
    return { ok: true, ms: performance.now() - t0, matches }
  } catch (err) {
    return { ok: false, error: String(err && err.message ? err.message : err) }
  }
}

/**
 * Run a JS regex off the main thread. Resolves with { ok, ms, matches | matched } or { ok:false, error }
 * or { ok:false, timeout:true } if it takes longer than `timeout` ms (the worker is killed).
 * Returns { promise, cancel }.
 */
export function runRegex({ src, flags = '', text, mode = 'all', timeout = 600 }) {
  let worker = null
  let timer = null
  let settle = () => {}
  const promise = new Promise((resolve) => {
    settle = resolve
    if (typeof Worker === 'undefined') {
      resolve(runInline({ src, flags, text, mode }))
      return
    }
    try {
      if (!workerUrl) workerUrl = URL.createObjectURL(new Blob([WORKER_SRC], { type: 'text/javascript' }))
      worker = new Worker(workerUrl)
    } catch {
      resolve(runInline({ src, flags, text, mode }))
      return
    }
    worker.onmessage = (e) => {
      clearTimeout(timer)
      worker.terminate()
      resolve(e.data)
    }
    worker.onerror = () => {
      clearTimeout(timer)
      worker.terminate()
      resolve({ ok: false, error: 'worker error' })
    }
    timer = setTimeout(() => {
      worker.terminate()
      resolve({ ok: false, timeout: true })
    }, timeout)
    worker.postMessage({ src, flags, text, mode })
  })
  const cancel = () => {
    clearTimeout(timer)
    if (worker) worker.terminate()
    settle({ ok: false, cancelled: true })
  }
  return { promise, cancel }
}

/* ------------------------------------------------------------------ naive tokenizers */

export const splitWs = (t) => t.split(/\s+/).filter(Boolean)
export const tokenizeBasic = (t) => t.match(/[\p{L}\p{N}_]+|[^\p{L}\p{N}_\s]/gu) || []
export const wordpunct = (t) => t.match(/[\p{L}\p{N}_]+|[^\p{L}\p{N}_\s]+/gu) || []
export const regexpTok = (t) => t.match(/[\p{L}\p{N}_]+|\$[\d.]+|\S+/gu) || []

/* ------------------------------------------------------------------ lexer (ordered rules) */

const W = '[\\p{L}\\p{N}_]'

export const LEXER_RULES = [
  { id: 'url', name: 'URL', type: 'URL', pattern: 'https?://\\S+', color: '#36e2ff', on: true },
  { id: 'email', name: 'E-mail', type: 'EMAIL', pattern: '[\\p{L}\\p{N}_.+-]+@[\\p{L}\\p{N}-]+(?:\\.[\\p{L}\\p{N}-]+)+', color: '#ff9f43', on: false },
  { id: 'numunit', name: 'Number + unit', type: 'NUM+UNIT', pattern: '\\d+(?:\\.\\d+)?[a-zA-Z]+', color: '#a3e635', on: false },
  { id: 'domain', name: 'Domain', type: 'DOMAIN', pattern: `(?:www\\.)?${W}+\\.${W}+`, color: '#38bdf8', on: false },
  { id: 'number', name: 'Number', type: 'NUM', pattern: '\\d+\\.\\d+|\\d+', color: '#ffd23f', on: true },
  { id: 'contraction', name: 'Contraction', type: 'CONTR', pattern: `${W}+'${W}+`, color: '#c084fc', on: true },
  { id: 'title', name: 'Title (Dr. Mr. …)', type: 'TITLE', pattern: '(?:Dr|Mr|Ms|Prof)\\.', color: '#f472b6', on: false },
  { id: 'acronym', name: 'Abbreviation (U.S.A.)', type: 'ABBREV', pattern: '[A-Z]\\.(?:[A-Z]\\.)+', color: '#fb7185', on: true },
  { id: 'word', name: 'Word', type: 'WORD', pattern: `${W}+`, color: '#7c5cff', on: true },
  { id: 'emoji', name: 'Emoji', type: 'EMOJI', pattern: '\\p{Extended_Pictographic}\\uFE0F?', color: '#5cff9d', on: false },
  { id: 'punct', name: 'Punctuation', type: 'PUNCT', pattern: '[^\\p{L}\\p{N}_\\s]', color: '#94a3b8', on: true },
]

export const LEXER_TEXT = "Dr. Smith can't pay 3.14kg at https://shop.com or www.shop.com 🍎! U.S.A. mail: me@mail.com"
export const LEXER_GOALS = ['Dr.', "can't", '3.14kg', 'https://shop.com', 'www.shop.com', '🍎', 'U.S.A.', 'me@mail.com']

const ACTIONS = {
  number: (x) => (x.includes('.') ? parseFloat(x) : parseInt(x, 10)),
  contraction: (x) => x.toLowerCase(),
  word: (x) => x.toLowerCase(),
}

/** Tokenise with an ordered list of enabled rules. Unmatched non-space characters are reported as `lost`. */
export function lexTokenize(text, rules) {
  const active = rules.filter((r) => r.on)
  if (!active.length) return { tokens: [], lost: Array.from(text).filter((c) => /\S/.test(c)).map((ch) => ({ ch })) }
  const master = new RegExp(active.map((r) => `(?<r_${r.id}>${r.pattern})`).join('|'), 'gu')
  const tokens = []
  const lost = []
  const gap = (from, to) => {
    for (const ch of text.slice(from, to)) if (/\S/.test(ch)) lost.push({ ch })
  }
  let last = 0
  for (const m of text.matchAll(master)) {
    gap(last, m.index)
    const rule = active.find((r) => m.groups[`r_${r.id}`] !== undefined)
    const act = ACTIONS[rule.id]
    tokens.push({ text: m[0], rule, value: act ? act(m[0]) : m[0], index: m.index })
    last = m.index + m[0].length
  }
  gap(last, text.length)
  return { tokens, lost }
}

/* ------------------------------------------------------------------ sentence splitting */

export const ABBREVS = ['Dr', 'Mr', 'Mrs', 'Prof', 'U.S', 'p.m', 'a.m', 'etc']

/** Split after . ! ? + whitespace, unless the word before the dot is a known abbreviation. */
export function splitSentences(text, abbrevs) {
  const out = []
  let start = 0
  const re = /[.!?]+["')\]]*\s+/g
  let m
  while ((m = re.exec(text))) {
    const head = text.slice(start, m.index + m[0].trimEnd().length)
    const lastWord = head.replace(/[.!?]+["')\]]*$/, '').split(/\s+/).pop().toLowerCase()
    if (m[0].trim() === '.' && abbrevs.has(lastWord)) continue
    out.push(head.trim())
    start = m.index + m[0].length
  }
  const rest = text.slice(start).trim()
  if (rest) out.push(rest)
  return out
}

/* ------------------------------------------------------------------ Zipf */

export function wordCounts(text) {
  const m = new Map()
  for (const w of text.toLowerCase().match(/[\p{L}\p{N}']+/gu) || []) m.set(w, (m.get(w) || 0) + 1)
  return [...m].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
}

function mulberry32(a) {
  return () => {
    a |= 0
    a = (a + 0x6d2b79f5) | 0
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

const SYL = ['ba', 'ko', 'mi', 'ra', 'te', 'lu', 'sa', 'ni', 'do', 'fe', 'gu', 'hy', 'po', 'ze', 'vi', 'ca']
const synthWord = (i) => {
  let n = i
  let s = ''
  do {
    s = SYL[n % 16] + s
    n = Math.floor(n / 16)
  } while (n > 0)
  return s
}

/** `count` words drawn with P(rank r) ∝ 1/r from a vocabulary of 2000 made-up words. */
export function zipfCorpus(seed, count = 6000, vocab = 2000) {
  const rnd = mulberry32(seed)
  const cdf = []
  let acc = 0
  for (let r = 1; r <= vocab; r++) {
    acc += 1 / r
    cdf.push(acc)
  }
  const words = []
  for (let k = 0; k < count; k++) {
    const x = rnd() * acc
    let lo = 0
    let hi = cdf.length - 1
    while (lo < hi) {
      const mid = (lo + hi) >> 1
      if (cdf[mid] < x) lo = mid + 1
      else hi = mid
    }
    words.push(synthWord(lo))
  }
  return words.join(' ')
}

/* ------------------------------------------------------------------ BPE */

export const BOW = '▁'

export function bpeWords(text, max = 40) {
  const m = new Map()
  for (const w of text.toLowerCase().match(/[\p{L}\p{N}]+/gu) || []) m.set(w, (m.get(w) || 0) + 1)
  return [...m].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).slice(0, max)
}

export const bpeInit = (freqs) => freqs.map(([w, n]) => ({ w, n, syms: [BOW, ...Array.from(w)] }))

export function topPairs(words, k = 8) {
  const c = new Map()
  for (const { syms, n } of words) {
    for (let i = 0; i < syms.length - 1; i++) {
      const key = `${syms[i]}\t${syms[i + 1]}`
      c.set(key, (c.get(key) || 0) + n)
    }
  }
  return [...c]
    .map(([key, count]) => ({ a: key.split('\t')[0], b: key.split('\t')[1], count }))
    .sort((x, y) => y.count - x.count || (x.a + x.b).localeCompare(y.a + y.b))
    .slice(0, k)
}

export function applyMerge(syms, a, b) {
  const out = []
  for (let i = 0; i < syms.length; ) {
    if (i < syms.length - 1 && syms[i] === a && syms[i + 1] === b) {
      out.push(a + b)
      i += 2
    } else {
      out.push(syms[i])
      i++
    }
  }
  return out
}

export function bpeStep(words) {
  const best = topPairs(words, 1)[0]
  if (!best) return null
  return { merge: best, words: words.map((w) => ({ ...w, syms: applyMerge(w.syms, best.a, best.b) })) }
}

export const bpeAlphabet = (words) => new Set(words.flatMap((w) => [BOW, ...Array.from(w.w)]))

/** Encode with learned merges (applied in order). Unknown characters -> <unk> or UTF-8 byte pieces. */
export function bpeEncode(text, merges, alphabet, byteFallback) {
  const out = []
  for (const w of text.toLowerCase().match(/[\p{L}\p{N}]+|[^\p{L}\p{N}\s]/gu) || []) {
    let syms = [BOW]
    for (const ch of Array.from(w)) {
      if (alphabet.has(ch)) syms.push(ch)
      else if (byteFallback) {
        for (const b of new TextEncoder().encode(ch)) syms.push(`<0x${b.toString(16).toUpperCase().padStart(2, '0')}>`)
      } else syms.push('<unk>')
    }
    for (const [a, b] of merges) syms = applyMerge(syms, a, b)
    out.push({ word: w, pieces: syms })
  }
  return out
}

export function bpeDecode(pieces) {
  const bytes = []
  let s = ''
  const flush = () => {
    if (bytes.length) {
      s += new TextDecoder().decode(new Uint8Array(bytes))
      bytes.length = 0
    }
  }
  for (const p of pieces) {
    const m = /^<0x([0-9A-F]{2})>$/.exec(p)
    if (m) bytes.push(parseInt(m[1], 16))
    else {
      flush()
      s += p === '<unk>' ? '⁇' : p
    }
  }
  flush()
  return s.split(BOW).join(' ').trim()
}

/* ------------------------------------------------------------------ WordPiece & Unigram (toy vocabulary) */

export const UNI = {
  a: 9, b: 3, c: 3, d: 4, e: 11, f: 2, g: 3, h: 4, i: 8, k: 3, l: 5, m: 3, n: 8, o: 7, p: 3, r: 7, s: 7, t: 8, u: 4, v: 1, w: 1, y: 2,
  á: 2, é: 2,
  un: 12, believ: 3, able: 6, believable: 4, unbeliev: 1, token: 5, ization: 4, iz: 1, ation: 3, play: 4, playing: 1, ing: 9,
  ed: 5, er: 6, happi: 2, ness: 4, ház: 3, ak: 4, ban: 4, nak: 3, ben: 3,
}
export const UNI_TOTAL = Object.values(UNI).reduce((a, b) => a + b, 0)
const lp = (piece) => Math.log(UNI[piece] / UNI_TOTAL)

/** BERT-style greedy longest-match-first. Whole word becomes [UNK] if any remainder cannot be matched. */
export function wordpiece(word) {
  const chars = Array.from(word)
  const out = []
  let i = 0
  while (i < chars.length) {
    let j = chars.length
    let found = null
    while (j > i) {
      const sub = chars.slice(i, j).join('')
      if (UNI[sub] !== undefined) {
        found = sub
        break
      }
      j--
    }
    if (!found) return ['[UNK]']
    out.push(i > 0 ? `##${found}` : found)
    i = j
  }
  return out
}

/** k-best segmentations under the unigram model (Viterbi lattice, best first). */
export function unigramBest(word, k = 5) {
  const chars = Array.from(word)
  const n = chars.length
  const best = Array.from({ length: n + 1 }, () => [])
  best[0] = [{ score: 0, pieces: [] }]
  for (let i = 1; i <= n; i++) {
    const cands = []
    for (let j = 0; j < i; j++) {
      const piece = chars.slice(j, i).join('')
      if (UNI[piece] === undefined) continue
      for (const prev of best[j]) cands.push({ score: prev.score + lp(piece), pieces: [...prev.pieces, piece] })
    }
    cands.sort((a, b) => b.score - a.score)
    best[i] = cands.slice(0, k)
  }
  return best[n]
}
