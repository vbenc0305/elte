// N-gram toolbox for Week 3: extraction, Markov generation, language models (MLE / add-k / interpolation / Kneser–Ney),
// ARPA (KenLM) back-off scoring, character-trigram language identification, collocation measures and stylometry features.

export const BOS = '<s>'
export const EOS = '</s>'

/* ------------------------------------------------------------------ tokenising */
const WORD_RE = /[\p{L}\p{N}]+(?:['’][\p{L}]+)*/gu
const TOKEN_RE = /[\p{L}\p{N}]+(?:['’-][\p{L}\p{N}]+)*|[^\p{L}\p{N}\s]/gu

/** lower-cased words only */
export const words = (text) => text.toLowerCase().match(WORD_RE) || []
/** words and punctuation, original case */
export const tokens = (text) => text.match(TOKEN_RE) || []
/** sentences = lists of lower-cased words (split on . ! ? and line breaks) */
export const sentences = (text) =>
  text
    .split(/[.!?\n]+/)
    .map((s) => words(s))
    .filter((s) => s.length)

export const ngrams = (seq, n) => {
  const out = []
  for (let i = 0; i + n <= seq.length; i++) out.push(seq.slice(i, i + n))
  return out
}
export const charNgrams = (str, n) => ngrams(Array.from(str), n).map((g) => g.join(''))

export function countBy(items) {
  const m = new Map()
  for (const it of items) m.set(it, (m.get(it) || 0) + 1)
  return m
}
export const topOf = (m, k = 10) => [...m.entries()].sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1)).slice(0, k)

/* ------------------------------------------------------------------ seeded rng + stream (Markov) model */
export function rngFrom(seed) {
  let a = seed >>> 0
  return () => {
    a = (a + 0x6d2b79f5) >>> 0
    let t = a
    t = Math.imul(t ^ (t >>> 15), t | 1)
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

const SEP = '\u0001'
const isWordTok = (t) => /[\p{L}\p{N}]/u.test(t)

/** The lab's model[ngram[:-1]][ngram[-1]] += 1 over a token stream. */
export function buildStream(toks, n) {
  const model = new Map()
  for (let i = 0; i + n <= toks.length; i++) {
    const key = toks.slice(i, i + n - 1).join(SEP)
    let c = model.get(key)
    if (!c) model.set(key, (c = new Map()))
    const w = toks[i + n - 1]
    c.set(w, (c.get(w) || 0) + 1)
  }
  return model
}

export const ctxKey = (ctx) => ctx.join(SEP)

/** sorted [word, count] options after a context (empty if the context was never seen) */
export function options(model, ctx) {
  const c = model.get(ctxKey(ctx))
  if (!c) return []
  return [...c.entries()].sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1))
}

export function sampleFrom(opts, rng) {
  const total = opts.reduce((a, [, c]) => a + c, 0)
  let r = rng() * total
  for (const [w, c] of opts) {
    r -= c
    if (r < 0) return w
  }
  return opts[opts.length - 1][0]
}

/** Contexts that follow sentence-final punctuation (or open the text): nice starting points. */
export function startContexts(toks, n) {
  const out = []
  for (let i = 0; i + n - 1 <= toks.length; i++) {
    if (i === 0 || /^[.!?:;]$/.test(toks[i - 1])) {
      const ctx = toks.slice(i, i + n - 1)
      if (ctx.every(isWordTok)) out.push(ctx)
    }
  }
  return out
}

/**
 * Samples `length` tokens like the lab's random.choices(counter, weights). `marks` is aligned with `out`:
 * seed / restart tokens, "forced" tokens (only one option existed) and "free" ones (a real choice, with the step index).
 */
export function generate(model, n, start, length, seed, allTokens) {
  const rng = rngFrom(seed)
  const out = [...start]
  const marks = start.map(() => ({ kind: 'seed' }))
  let ctx = n > 1 ? start.slice(-(n - 1)) : []
  const steps = []
  const starts = n > 1 ? startContexts(allTokens, n) : [[]]
  let restarts = 0
  for (let i = 0; i < length; i++) {
    let opts = options(model, ctx)
    let restarted = false
    if (!opts.length) {
      ctx = starts[Math.floor(rng() * starts.length)] || []
      restarts++
      restarted = true
      opts = options(model, ctx)
      if (!opts.length) break
      for (const t of ctx) {
        out.push(t)
        marks.push({ kind: 'restart' })
      }
    }
    const w = sampleFrom(opts, rng)
    marks.push({ kind: opts.length === 1 ? 'forced' : 'free', step: steps.length })
    steps.push({ ctx: [...ctx], opts, w, restarted })
    out.push(w)
    ctx = n > 1 ? [...ctx.slice(1), w] : []
  }
  return { out, marks, steps, restarts }
}

export function detok(toks) {
  let s = ''
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i]
    if (i === 0) s = t
    else if (/^[,.;:!?)\]”’]$/.test(t)) s += t
    else if (/^[(\[“‘]$/.test(toks[i - 1])) s += t
    else s += ` ${t}`
  }
  return s
}

/** share of k-word windows of `gen` found verbatim in `corpus` (case-insensitive, punctuation ignored) */
export function copyRate(gen, corpus, k = 4) {
  const g = gen.filter(isWordTok).map((t) => t.toLowerCase())
  const c = corpus.filter(isWordTok).map((t) => t.toLowerCase())
  const seen = new Set(ngrams(c, k).map((x) => x.join(SEP)))
  const wins = ngrams(g, k)
  if (!wins.length) return 0
  return wins.filter((x) => seen.has(x.join(SEP))).length / wins.length
}

/* ------------------------------------------------------------------ language models with sentence boundaries */
const K = (arr) => arr.join(' ')

/**
 * Builds the n-gram tables for a list of tokenised sentences.
 *  grams  : n-gram -> count            (sentences padded with n-1 <s> and one </s>)
 *  ctx    : context -> {total, types}  (derived from grams)
 *  cont   : cont[m] = Kneser–Ney continuation counts for orders m < n  (N1+(• g))
 *  cctx   : context tables for the continuation counts
 */
export function buildLM(sents, n) {
  const grams = new Map()
  const uni = new Map()
  const pad = Array(n - 1).fill(BOS)
  for (const s of sents) {
    const seq = [...pad, ...s, EOS]
    for (const w of [...s, EOS]) uni.set(w, (uni.get(w) || 0) + 1)
    for (const g of ngrams(seq, n)) grams.set(K(g), (grams.get(K(g)) || 0) + 1)
  }
  const ctxOf = (table) => {
    const ctx = new Map()
    for (const [g, c] of table) {
      const parts = g.split(' ')
      const h = K(parts.slice(0, -1))
      const e = ctx.get(h) || { total: 0, types: 0 }
      e.total += c
      e.types += 1
      ctx.set(h, e)
    }
    return ctx
  }
  const ctx = ctxOf(grams)
  const cont = {}
  const cctx = {}
  let higher = grams
  for (let m = n - 1; m >= 1; m--) {
    const t = new Map()
    for (const g of higher.keys()) {
      const low = K(g.split(' ').slice(1))
      t.set(low, (t.get(low) || 0) + 1)
    }
    cont[m] = t
    cctx[m] = ctxOf(t)
    higher = t
  }
  const V = uni.size
  const N = [...uni.values()].reduce((a, b) => a + b, 0)
  return { n, grams, ctx, cont, cctx, uni, V, N, sentences: sents.length }
}

export const ctxTail = (lm, h) => h.slice(Math.max(0, h.length - (lm.n - 1)))

/** Maximum-likelihood estimate; p = null when the context was never seen (0/0). */
export function pMLE(lm, h, w) {
  const e = lm.ctx.get(K(h))
  const c = lm.grams.get(K([...h, w])) || 0
  if (!e) return { p: null, c, tot: 0 }
  return { p: c / e.total, c, tot: e.total }
}

export function pAddK(lm, h, w, k = 1) {
  const e = lm.ctx.get(K(h))
  const c = lm.grams.get(K([...h, w])) || 0
  const tot = e ? e.total : 0
  return { p: (c + k) / (tot + k * (lm.V + 1)), c, tot }
}

/** Interpolated absolute discounting with continuation counts = interpolated Kneser–Ney (one fixed discount). */
export function pKN(lm, h, w, D = 0.75) {
  const rec = (m, hist) => {
    if (m === 1) {
      const table = lm.n === 1 ? lm.uni : lm.cont[1]
      const total = [...table.values()].reduce((a, b) => a + b, 0)
      const c = table.get(w) || 0
      const uniform = 1 / (lm.V + 1)
      return total ? Math.max(c - D, 0) / total + ((D * table.size) / total) * uniform : uniform
    }
    const table = m === lm.n ? lm.grams : lm.cont[m]
    const cx = m === lm.n ? lm.ctx : lm.cctx[m]
    const e = cx.get(K(hist))
    const lower = rec(m - 1, hist.slice(1))
    if (!e) return lower
    const c = table.get(K([...hist, w])) || 0
    return Math.max(c - D, 0) / e.total + ((D * e.types) / e.total) * lower
  }
  return { p: rec(lm.n, ctxTail(lm, h)) }
}

export const METHODS = {
  mle: { label: 'MLE (raw counts)', short: 'MLE' },
  add1: { label: 'Add-one (Laplace)', short: 'add-1' },
  kn: { label: 'Interpolated Kneser–Ney', short: 'KN' },
}

export function wordProb(lm, method, h, w) {
  if (method === 'mle') return pMLE(lm, h, w)
  if (method === 'add1') return pAddK(lm, h, w, 1)
  return { ...pKN(lm, h, w), c: lm.grams.get(K([...h, w])) || 0, tot: (lm.ctx.get(K(h)) || { total: 0 }).total }
}

export function scoreSentence(lm, ws, method) {
  const seq = [...Array(lm.n - 1).fill(BOS), ...ws, EOS]
  const rows = []
  let log10 = 0
  let zero = false
  let undef = false
  for (let i = lm.n - 1; i < seq.length; i++) {
    const h = seq.slice(i - (lm.n - 1), i)
    const w = seq[i]
    const r = wordProb(lm, method, h, w)
    const kind = r.p === null ? 'undef' : r.p === 0 ? 'zero' : 'ok'
    if (kind === 'undef') undef = true
    if (kind === 'zero') zero = true
    if (r.p) log10 += Math.log10(r.p)
    rows.push({ h, w, ...r, kind })
  }
  const N = rows.length
  const dead = zero || undef
  return { rows, log10, p: dead ? 0 : 10 ** log10, ppl: dead ? Infinity : 10 ** (-log10 / N), zero, undef, N }
}

/** Four estimators for P(w | h) in a bigram model (smoothing lab). */
export function bigramEstimators(lm2, h, w, lambda = 0.7) {
  const mle = pMLE(lm2, [h], w)
  const raw = (lm2.uni.get(w) || 0) / lm2.N
  return {
    mle: mle.p ?? 0,
    add1: pAddK(lm2, [h], w, 1).p,
    jm: lambda * (mle.p ?? 0) + (1 - lambda) * raw,
    kn: pKN(lm2, [h], w).p,
    c: mle.c,
    uni: lm2.uni.get(w) || 0,
    cont: lm2.cont[1]?.get(w) || 0,
  }
}

/* ------------------------------------------------------------------ ARPA / KenLM back-off */
/** Walks the KenLM back-off chain for log10 p(w | ctx) using the ARPA excerpt from arpaData.js. */
export function arpaWalk(arpa, ctx, w) {
  const c = ctx.slice(-2)
  const steps = []
  let total = 0
  for (let k = c.length; k >= 0; k--) {
    const g = [...c.slice(c.length - k), w]
    const key = g.join(' ')
    const table = arpa[g.length] || {}
    if (table[key]) {
      const lp = table[key][0]
      steps.push({ order: g.length, key, found: true, lp })
      return { steps, total: total + lp, order: g.length }
    }
    const step = { order: g.length, key, found: false }
    if (k > 0) {
      const hk = c.slice(c.length - k).join(' ')
      step.bowKey = hk
      step.bow = (arpa[k] && arpa[k][hk] && arpa[k][hk][1]) || 0
      total += step.bow
    }
    steps.push(step)
  }
  const unk = arpa[1]['<unk>'][0]
  steps.push({ order: 0, key: '<unk>', found: true, lp: unk, unk: true })
  return { steps, total: total + unk, order: 0 }
}

export function arpaScore(arpa, ws) {
  const ctx = ['<s>']
  const rows = []
  let total = 0
  for (const w of ws) {
    const r = arpaWalk(arpa, ctx, w)
    rows.push({ w, ...r })
    total += r.total
    ctx.push(w)
  }
  return { rows, total, ppl: 10 ** (-total / ws.length) }
}

/* ------------------------------------------------------------------ language identification */
export const normLang = (t) => ` ${t.toLowerCase().replace(/[^\p{L}]+/gu, ' ').trim()} `

export function trainLang(langs, n = 3) {
  const models = langs.map((l) => {
    const counts = countBy(charNgrams(normLang(l.text), n))
    const N = [...counts.values()].reduce((a, b) => a + b, 0)
    return { id: l.id, counts, N }
  })
  const all = new Set()
  for (const m of models) for (const g of m.counts.keys()) all.add(g)
  return { models, B: all.size * 2, n }
}

/** Naive-Bayes over character n-grams with additive smoothing; returns languages sorted by likelihood. */
export function classifyLang(model, text, alpha = 0.05) {
  const norm = normLang(text)
  if (norm.trim() === '') return []
  const grams = charNgrams(norm, model.n)
  const uniq = countBy(grams)
  const scores = model.models.map((m) => {
    let ll = 0
    const hits = []
    for (const [g, c] of uniq) {
      const raw = m.counts.get(g) || 0
      ll += c * Math.log((raw + alpha) / (m.N + alpha * model.B))
      if (raw) hits.push([g, raw])
    }
    hits.sort((a, b) => b[1] - a[1])
    return { id: m.id, ll, hits }
  })
  const mx = Math.max(...scores.map((s) => s.ll))
  const T = Math.max(1, grams.length / 12) // temperature: long texts do not give silly 100.000% certainty
  const ex = scores.map((s) => Math.exp((s.ll - mx) / T))
  const Z = ex.reduce((a, b) => a + b, 0)
  return scores.map((s, i) => ({ ...s, p: ex[i] / Z })).sort((a, b) => b.ll - a.ll)
}

/** Most frequent character n-grams: the "language profile" of the lecture slide. */
export const profile = (text, k = 10, n = 3) => topOf(countBy(charNgrams(normLang(text), n)), k)

/* ------------------------------------------------------------------ collocations (NLTK formulas) */
const SMALL = 1e-20
export function bigramStats(toks) {
  const uni = countBy(toks)
  const bi = new Map()
  for (let i = 0; i + 1 < toks.length; i++) {
    const k = `${toks[i]} ${toks[i + 1]}`
    bi.set(k, (bi.get(k) || 0) + 1)
  }
  const Nx = toks.length
  const rows = []
  for (const [k, nii] of bi) {
    const [a, b] = k.split(' ')
    const nix = uni.get(a)
    const nxi = uni.get(b)
    const pmi = Math.log2((nii * Nx) / (nix * nxi))
    const t = (nii - (nix * nxi) / Nx) / Math.sqrt(nii + SMALL)
    const cells = [nii, nxi - nii, nix - nii, Nx - nix - nxi + nii]
    const rowT = [nix, Nx - nix]
    const colT = [nxi, Nx - nxi]
    let llr = 0
    for (let i = 0; i < 4; i++) {
      const exp = (rowT[i >> 1] * colT[i & 1]) / Nx
      if (cells[i] > 0 && exp > 0) llr += cells[i] * Math.log(cells[i] / exp)
    }
    rows.push({ k, a, b, f: nii, nix, nxi, pmi, t, llr: 2 * llr })
  }
  return { rows, uni, bi, N: Nx }
}

/* ------------------------------------------------------------------ stylometry */
export function textFeatures(text, stop) {
  const ws = words(text)
  const N = ws.length || 1
  const freq = countBy(ws)
  const V = freq.size
  const hapax = [...freq.values()].filter((f) => f === 1).length
  let H = 0
  for (const f of freq.values()) H -= (f / N) * Math.log2(f / N)
  const sents = text.split(/[.!?;]+/).map((s) => words(s).length).filter(Boolean)
  const avg = sents.reduce((a, b) => a + b, 0) / (sents.length || 1)
  const m2 = [...freq.values()].reduce((a, f) => a + f * f, 0)
  const fw = ws.filter((w) => stop.has(w)).length
  return {
    words: ws.length,
    vocab: V,
    ttr: V / N,
    hapax: hapax / N,
    entropy: H,
    avgSent: avg,
    fwRatio: fw / N,
    yuleK: (10000 * (m2 - N)) / (N * N),
    avgWord: ws.reduce((a, w) => a + w.length, 0) / N,
    commas: (text.match(/,/g) || []).length / N,
  }
}

/** Relative frequencies of the function words of a text (a very cheap "stylistic fingerprint"). */
export function fwProfile(text, stop) {
  const ws = words(text)
  const m = new Map()
  for (const w of ws) if (stop.has(w)) m.set(w, (m.get(w) || 0) + 1 / ws.length)
  return m
}

export function cosine(a, b) {
  let d = 0
  let na = 0
  let nb = 0
  for (const k of new Set([...a.keys(), ...b.keys()])) {
    const x = a.get(k) || 0
    const y = b.get(k) || 0
    d += x * y
    na += x * x
    nb += y * y
  }
  return d / Math.sqrt(na * nb || 1)
}
