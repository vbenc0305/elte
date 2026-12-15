/* Inter-annotator agreement helpers (Week 8) */

/** m[i][j] = items annotator A gave label i and annotator B gave label j. */
export function cohenFromMatrix(m) {
  const k = m.length
  const rows = m.map((r) => r.reduce((a, b) => a + b, 0))
  const cols = Array.from({ length: k }, (_, j) => m.reduce((a, r) => a + r[j], 0))
  const n = rows.reduce((a, b) => a + b, 0)
  if (n === 0) return { n: 0, po: 0, pe: 0, kappa: 0, rows, cols }
  const po = m.reduce((a, r, i) => a + r[i], 0) / n
  const pe = rows.reduce((a, r, i) => a + r * cols[i], 0) / (n * n)
  const kappa = 1 - pe < 1e-12 ? (po >= 1 ? 1 : 0) : (po - pe) / (1 - pe)
  return { n, po, pe, kappa, rows, cols }
}

export function matrixFromPairs(a, b, labels) {
  const idx = Object.fromEntries(labels.map((l, i) => [l, i]))
  const m = labels.map(() => labels.map(() => 0))
  a.forEach((x, i) => {
    m[idx[x]][idx[b[i]]] += 1
  })
  return m
}

export const cohen = (a, b, labels) => cohenFromMatrix(matrixFromPairs(a, b, labels))

/** Specific agreement for one label: 2·both / (A says + B says). */
export function specificAgreement(m, i) {
  const both = m[i][i]
  const rowSum = m[i].reduce((a, b) => a + b, 0)
  const colSum = m.reduce((a, r) => a + r[i], 0)
  return rowSum + colSum === 0 ? 0 : (2 * both) / (rowSum + colSum)
}

/** Wilson score interval for a proportion k/n. */
export function wilson(k, n, z = 1.96) {
  if (n === 0) return [0, 1]
  const p = k / n
  const d = 1 + (z * z) / n
  const c = (p + (z * z) / (2 * n)) / d
  const h = (z * Math.sqrt((p * (1 - p)) / n + (z * z) / (4 * n * n))) / d
  return [Math.max(0, c - h), Math.min(1, c + h)]
}

export function kappaVerdict(k) {
  if (k >= 0.8) return ['Strong — but still do error analysis', 'good']
  if (k >= 0.6) return ['Substantial — look at which labels disagree', 'good']
  if (k >= 0.4) return ['Moderate — the guide needs work', 'warn']
  if (k > 0.05) return ['Weak — barely above chance', 'bad']
  return ['Chance level — agreement is an illusion', 'bad']
}

/** Small deterministic PRNG so "random" splits are reproducible. */
export function mulberry32(seed) {
  let a = seed >>> 0
  return () => {
    a = (a + 0x6d2b79f5) >>> 0
    let t = a
    t = Math.imul(t ^ (t >>> 15), t | 1)
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}
