import React, { useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'

const STEM_WORDS = [
  {
    word: 'running',
    lang: 'EN',
    stem: 'run',
    lemma: 'run',
    note: 'Easy regular case: both Porter and spaCy agree.',
    trap: false,
  },
  {
    word: 'runned',
    lang: 'EN',
    stem: 'run',
    lemma: 'runned',
    note: 'Non-word / over-regularised form: Porter chops -ned; spaCy leaves unknown "runned" unchanged.',
    trap: false,
  },
  {
    word: 'ran',
    lang: 'EN',
    stem: 'ran',
    lemma: 'run',
    note: 'Irregular past! Porter cannot map "ran" → "run"; spaCy’s dictionary/lemmatizer knows it.',
    trap: true,
  },
  {
    word: 'better',
    lang: 'EN',
    stem: 'better',
    lemma: 'good (or well)',
    note: 'Suppletive comparative! Stemming leaves "better" untouched; lemmatisation maps it to "good".',
    trap: true,
  },
  {
    word: 'studies',
    lang: 'EN',
    stem: 'studi',
    lemma: 'study',
    note: 'Classic Porter artefact: "studi" is NOT an English word, just an equivalence class!',
    trap: true,
  },
  {
    word: 'fejetlenség',
    lang: 'HU (emMorph)',
    stem: 'fejetlenség',
    lemma: 'fej + etlen + ség',
    dstem: 'fej',
    note: 'emMorph distinguishes stem (fejetlenség), full morphological analysis, and derivational stem (dstem: fej).',
    trap: true,
  },
  {
    word: 'kutyával',
    lang: 'HU (emMorph)',
    stem: 'kutya',
    lemma: 'kutya + -val (Ins)',
    dstem: 'kutya',
    note: 'Handles vowel lengthening (a → á) before -val: kutyával → kutya.',
    trap: false,
  },
  {
    word: 'működik',
    lang: 'HU (emMorph)',
    stem: 'működik',
    lemma: 'működik [/V][Prs.NDef.3Sg]',
    dstem: 'működik',
    note: 'Hungarian citation form for verbs is 3Sg present indefinite (not infinitive).',
    trap: false,
  },
]

function longestCommonSubstring(a, b) {
  const m = a.length
  const n = b.length
  const dp = Array.from({ length: m + 1 }, () => Array(n + 1).fill(0))
  let bestLen = 0
  let bestA = 0
  let bestB = 0
  for (let i = 1; i <= m; i++) {
    for (let j = 1; j <= n; j++) {
      if (a[i - 1] === b[j - 1]) {
        dp[i][j] = dp[i - 1][j - 1] + 1
        if (dp[i][j] > bestLen) {
          bestLen = dp[i][j]
          bestA = i - bestLen
          bestB = j - bestLen
        }
      }
    }
  }
  return { aStart: bestA, bStart: bestB, size: bestLen }
}

function encodeLemmaRule(word, lemma, minLen = 2) {
  if (!word || !lemma) return null
  const ws = word[0]
  const ls = lemma[0]
  let casing = 0
  if (ws !== ls) {
    if (ws.toLowerCase() === ls) casing = -1
    else if (ws.toUpperCase() === ls) casing = 1
  }
  const { aStart, bStart, size } = longestCommonSubstring(word.toLowerCase(), lemma.toLowerCase())
  let removeStart, removeEnd, addStart, addEnd
  if (size < minLen) {
    removeStart = 0
    removeEnd = word.length
    addStart = ''
    addEnd = lemma
  } else {
    removeStart = aStart
    removeEnd = word.length - removeStart - size
    addStart = word.slice(0, bStart)
    addEnd = lemma.slice(bStart + size)
  }
  const caseSym = casing === 0 ? '-' : casing === -1 ? '_' : '^'
  const repr = `(${caseSym}, <-${removeStart}+'${addStart}', >-${removeEnd}+'${addEnd}')`

  // Decode back to verify
  const subEnd = Math.max(0, word.length - removeEnd)
  let decoded = word.slice(0, subEnd) + addEnd
  const subStart = Math.min(removeStart, decoded.length)
  decoded = addStart + decoded.slice(subStart)
  if (decoded.length > 0 && casing === 1) decoded = decoded[0].toUpperCase() + decoded.slice(1)
  else if (decoded.length > 0 && casing === -1) decoded = decoded[0].toLowerCase() + decoded.slice(1)

  return { casing, removeStart, removeEnd, addStart, addEnd, repr, decoded, matchSize: size }
}

const LEMMA_PRESETS = [
  ['legrosszabb', 'rossz', 'Superlative circumfix'],
  ['Bokrot', 'Bokor', 'Proper name always capitalised'],
  ['Almával', 'alma', 'Sentence-initial capitalisation'],
  ['budapesti', 'Budapest', 'Adjective derived from proper name'],
  ['házakban', 'ház', 'Agglutinative plural + case'],
]

const HARMONY_GROUPS = [
  { group: 'ban / ben', items: [{ suf: '-ban', raw: 435 }, { suf: '-ben', raw: 46 }] },
  { group: 'nak / nek', items: [{ suf: '-nak', raw: 385 }, { suf: '-nek', raw: 42 }] },
  { group: 'hoz / hez / höz', items: [{ suf: '-hoz', raw: 225 }, { suf: '-hez', raw: 39 }, { suf: '-höz', raw: 4 }] },
]

export function LemmaLab() {
  const mission = useMission()
  const [selWord, setSelWord] = useState('studies')
  const [seenWords, setSeenWords] = useState(() => new Set(['studies']))

  const [wordIn, setWordIn] = useState('legrosszabb')
  const [lemmaIn, setLemmaIn] = useState('rossz')
  const [testedPairs, setTestedPairs] = useState(() => new Set(['legrosszabb->rossz']))
  const [balanced, setBalanced] = useState(false)

  const cur = STEM_WORDS.find((x) => x.word === selWord) || STEM_WORDS[0]
  const rule = useMemo(() => encodeLemmaRule(wordIn, lemmaIn), [wordIn, lemmaIn])

  const pickWord = (w) => {
    setSelWord(w)
    const next = new Set(seenWords)
    next.add(w)
    setSeenWords(next)
    const hasTrap = [...next].some((x) => STEM_WORDS.find((s) => s.word === x)?.trap)
    if (next.size >= 3 && hasTrap) mission('w4-stem-lemma')
  }

  const pickPreset = (w, l) => {
    setWordIn(w)
    setLemmaIn(l)
    const next = new Set(testedPairs)
    next.add(`${w}->${l}`)
    setTestedPairs(next)
    if (next.size >= 2 && balanced) mission('w4-balance')
  }

  const toggleBalance = () => {
    const nextBal = !balanced
    setBalanced(nextBal)
    if (nextBal && testedPairs.size >= 2) mission('w4-balance')
  }

  return (
    <Section
      id="lemma"
      num="04"
      emoji="🌱"
      title="Stemming, lemmatisation &amp; suffix balancing"
      tagline="Chopping suffixes vs. finding the dictionary base form — and fixing vowel-harmony bias."
    >
      <div className="card">
        <h3>Porter Stemmer vs. spaCy Lemmatizer vs. emMorph</h3>
        <div className="btn-row">
          {STEM_WORDS.map((item) => (
            <button
              key={item.word}
              className={`btn small toggle ${selWord === item.word ? 'on' : ''}`}
              onClick={() => pickWord(item.word)}
            >
              {item.word} {seenWords.has(item.word) ? '✓' : ''}
            </button>
          ))}
        </div>

        <div className="hun-grid">
          <div className="mini">
            <b>Surface ({cur.lang})</b>
            <span><code>{cur.word}</code></span>
          </div>
          <div className="mini">
            <b>Porter Stemmer</b>
            <span><code>{cur.stem}</code></span>
          </div>
          <div className="mini">
            <b>Lemma / Analysis</b>
            <span><code>{cur.lemma}</code></span>
          </div>
          {cur.dstem && (
            <div className="mini">
              <b>emMorph dstem</b>
              <span><code>{cur.dstem}</code></span>
            </div>
          )}
        </div>
        <Callout kind={cur.trap ? 'warn' : 'tip'} title="Trade-off: simplicity vs. accuracy">
          {cur.note}
        </Callout>
        <p className="mission-hint">🎯 Mission: inspect 3 words including an irregular or stemmer trap (e.g. <code>ran</code>, <code>better</code>, <code>studies</code>, <code>fejetlenség</code>) (+15 XP).</p>
      </div>

      <div className="card">
        <h3>Generalized Lemma Transformation &amp; Vowel-Harmony Balancing</h3>
        <p className="muted">
          Supervised lemmatisers encode <code>(word, lemma)</code> as a compact edit script using the <b>Longest Common Substring</b>:
          casing + chars removed/added at start &amp; end.
        </p>

        <div className="duo">
          <div>
            <span className="field-label">Surface word</span>
            <input value={wordIn} onChange={(e) => setWordIn(e.target.value)} spellCheck="false" />
          </div>
          <div>
            <span className="field-label">Target lemma</span>
            <input value={lemmaIn} onChange={(e) => setLemmaIn(e.target.value)} spellCheck="false" />
          </div>
        </div>

        <div className="btn-row">
          {LEMMA_PRESETS.map(([w, l, tip]) => (
            <button
              key={`${w}-${l}`}
              className={`btn small toggle ${wordIn === w && lemmaIn === l ? 'on' : ''}`}
              onClick={() => pickPreset(w, l)}
              title={tip}
            >
              {w} → {l}
            </button>
          ))}
        </div>

        {rule && (
          <div className="mystery">
            <div><b>Encoded transformation:</b> <code>{rule.repr}</code></div>
            <div style={{ marginTop: 6 }}>
              <b>Decoded check:</b> <code>{wordIn}</code> → <code>{rule.decoded}</code>{' '}
              {rule.decoded === lemmaIn ? <span className="pill good">✓ exact match</span> : <span className="pill bad">✗ mismatch</span>}
            </div>
          </div>
        )}

        <h4>Hungarian vowel-harmony balancing (from lab4.py)</h4>
        <p className="muted">
          In the training sample, back-vowel stems (<code>házban</code>, <code>városnak</code>) vastly outnumber front-vowel stems
          (<code>kertben</code>, <code>tükörhöz</code>). Balancing redistributes counts equally across each harmony group!
        </p>

        <button className="btn primary" onClick={toggleBalance}>
          {balanced ? '↩ Show raw unbalanced counts' : '🎵 Balance by Vowel Harmony'}
        </button>

        <div className="harmony-grid">
          {HARMONY_GROUPS.map((g) => {
            const total = g.items.reduce((a, b) => a + b.raw, 0)
            const equal = Math.floor(total / g.items.length)
            return (
              <div key={g.group} className="card flat">
                <b>Group: {g.group}</b>
                {g.items.map((it) => {
                  const val = balanced ? equal : it.raw
                  return (
                    <div key={it.suf} className="lang-row" style={{ gridTemplateColumns: '64px 1fr 48px' }}>
                      <span><code>{it.suf}</code></span>
                      <div className="bar">
                        <div style={{ width: `${Math.min(100, (val / 450) * 100)}%`, background: balanced ? 'var(--green)' : 'var(--pink)' }} />
                      </div>
                      <span className="mono">{val}</span>
                    </div>
                  )
                })}
              </div>
            )
          })}
        </div>
        <p className="mission-hint">🎯 Mission: test at least 2 lemma presets AND click "Balance by Vowel Harmony" (+15 XP).</p>
      </div>
    </Section>
  )
}
