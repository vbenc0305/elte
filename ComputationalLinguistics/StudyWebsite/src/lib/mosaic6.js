/* Week 6 helpers: mosaic n-grams, CoNLL-U reverse index (lab6.py), VByte / delta coding, galloping search. */
import { rngFrom } from './ngram.js'

/* ------------------------------------------------------------------ the mini corpus of 5-grams */
export const LEVELS = ['word form', 'lemma', 'POS tag']
export const LEVEL_COLORS = ['#36e2ff', '#ffd23f', '#ff6bd6']

const DET = '[/Det|Art.Def]'
const NPN = '[/N][Poss.3Sg][Nom]'
const NPA = '[/N][Poss.3Sg][Acc]'
const PST = '[/V][Pst.Def.3Sg]'
const PRS = '[/V][Prs.Def.3Sg]'
const INF = '[/V][Inf]'

const t = (f, l, p) => ({ f, l, p })

export const CORPUS = [
  { id: 1, gloss: 'wanted to cook grandma’s soup', tokens: [t('A', 'a', DET), t('nagymamája', 'nagymama', NPN), t('levesét', 'leves', NPA), t('akarta', 'akar', PST), t('főzni', 'főz', INF)] },
  { id: 2, gloss: 'wanted to eat mum’s soup', tokens: [t('Az', 'az', DET), t('anyukája', 'anyuka', NPN), t('levesét', 'leves', NPA), t('akarta', 'akar', PST), t('enni', 'eszik', INF)] },
  { id: 3, gloss: 'wanted to eat up her husband’s soup', tokens: [t('A', 'a', DET), t('férje', 'férj', NPN), t('levesét', 'leves', NPA), t('akarta', 'akar', PST), t('megenni', 'megeszik', INF)] },
  { id: 4, gloss: 'wanted to bake grandma’s bread', tokens: [t('A', 'a', DET), t('nagymamája', 'nagymama', NPN), t('kenyerét', 'kenyér', NPA), t('akarta', 'akar', PST), t('sütni', 'süt', INF)] },
  { id: 5, gloss: 'wants to cook mum’s soup', tokens: [t('Az', 'az', DET), t('anyukája', 'anyuka', NPN), t('levesét', 'leves', NPA), t('akarja', 'akar', PRS), t('főzni', 'főz', INF)] },
  { id: 6, gloss: 'wants to cook grandma’s soup (through)', tokens: [t('A', 'a', DET), t('nagymamája', 'nagymama', NPN), t('levesét', 'leves', NPA), t('akarja', 'akar', PRS), t('megfőzni', 'megfőz', INF)] },
  { id: 7, gloss: 'his grandma wanted to cook soup', tokens: [t('A', 'a', DET), t('nagymamája', 'nagymama', NPN), t('levest', 'leves', '[/N][Acc]'), t('akarta', 'akar', PST), t('főzni', 'főz', INF)] },
  { id: 8, gloss: '(s)he cooked grandma’s soup (focus)', tokens: [t('A', 'a', DET), t('nagymamája', 'nagymama', NPN), t('levesét', 'leves', NPA), t('főzte', 'főz', PST), t('meg', 'meg', '[/Prev]')] },
  { id: 9, gloss: 'wants to taste the guest’s soup', tokens: [t('A', 'a', DET), t('vendég', 'vendég', '[/N][Nom]'), t('levesét', 'leves', NPA), t('akarja', 'akar', PRS), t('kóstolni', 'kóstol', INF)] },
]

export const tokenAt = (tok, lvl) => (lvl === 0 ? tok.f : lvl === 1 ? `lemma:${tok.l}` : tok.p)
export const abstraction = (combo) => combo.reduce((a, b) => a + b, 0)

/** all L^k ways of turning the dials (the "permute()" step) */
export function combos(k, L = 3) {
  let out = [[]]
  for (let i = 0; i < k; i++) out = out.flatMap((c) => Array.from({ length: L }, (_, l) => [...c, l]))
  return out
}

export const patternOf = (tokens, combo) => combo.map((lv, i) => tokenAt(tokens[i], lv))

/** corpus sentences that the pattern (sample tokens read at the given levels) matches */
export function coverOf(corpus, sample, combo) {
  const pat = patternOf(sample.tokens, combo)
  return corpus.filter((s) => pat.every((p, i) => tokenAt(s.tokens[i], combo[i]) === p)).map((s) => s.id)
}

/** The mosaic algorithm of the lecture, step by step */
export function runMosaic(corpus, sampleId) {
  const sample = corpus.find((s) => s.id === sampleId) || corpus[0]
  const k = sample.tokens.length
  const all = combos(k)
  const counts = new Map()
  for (const s of corpus) {
    for (const c of all) {
      const key = patternOf(s.tokens, c).join(' ')
      let set = counts.get(key)
      if (!set) counts.set(key, (set = new Set()))
      set.add(s.id)
    }
  }
  // sample patterns, grouped by the set of sentences they cover
  const groups = new Map()
  for (const c of all) {
    const key = patternOf(sample.tokens, c).join(' ')
    const cover = [...counts.get(key)].sort((a, b) => a - b)
    const gk = cover.join(',')
    const row = { combo: c, tokens: patternOf(sample.tokens, c), cover, freq: cover.length, abs: abstraction(c) }
    let g = groups.get(gk)
    if (!g) groups.set(gk, (g = []))
    g.push(row)
  }
  const survivors = []
  for (const g of groups.values()) {
    const min = Math.min(...g.map((r) => r.abs))
    for (const r of g) if (r.abs === min) survivors.push({ ...r, group: g.length })
  }
  survivors.sort((a, b) => b.freq - a.freq || a.abs - b.abs)
  survivors.forEach((r, i) => (r.n = i + 1))
  // subsumption: a pattern whose sentences are a strict subset of another's points to it
  for (const r of survivors) {
    const sup = survivors.filter((o) => o.freq > r.freq && r.cover.every((id) => o.cover.includes(id)))
    r.sub = sup.length ? sup.sort((a, b) => a.freq - b.freq || a.abs - b.abs)[0].n : null
  }
  return {
    sample,
    lines: corpus.length * all.length,
    perSentence: all.length,
    distinct: counts.size,
    groups: groups.size,
    survivors,
    ideal: survivors[0],
  }
}

/* ------------------------------------------------------------------ CoNLL-U + reverse index (lab6.py) */
const row = (i, f, l, u, x, fe, h, d) => [i, f, l, u, x, fe, h, d, '_', '_'].join('\t')
const DEF = 'Definite=Def|PronType=Art'
const IND = 'Definite=Ind|PronType=Art'
const VSG = 'Mood=Ind|Number=Sing|Person=3|Tense=Pres|VerbForm=Fin'
const VPL = 'Mood=Ind|Number=Plur|Person=3|Tense=Pres|VerbForm=Fin'

export const SAMPLE_CONLLU = [
  '# sent_id = 1',
  '# text = The small cat sees a dog.',
  row(1, 'The', 'the', 'DET', 'DT', DEF, 4, 'det'),
  row(2, 'small', 'small', 'ADJ', 'JJ', 'Degree=Pos', 3, 'amod'),
  row(3, 'cat', 'cat', 'NOUN', 'NN', 'Number=Sing', 4, 'nsubj'),
  row(4, 'sees', 'see', 'VERB', 'VBZ', VSG, 0, 'root'),
  row(5, 'a', 'a', 'DET', 'DT', IND, 6, 'det'),
  row(6, 'dog', 'dog', 'NOUN', 'NN', 'Number=Sing', 4, 'obj'),
  row(7, '.', '.', 'PUNCT', '.', '_', 4, 'punct'),
  '',
  '# sent_id = 2',
  '# text = Those curious cats chase small dogs.',
  row(1, 'Those', 'those', 'DET', 'DT', 'Number=Plur|PronType=Dem', 3, 'det'),
  row(2, 'curious', 'curious', 'ADJ', 'JJ', 'Degree=Pos', 3, 'amod'),
  row(3, 'cats', 'cat', 'NOUN', 'NNS', 'Number=Plur', 4, 'nsubj'),
  row(4, 'chase', 'chase', 'VERB', 'VBP', VPL, 0, 'root'),
  row(5, 'small', 'small', 'ADJ', 'JJ', 'Degree=Pos', 6, 'amod'),
  row(6, 'dogs', 'dog', 'NOUN', 'NNS', 'Number=Plur', 4, 'obj'),
  row(7, '.', '.', 'PUNCT', '.', '_', 4, 'punct'),
  '',
].join('\n')

export const EXTRA_CONLLU = [
  '# sent_id = 3',
  '# text = The big dogs see small cats.',
  row(1, 'The', 'the', 'DET', 'DT', DEF, 3, 'det'),
  row(2, 'big', 'big', 'ADJ', 'JJ', 'Degree=Pos', 3, 'amod'),
  row(3, 'dogs', 'dog', 'NOUN', 'NNS', 'Number=Plur', 4, 'nsubj'),
  row(4, 'see', 'see', 'VERB', 'VBP', VPL, 0, 'root'),
  row(5, 'small', 'small', 'ADJ', 'JJ', 'Degree=Pos', 6, 'amod'),
  row(6, 'cats', 'cat', 'NOUN', 'NNS', 'Number=Plur', 4, 'obj'),
  row(7, '.', '.', 'PUNCT', '.', '_', 4, 'punct'),
  '',
  '# sent_id = 4',
  '# text = A curious cat chases the dog.',
  row(1, 'A', 'a', 'DET', 'DT', IND, 3, 'det'),
  row(2, 'curious', 'curious', 'ADJ', 'JJ', 'Degree=Pos', 3, 'amod'),
  row(3, 'cat', 'cat', 'NOUN', 'NN', 'Number=Sing', 4, 'nsubj'),
  row(4, 'chases', 'chase', 'VERB', 'VBZ', VSG, 0, 'root'),
  row(5, 'the', 'the', 'DET', 'DT', DEF, 6, 'det'),
  row(6, 'dog', 'dog', 'NOUN', 'NN', 'Number=Sing', 4, 'obj'),
  row(7, '.', '.', 'PUNCT', '.', '_', 4, 'punct'),
  '',
].join('\n')

export function parseConllu(text) {
  const sentences = []
  let cur = []
  for (const raw of text.split('\n')) {
    const line = raw.trim()
    if (!line) {
      if (cur.length) sentences.push(cur)
      cur = []
      continue
    }
    if (line.startsWith('# ')) continue
    const c = line.split('\t')
    if (c.length !== 10) throw new Error(`Invalid CoNLL-U row: expected 10 columns, got ${c.length}`)
    if (c[0].includes('-') || c[0].includes('.')) continue
    const feats = {}
    if (c[5] !== '_') for (const it of c[5].split('|')) {
      const i = it.indexOf('=')
      feats[it.slice(0, i)] = it.slice(i + 1)
    }
    cur.push({ id: +c[0], form: c[1], lemma: c[2], upos: c[3], xpos: c[4], feats })
  }
  if (cur.length) sentences.push(cur)
  return sentences
}

export const extractFeatures = (tok) => [
  `FORM=${tok.form}`,
  `LEMMA=${tok.lemma}`,
  `UPOS=${tok.upos}`,
  `XPOS=${tok.xpos}`,
  ...Object.keys(tok.feats).sort().map((k) => `FEAT:${k}=${tok.feats[k]}`),
]

/** Vocabulary + encoded corpus + inverted index, exactly the pipeline of the lab */
export function buildIndex(sentences) {
  const ids = new Map()
  const names = []
  const add = (v) => {
    if (!ids.has(v)) {
      ids.set(v, names.length)
      names.push(v)
    }
    return ids.get(v)
  }
  const encoded = sentences.map((s) => s.map((tok) => ({ form: tok.form, ids: extractFeatures(tok).map(add) })))
  const index = new Map()
  encoded.forEach((s, si) => s.forEach((tok, ti) => tok.ids.forEach((id) => {
    if (!index.has(id)) index.set(id, [])
    index.get(id).push([si, ti])
  })))
  return { ids, names, encoded, index, tokens: sentences.reduce((a, s) => a + s.length, 0) }
}

const posKey = ([s, i]) => `${s}:${i}`

/** AND-search with posting-list intersection, shortest list first; returns the trace for the animation */
export function searchAll(db, features) {
  if (!features.length) return { steps: [], result: [] }
  const feat = features.map((f) => ({ f, id: db.ids.get(f) }))
  if (feat.some((x) => x.id === undefined)) return { steps: [], result: [] }
  const lists = feat.map((x) => ({ f: x.f, list: db.index.get(x.id) || [] }))
  lists.sort((a, b) => a.list.length - b.list.length)
  let cand = new Set(lists[0].list.map(posKey))
  const steps = [{ f: lists[0].f, size: lists[0].list.length, left: cand.size }]
  for (const l of lists.slice(1)) {
    const keep = new Set(l.list.map(posKey))
    cand = new Set([...cand].filter((k) => keep.has(k)))
    steps.push({ f: l.f, size: l.list.length, left: cand.size })
    if (!cand.size) break
  }
  const result = [...cand].map((k) => k.split(':').map(Number)).sort((a, b) => a[0] - b[0] || a[1] - b[1])
  return { steps, result }
}

/** contiguous token sequence search (search_feature_sequence of the lab) */
export function searchSequence(db, seq) {
  if (!seq.length) return []
  const first = searchAll(db, seq[0]).result
  const out = []
  for (const [si, start] of first) {
    const sent = db.encoded[si]
    if (start + seq.length > sent.length) continue
    const ok = seq.every((req, off) => {
      const have = new Set(sent[start + off].ids)
      return req.every((f) => db.ids.has(f) && have.has(db.ids.get(f)))
    })
    if (ok) out.push([si, start, start + seq.length])
  }
  return out
}

/* ------------------------------------------------------------------ delta + VByte */
export function vbyte(n) {
  const groups = []
  let x = n
  do {
    groups.push(x % 128)
    x = Math.floor(x / 128)
  } while (x > 0)
  return groups.map((g, i) => (i < groups.length - 1 ? g + 128 : g))
}

export const bits8 = (b) => b.toString(2).padStart(8, '0')

export function deltas(list) {
  return list.map((x, i) => (i === 0 ? x : x - list[i - 1]))
}

/* ------------------------------------------------------------------ intersection cost: merge vs galloping */
export function mergeIntersect(a, b) {
  let i = 0
  let j = 0
  let cmp = 0
  const out = []
  while (i < a.length && j < b.length) {
    cmp++
    if (a[i] === b[j]) {
      out.push(a[i])
      i++
      j++
    } else if (a[i] < b[j]) i++
    else j++
  }
  return { out, cmp }
}

export function gallopIntersect(small, big) {
  let pos = 0
  let cmp = 0
  const out = []
  for (const x of small) {
    let step = 1
    while (pos + step < big.length && (cmp++, big[pos + step] < x)) step *= 2
    let lo = pos + (step >> 1)
    let hi = Math.min(pos + step, big.length - 1)
    while (lo < hi) {
      const mid = (lo + hi) >> 1
      cmp++
      if (big[mid] < x) lo = mid + 1
      else hi = mid
    }
    pos = lo
    if (pos >= big.length) break
    cmp++
    if (big[pos] === x) out.push(x)
  }
  return { out, cmp }
}

/** a sorted "long" posting list and a short one sharing some entries, seeded */
export function postingPair(bigN, smallN, seed = 7) {
  const rng = rngFrom(seed)
  const big = []
  let v = 0
  for (let i = 0; i < bigN; i++) {
    v += 1 + Math.floor(rng() * 6)
    big.push(v)
  }
  const small = new Set()
  while (small.size < smallN) {
    small.add(rng() < 0.5 ? big[Math.floor(rng() * big.length)] : Math.floor(rng() * v))
  }
  return { big, small: [...small].sort((a, b) => a - b) }
}

/* ------------------------------------------------------------------ the lab's sort benchmark input */
const ALPHABET = Array.from('aábcdeéfghiíjklmnoóöőpqrstuúüűvwxyz')
export function randomLines(n, seed = 42) {
  const rng = rngFrom(seed)
  const out = new Array(n)
  for (let i = 0; i < n; i++) {
    let s = 'abcdefghijkl'
    for (let j = 0; j < 20; j++) s += ALPHABET[Math.floor(rng() * ALPHABET.length)]
    out[i] = s
  }
  return out
}

export const bigNumber = (n) => {
  if (n >= 1e12) return `${(n / 1e12).toFixed(1)} T`
  if (n >= 1e9) return `${(n / 1e9).toFixed(1)} G`
  if (n >= 1e6) return `${(n / 1e6).toFixed(1)} M`
  if (n >= 1e3) return `${(n / 1e3).toFixed(1)} k`
  return String(Math.round(n))
}
