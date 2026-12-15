/* Week 7 helpers: a tiny hand-tagged corpus, abstraction ladder, cloze scoring and a "mosaic" pattern engine. */

/* ------------------------------------------------------------------ tiny tagged corpus */
// word -> [lemma, UPOS]. A token like "look/NOUN" overrides the tag.
const LEX = {
  she: ['she', 'PRON'], he: ['he', 'PRON'], they: ['they', 'PRON'], we: ['we', 'PRON'], i: ['i', 'PRON'], it: ['it', 'PRON'],
  him: ['he', 'PRON'], her: ['her', 'DET'], his: ['his', 'DET'], my: ['my', 'DET'], the: ['the', 'DET'], a: ['a', 'DET'], this: ['this', 'DET'],
  at: ['at', 'ADP'], after: ['after', 'ADP'], for: ['for', 'ADP'], up: ['up', 'ADP'], into: ['into', 'ADP'], out: ['out', 'ADP'],
  to: ['to', 'ADP'], of: ['of', 'ADP'], like: ['like', 'ADP'], off: ['off', 'ADP'],
  are: ['be', 'AUX'], will: ['will', 'AUX'],
  look: ['look', 'VERB'], looks: ['look', 'VERB'], looked: ['look', 'VERB'], looking: ['look', 'VERB'],
  take: ['take', 'VERB'], takes: ['take', 'VERB'], took: ['take', 'VERB'],
  learn: ['learn', 'VERB'], finish: ['finish', 'VERB'],
  good: ['good', 'ADJ'], promising: ['promising', 'ADJ'], old: ['old', 'ADJ'], new: ['new', 'ADJ'], quiet: ['quiet', 'ADJ'],
  forward: ['forward', 'ADV'], again: ['again', 'ADV'],
  map: ['map', 'NOUN'], sky: ['sky', 'NOUN'], stars: ['star', 'NOUN'], results: ['result', 'NOUN'], data: ['data', 'NOUN'],
  problem: ['problem', 'NOUN'], baby: ['baby', 'NOUN'], brother: ['brother', 'NOUN'], dog: ['dog', 'NOUN'], house: ['house', 'NOUN'],
  keys: ['key', 'NOUN'], job: ['job', 'NOUN'], answer: ['answer', 'NOUN'], place: ['place', 'NOUN'], word: ['word', 'NOUN'],
  number: ['number', 'NOUN'], father: ['father', 'NOUN'], holiday: ['holiday', 'NOUN'], weekend: ['weekend', 'NOUN'],
  rain: ['rain', 'NOUN'], hat: ['hat', 'NOUN'], cake: ['cake', 'NOUN'], plan: ['plan', 'NOUN'], menu: ['menu', 'NOUN'],
  bus: ['bus', 'NOUN'], school: ['school', 'NOUN'], road: ['road', 'NOUN'], train: ['train', 'NOUN'], work: ['work', 'NOUN'],
  care: ['care', 'NOUN'], mother: ['mother', 'NOUN'], time: ['time', 'NOUN'], hours: ['hour', 'NOUN'], coat: ['coat', 'NOUN'],
  plane: ['plane', 'NOUN'], noon: ['noon', 'NOUN'], matter: ['matter', 'NOUN'], thieves: ['thief', 'NOUN'], garden: ['garden', 'NOUN'],
}

const RAW = [
  'she looks at the map', // 0
  'he looked at the sky',
  'they look at the stars',
  'we are looking at the results',
  'i will look at the data',
  'she looks at him', // 5
  'he looked at her/PRON',
  'we look at the problem again',
  'he looked at the baby',
  'she looks after the baby',
  'he looked after his brother', // 10
  'they look after the old dog',
  'we are looking after the house',
  'she looks after her mother',
  'i look for my keys',
  'she looked for a new job', // 15
  'they are looking for the answer',
  'he looks for a quiet place',
  'they look for the dog',
  'we look up the word',
  'she looked up the number', // 20
  'he looks up to his father',
  'they look forward to the holiday',
  'i look forward to the weekend',
  'this/PRON looks good',
  'it looks like rain', // 25
  'the plan looks promising',
  'the cake looks like a hat',
  'take a look/NOUN at this/PRON',
  'she took a look/NOUN at the menu',
  'we took a look/NOUN at the plan', // 30
  'i will look into the matter',
  'they looked into the problem',
  'they look out for thieves',
  'he took the bus to school',
  'they took the old road', // 35
  'we take the train to work',
  'she took a new job',
  'i will take care of the dog',
  'she takes care of her mother',
  'they took care of the garden', // 40
  'it takes time to/PART learn',
  'it took hours to/PART finish',
  'he takes off his coat',
  'the plane took off at noon',
]

export const CORPUS = RAW.map((s, id) => ({
  id,
  toks: s.split(' ').map((raw) => {
    const [w, over] = raw.split('/')
    const [lemma, pos] = LEX[w] || [w, 'X']
    return { w, lemma, pos: over || pos }
  }),
}))

export const CONTENT_POS = new Set(['NOUN', 'VERB', 'ADJ'])

/* ------------------------------------------------------------------ abstraction ladder */
export const LEVELS = [
  { id: 'word', emoji: '🔤', label: 'Words', how: 'surface forms exactly as written', f: (t) => t.w },
  { id: 'lemma', emoji: '🌱', label: 'Lemmas', how: 'inflection removed (looks, looked, looking → look)', f: (t) => t.lemma },
  { id: 'pos', emoji: '🏷️', label: 'POS tags', how: 'only the word class survives', f: (t) => t.pos },
  { id: 'skel', emoji: '🦴', label: 'Skeleton', how: 'function words stay, content words shrink to their class', f: (t) => (CONTENT_POS.has(t.pos) ? t.pos : t.w) },
]

export function ladderStats(level, n) {
  const f = LEVELS.find((l) => l.id === level).f
  const counts = new Map()
  const vocab = new Set()
  let total = 0
  for (const s of CORPUS) {
    const seq = ['<s>', ...s.toks.map(f), '</s>']
    seq.forEach((x) => vocab.add(x))
    for (let i = 0; i + n <= seq.length; i++) {
      const g = seq.slice(i, i + n).join(' ')
      counts.set(g, (counts.get(g) || 0) + 1)
      total++
    }
  }
  const types = counts.size
  const hapax = [...counts.values()].filter((c) => c === 1).length
  const top = [...counts.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).slice(0, 6)
  return { vocab: vocab.size, total, types, hapax, reuse: 1 - hapax / total, top }
}

/* ------------------------------------------------------------------ cloze: left-only vs both sides */
const BOS = '<s>'
const EOS = '</s>'
const padded = (s) => [BOS, BOS, ...s.toks.map((t) => t.w), EOS]

function countsWithout(skipId) {
  const u = new Map()
  const b = new Map()
  const t = new Map()
  const hist1 = new Map()
  const hist2 = new Map()
  let N = 0
  const inc = (m, k) => m.set(k, (m.get(k) || 0) + 1)
  for (const s of CORPUS) {
    if (s.id === skipId) continue
    const p = padded(s)
    for (let i = 2; i < p.length; i++) {
      inc(u, p[i])
      N++
      inc(b, `${p[i - 1]} ${p[i]}`)
      inc(hist1, p[i - 1])
      inc(t, `${p[i - 2]} ${p[i - 1]} ${p[i]}`)
      inc(hist2, `${p[i - 2]} ${p[i - 1]}`)
    }
  }
  return { u, b, t, hist1, hist2, N }
}

// stupid-backoff probability of `next` after the two-word history (h2, h1)
function sb(c, h2, h1, next) {
  const c3 = c.t.get(`${h2} ${h1} ${next}`) || 0
  if (c3 > 0) return c3 / c.hist2.get(`${h2} ${h1}`)
  const c2 = c.b.get(`${h1} ${next}`) || 0
  if (c2 > 0) return (0.4 * c2) / c.hist1.get(h1)
  return (0.16 * ((c.u.get(next) || 0) + 0.1)) / c.N
}

export const CLOZE = [
  { id: 'c1', sentence: 'they look ___ to the holiday', sid: 22, at: 2, hint: 'A phrasal verb whose particle only shows up two words later.' },
  { id: 'c2', sentence: 'we ___ up the word', sid: 19, at: 1, hint: 'Which form of the verb? The particle that follows is a big clue.' },
  { id: 'c3', sentence: 'he ___ off his coat', sid: 43, at: 1, hint: 'The right context finds the verb, but can it find the right inflection?' },
  { id: 'c4', sentence: 'she took a ___ at the menu', sid: 29, at: 3, hint: 'Light-verb construction: take a ___ at.' },
  { id: 'c5', sentence: 'we are looking ___ the house', sid: 12, at: 3, hint: 'Which preposition? The article after the gap does not help much.' },
]

export function clozeRank(item, useRight) {
  const s = CORPUS[item.sid]
  const p = padded(s)
  const i = item.at + 2
  const c = countsWithout(item.sid)
  const l2 = p[i - 2]
  const l1 = p[i - 1]
  const r1 = p[i + 1]
  const r2 = p[i + 2] ?? EOS
  const cands = [...c.u.keys()].filter((w) => w !== EOS)
  const scored = cands.map((w) => {
    let sc = sb(c, l2, l1, w)
    if (useRight) {
      sc *= sb(c, l1, w, r1)
      if (r1 !== EOS) sc *= sb(c, w, r1, r2)
    }
    return [w, sc]
  })
  const tot = scored.reduce((a, [, x]) => a + x, 0)
  scored.sort((a, b) => b[1] - a[1])
  const rank = scored.findIndex(([w]) => w === p[i]) + 1
  return { answer: p[i], rank, top: scored.slice(0, 5).map(([w, x]) => [w, x / tot]) }
}

/* ------------------------------------------------------------------ mosaic patterns */
export const OFFSETS = [-1, 1, 2]
export const MODES = ['w', 'p', '*'] // literal word · POS class · wildcard
const SPEC = { w: 2, p: 1, '*': 0 }

export function occurrencesOf(lemma) {
  const out = []
  for (const s of CORPUS) {
    s.toks.forEach((t, i) => {
      if (t.lemma === lemma) out.push({ s, i, id: `${s.id}:${i}` })
    })
  }
  return out
}

function around(occ, off) {
  const j = occ.i + off
  if (j < 0) return { w: BOS, pos: BOS }
  if (j >= occ.s.toks.length) return { w: EOS, pos: EOS }
  return occ.s.toks[j]
}

export const slotText = (occ, off, mode) => (mode === '*' ? '*' : mode === 'p' ? around(occ, off).pos : around(occ, off).w)
export const patternKey = (occ, modes) => OFFSETS.map((off, k) => slotText(occ, off, modes[k])).join(' ')
export const specificity = (modes) => modes.reduce((a, m) => a + SPEC[m], 0)

export function matches(occs, seed, modes) {
  const key = patternKey(seed, modes)
  return occs.filter((o) => patternKey(o, modes) === key)
}

const allModes = (() => {
  const out = []
  for (const a of MODES) for (const b of MODES) for (const c of MODES) out.push([a, b, c])
  return out
})()
export const literalCount = (modes) => modes.filter((m) => m === 'w').length

/** The "permute → frequency list → set cover" idea from the lecture. */
export function autoMosaic(occs, minSup) {
  const table = new Map()
  for (const o of occs) {
    for (const modes of allModes) {
      const key = `${modes.join('')}|${patternKey(o, modes)}`
      if (!table.has(key)) table.set(key, { modes, key: patternKey(o, modes), ids: new Set(), spec: specificity(modes) })
      table.get(key).ids.add(o.id)
    }
  }
  const frequent = [...table.values()].filter((p) => p.ids.size >= minSup && literalCount(p.modes) >= 1)
  const covered = new Set()
  const picked = []
  // greedy set cover, most specific first: literal words beat classes, classes beat wildcards,
  // and a pattern is only kept if it claims at least `minSup` lines nobody else claimed yet
  for (;;) {
    let best = null
    for (const p of frequent) {
      let fresh = 0
      for (const id of p.ids) if (!covered.has(id)) fresh++
      if (fresh < minSup) continue
      const cand = { ...p, fresh, lit: literalCount(p.modes) }
      if (!best || cand.lit > best.lit || (cand.lit === best.lit && (cand.fresh > best.fresh || (cand.fresh === best.fresh && cand.spec > best.spec)))) best = cand
    }
    if (!best) break
    for (const id of best.ids) covered.add(id)
    picked.push(best)
  }
  return { picked, covered, candidates: table.size, frequent: frequent.length }
}
