import React, { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'

export const MISSIONS = [
  { id: 'timeline', xp: 10, emoji: '🕰️', label: 'Time traveller — open 5 timeline events' },
  { id: 'ascii-flip', xp: 15, emoji: '🔧', label: 'Bit flipper — change letter case by flipping bit 5' },
  { id: 'ascii-xor', xp: 10, emoji: '🫥', label: 'Turn a space into NUL with XOR 0x20' },
  { id: 'codepage-hu', xp: 15, emoji: '🥘', label: 'Find the bytes of ő and ű in Latin-2' },
  { id: 'moji-1', xp: 10, emoji: '🕵️', label: 'Mojibake case #1 solved' },
  { id: 'moji-2', xp: 10, emoji: '🕵️', label: 'Mojibake case #2 solved' },
  { id: 'moji-3', xp: 10, emoji: '🕵️', label: 'Mojibake case #3 solved' },
  { id: 'escape-copy', xp: 10, emoji: '📋', label: 'Copy an escape sequence' },
  { id: 'utf8-emoji', xp: 15, emoji: '😀', label: 'Inspect a character beyond U+FFFF' },
  { id: 'trap-invisible', xp: 10, emoji: '👻', label: 'Catch the invisible soft hyphen' },
  { id: 'trap-normal', xp: 10, emoji: '🧬', label: 'Normalise two look-alike strings' },
  { id: 'trap-case', xp: 10, emoji: '🇹🇷', label: 'Meet the Turkish dotless i' },
  { id: 'trap-homoglyph', xp: 15, emoji: '🎭', label: 'Spot the impostor letter' },
  { id: 'trap-length', xp: 10, emoji: '📏', label: 'Learn that length is a lie' },
  { id: 'trap-space', xp: 10, emoji: '␣', label: 'Test the 17+ kinds of space' },
  { id: 'collation', xp: 15, emoji: '🔤', label: 'Sort Hungarian-style' },
  { id: 'flashcards', xp: 20, emoji: '🃏', label: 'Master every flashcard' },
  { id: 'quiz-done', xp: 30, emoji: '🏆', label: 'Pass the warm-up arena (70%+)' },

  // ---- Week 2: tokenisation
  { week: 2, id: 'w2-zipf', xp: 10, emoji: '📉', label: 'Meet Zipf: generate a power-law corpus' },
  { week: 2, id: 'w2-lies', xp: 10, emoji: '🤥', label: 'Catch 4 whitespace lies' },
  { week: 2, id: 'w2-regex-play', xp: 15, emoji: '🧪', label: 'Try 5 regex playground presets' },
  { week: 2, id: 'w2-guess', xp: 20, emoji: '🔮', label: 'Guess the regex output (4/5+)' },
  { week: 2, id: 'w2-bt-compose', xp: 10, emoji: '🧮', label: 'Count the ways (a+)+ can split 5+ letters' },
  { week: 2, id: 'w2-bt-boom', xp: 15, emoji: '💥', label: 'Trigger catastrophic backtracking' },
  { week: 2, id: 'w2-redflags', xp: 15, emoji: '🚩', label: 'Spot the dangerous regexes (6/8+)' },
  { week: 2, id: 'w2-lexer', xp: 25, emoji: '🛠️', label: 'Build a lexer that gets all 8 tokens right' },
  { week: 2, id: 'w2-sent', xp: 15, emoji: '✂️', label: 'Split sentences without breaking Dr. or p.m.' },
  { week: 2, id: 'w2-bpe-train', xp: 15, emoji: '🧬', label: 'Learn 6 BPE merges' },
  { week: 2, id: 'w2-bpe-oov', xp: 10, emoji: '🧩', label: 'Encode an unseen word with BPE' },
  { week: 2, id: 'w2-unigram', xp: 15, emoji: '🕸️', label: 'Find a word where greedy ≠ Unigram' },
  { week: 2, id: 'w2-showdown', xp: 15, emoji: '🥊', label: 'Settle the tokeniser showdown' },
  { week: 2, id: 'w2-flashcards', xp: 20, emoji: '🃏', label: 'Master every Week 2 flashcard' },
  { week: 2, id: 'w2-quiz-done', xp: 30, emoji: '🏆', label: 'Pass the Week 2 arena (70%+)' },

  // ---- Week 3: n-grams & language models
  { week: 3, id: 'w3-char3', xp: 10, emoji: '🔪', label: 'Slice the Hungarian monster word into trigrams' },
  { week: 3, id: 'w3-count', xp: 15, emoji: '🔢', label: 'Count n-grams correctly 3 times in a row' },
  { week: 3, id: 'w3-company', xp: 10, emoji: '👯', label: 'Compare the company two words keep (3 pairs)' },
  { week: 3, id: 'w3-babble', xp: 10, emoji: '🎰', label: 'Spin the babble machine' },
  { week: 3, id: 'w3-parrot', xp: 15, emoji: '🦜', label: 'Make an n-gram model parrot its corpus (70%+ copied)' },
  { week: 3, id: 'w3-zero', xp: 10, emoji: '0️⃣', label: 'Find a sentence with probability zero' },
  { week: 3, id: 'w3-rescue', xp: 15, emoji: '🛟', label: 'Rescue a zero-probability sentence with smoothing' },
  { week: 3, id: 'w3-sf', xp: 15, emoji: '🌉', label: 'Beat the San Francisco problem with Kneser–Ney' },
  { week: 3, id: 'w3-sparse', xp: 10, emoji: '🕳️', label: 'Visit the sparsity gap at n=3' },
  { week: 3, id: 'w3-backoff', xp: 15, emoji: '↩️', label: 'Watch a trigram back off to a unigram' },
  { week: 3, id: 'w3-unk', xp: 10, emoji: '❓', label: 'Feed KenLM gibberish and meet <unk>' },
  { week: 3, id: 'w3-compare', xp: 10, emoji: '⚖️', label: 'Compare the perplexity of 4 sentences' },
  { week: 3, id: 'w3-heshe', xp: 10, emoji: '👫', label: 'Notice that “he went to” = “she went to”' },
  { week: 3, id: 'w3-langid', xp: 20, emoji: '🌍', label: 'Identify 5 mystery languages' },
  { week: 3, id: 'w3-langfool', xp: 15, emoji: '🃏', label: 'Fool the language detector (under 60% confidence)' },
  { week: 3, id: 'w3-measures', xp: 15, emoji: '🧲', label: 'Rank collocations with all four measures' },
  { week: 3, id: 'w3-mohamed', xp: 10, emoji: '🙅', label: 'Meet the “Mohamed Lee” problem' },
  { week: 3, id: 'w3-fingerprint', xp: 10, emoji: '🧬', label: 'Add your own text to the style fingerprint' },
  { week: 3, id: 'w3-author', xp: 20, emoji: '🕵️', label: 'Unmask 3 of 4 authors' },
  { week: 3, id: 'w3-flashcards', xp: 20, emoji: '🃏', label: 'Master every Week 3 flashcard' },
  { week: 3, id: 'w3-quiz-done', xp: 30, emoji: '🏆', label: 'Pass the Week 3 arena (70%+)' },

  // ---- Week 4: spell checking, morphology & POS tagging
  { week: 4, id: 'w4-damerau', xp: 15, emoji: '⌨️', label: 'Spot the transposition win in Damerau–Levenshtein' },
  { week: 4, id: 'w4-noisy', xp: 15, emoji: '📡', label: 'Fix 3 noisy-channel typos & find Hunspell’s blind spot' },
  { week: 4, id: 'w4-hunspell', xp: 15, emoji: '📖', label: 'Inspect EN/HU/DE words & teach Hunspell a new noun' },
  { week: 4, id: 'w4-mdl', xp: 15, emoji: '⚖️', label: 'Compare BPE, Morfessor MDL & linguistic splits' },
  { week: 4, id: 'w4-stem-lemma', xp: 15, emoji: '🌱', label: 'Catch where stemming breaks vs. lemmatisation' },
  { week: 4, id: 'w4-balance', xp: 15, emoji: '🎵', label: 'Encode 2 lemma rules & balance vowel harmony' },
  { week: 4, id: 'w4-viterbi', xp: 20, emoji: '🌲', label: 'Walk the Viterbi trellis to tag a full sentence' },
  { week: 4, id: 'w4-brill', xp: 15, emoji: '🩹', label: 'Apply Brill rules to patch POS tagger mistakes' },
  { week: 4, id: 'w4-flashcards', xp: 20, emoji: '🃏', label: 'Master every Week 4 flashcard' },
  { week: 4, id: 'w4-quiz-done', xp: 30, emoji: '🏆', label: 'Pass the Week 4 arena (70%+)' },

  // ---- Week 5: syntax & parsing
  { week: 5, id: 'w5-ambiguity', xp: 15, emoji: '🐘', label: 'Groucho Marx unmasked — toggle both parses of the pajamas joke' },
  { week: 5, id: 'w5-garden', xp: 15, emoji: '🐴', label: 'Garden path survivor — step through the treacherous sentence' },
  { week: 5, id: 'w5-tree-duel', xp: 15, emoji: '🌲', label: 'Constituency vs Dependency duel — compare S→NP VP with UD arcs' },
  { week: 5, id: 'w5-ud-inspect', xp: 15, emoji: '🔍', label: 'CoNLL-U inspector — click all words in a sentence to inspect heads' },
  { week: 5, id: 'w5-nonprojective', xp: 20, emoji: '⚡', label: 'Crossed wires — discover non-projectivity in Hungarian/German' },
  { week: 5, id: 'w5-shift-reduce', xp: 20, emoji: '🥞', label: 'Shift-Reduce master — parse a full sentence with stack & buffer' },
  { week: 5, id: 'w5-eval', xp: 15, emoji: '🎯', label: 'Score the parser — compute UAS and LAS attachment scores' },
  { week: 5, id: 'w5-chunk', xp: 15, emoji: '🥪', label: 'Shallow parse — run NP/VP/PP chunking on 3 sentences' },
  { week: 5, id: 'w5-ner', xp: 15, emoji: '🕵️', label: 'Entity hunter — identify B-PER, B-LOC, B-ORG entities with BIO tags' },
  { week: 5, id: 'w5-flashcards', xp: 20, emoji: '🃏', label: 'Master every Week 5 flashcard' },
  { week: 5, id: 'w5-quiz-done', xp: 30, emoji: '🏆', label: 'Pass the Week 5 arena (70%+)' },
]

const STEP = 50
const TITLES = [
  'Byte Rookie', 'Bit Flipper', 'Codepage Survivor', 'Escape Artist', 'Mojibake Hunter', 'Normalisation Ninja', 'Unicode Wizard', 'Grapheme Guru',
  'Regex Wrangler', 'Lookaround Lord', 'Lexer Smith', 'Token Tamer', 'Subword Sage', 'Tokenisation Titan',
  'Gram Gatherer', 'Markov Mimic', 'Smoothing Sage', 'Perplexity Pilot', 'N-gram Overlord',
  'Edit Apprentice', 'Affix Alchemist', 'Morpheme Miner', 'Lemma Legend', 'Viterbi Voyager',
  'Tree Climber', 'Dependency Detective', 'Arc Archer', 'Constituency Captain', 'Shift-Reduce Sorcerer', 'Syntax Sovereign',
]
export const levelOf = (xp) => Math.floor(xp / STEP) + 1
export const titleOf = (level) => TITLES[Math.min(level - 1, TITLES.length - 1)]
export const LEVEL_STEP = STEP

const KEY = 'cl-week1-progress-v1'
const XPContext = createContext(null)

function load() {
  try {
    return JSON.parse(localStorage.getItem(KEY) || '{}')
  } catch {
    return {}
  }
}
const sum = (d) => Object.values(d).reduce((a, b) => a + b.xp, 0)

export function fireConfetti() {
  window.dispatchEvent(new CustomEvent('confetti'))
}

export function XPProvider({ children }) {
  const [done, setDone] = useState(load)
  const [toasts, setToasts] = useState([])
  const ref = useRef(done)
  const nextId = useRef(0)

  const award = useCallback((id, xp, label) => {
    if (ref.current[id]) return
    const before = levelOf(sum(ref.current))
    const next = { ...ref.current, [id]: { xp, label } }
    ref.current = next
    setDone(next)
    try {
      localStorage.setItem(KEY, JSON.stringify(next))
    } catch {
      /* private mode */
    }
    const tid = nextId.current++
    const lvlUp = levelOf(sum(next)) > before
    setToasts((t) => [...t, { id: tid, xp, label, lvlUp }])
    setTimeout(() => setToasts((t) => t.filter((x) => x.id !== tid)), 3200)
    if (lvlUp) fireConfetti()
  }, [])

  const reset = useCallback(() => {
    ref.current = {}
    setDone({})
    try {
      localStorage.removeItem(KEY)
    } catch {
      /* ignore */
    }
  }, [])

  const xp = sum(done)
  return (
    <XPContext.Provider value={{ done, xp, award, reset, toasts }}>{children}</XPContext.Provider>
  )
}

export const useXP = () => useContext(XPContext)

/** award() by mission id, using the xp/label from MISSIONS. */
export function useMission() {
  const { award } = useXP()
  return useCallback(
    (id) => {
      const m = MISSIONS.find((x) => x.id === id)
      if (m) award(id, m.xp, m.label)
    },
    [award],
  )
}

export function Toasts() {
  const { toasts } = useXP()
  return (
    <div className="toasts" aria-live="polite">
      {toasts.map((t) => (
        <div key={t.id} className="toast">
          <b>+{t.xp} XP</b>
          <span>{t.lvlUp ? '🎉 Level up!' : t.label}</span>
        </div>
      ))}
    </div>
  )
}

export function Confetti() {
  const [bits, setBits] = useState([])
  useEffect(() => {
    const onFire = () => {
      const colors = ['#ff6bd6', '#7c5cff', '#36e2ff', '#ffd23f', '#5cff9d']
      const glyphs = ['á', 'ő', 'ß', 'Ж', '😀', '0', '1', 'ű', '日', '€', '✂️', '▁', '(?=', '.*?', 'P(w|h)', '3-gram', 'PMI', '<s>', '🦜', 'UPOS', '+ban', 'MDL', 'Viterbi', 'S→NP', 'nsubj', 'obj', 'ROOT', 'CYK', 'CoNLL-U', 'B-PER']
      const made = Array.from({ length: 46 }, (_, i) => ({
        id: `${Date.now()}-${i}`,
        left: Math.random() * 100,
        delay: Math.random() * 0.4,
        dur: 1.8 + Math.random() * 1.6,
        color: colors[i % colors.length],
        glyph: glyphs[i % glyphs.length],
        rot: Math.random() * 720 - 360,
        size: 16 + Math.random() * 18,
      }))
      setBits((b) => [...b, ...made])
      setTimeout(() => setBits((b) => b.filter((x) => !made.includes(x))), 4000)
    }
    window.addEventListener('confetti', onFire)
    return () => window.removeEventListener('confetti', onFire)
  }, [])
  return (
    <div className="confetti" aria-hidden="true">
      {bits.map((b) => (
        <span
          key={b.id}
          style={{
            left: `${b.left}%`,
            color: b.color,
            fontSize: b.size,
            animationDelay: `${b.delay}s`,
            animationDuration: `${b.dur}s`,
            '--rot': `${b.rot}deg`,
          }}
        >
          {b.glyph}
        </span>
      ))}
    </div>
  )
}
