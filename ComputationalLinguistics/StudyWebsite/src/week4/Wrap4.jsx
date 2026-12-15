import React, { useState } from 'react'
import { Section, CopyChip } from '../ui.jsx'
import { Flashcards, Quiz } from '../sections/Study.jsx'

const SNIPPETS = [
  {
    id: 'hunspell',
    emoji: '📖',
    title: 'Hunspell wrapper, affixes & hyphenation',
    code: `h_hu = Hunspell('/usr/share/hunspell/hu_HU.dic', '/usr/share/hunspell/hu_HU.aff')
h_hu.show_word('házakban')
h_hu.suggest('házakbann')                # ['házakban', ...]
h_hu.generate('ház', 'kutyák')           # ['házak']

h_hu.add_with_affix('blalavaluta', 'valuta')
h_hu.show_word('blalavalutáitoknak')     # now valid!
h_hu.hyphenate('rendőr')                 # ['rend', 'őr']`,
    result: `Spell: True | Stem: ['ház'] | Analyze: [' st:ház ...']\n['rend', 'őr']  # compound boundary, not ren-dőr`,
    tip: 'Hunspell stores a root lexicon + affix compression rules. add_with_affix() lets a brand-new word inherit an entire inflectional paradigm.',
  },
  {
    id: 'noisy',
    emoji: '📡',
    title: 'Noisy channel: Hunspell + 5-gram KenLM',
    code: `def noisy_channel_context(context_left, word, context_right, hunspell, lm):
    candidates = hunspell.suggest(word)
    if not candidates:
        return word, []
    return max(
        ((cand, lm.score(f'{context_left} {cand} {context_right}'.strip(), bos=True, eos=True))
         for cand in candidates),
        key=lambda x: x[1]
    )[0], candidates

noisy_channel_context('the', 'housess', 'are small', h_en, lm_en)   # -> 'houses'
noisy_channel_context('he', 'runned', 'fast', h_en, lm_en)          # -> blind spot!`,
    result: `the houses are small ['houses', ...]\nhe ruined fast ['ruined', 'runner', 'tuned']  # 'ran' not in edit-distance suggestions!`,
    tip: 'Hunspell generates candidates by edit distance; KenLM ranks them in context. Irregulars like runned -> ran fail if edit distance is too large.',
  },
  {
    id: 'morfessor',
    emoji: '⚖️',
    title: 'Morfessor (MDL) vs. SentencePiece BPE',
    code: `io = morfessor.MorfessorIO()
model = morfessor.BaselineModel()
model.load_data(io.read_corpus_file('temp_corpus.txt'))
model.train_batch()
segments, _ = model.viterbi_segment('unbelievable')

spm.SentencePieceTrainer.train(input='temp_corpus.txt', model_prefix='bpe', vocab_size=50, model_type='bpe')
sp = spm.SentencePieceProcessor(model_file='bpe.model')
sp.encode_as_pieces('unbelievable')`,
    result: `Morfessor: un + believ + e + able  (MDL compression)\nBPE:       ['▁un', 'bel', 'iev', 'able']  (frequency)`,
    tip: 'Morfessor minimises L(Lexicon) + L(Corpus | Lexicon). BPE merges frequent pairs to control vocabulary size.',
  },
  {
    id: 'stem-lemma',
    emoji: '🌱',
    title: 'PorterStemmer vs. spaCy vs. emMorph',
    code: `stemmer = PorterStemmer()
nlp = spacy.load('en_core_web_sm')
for w in ['running', 'runned', 'ran', 'better', 'studies']:
    print(w, 'stem:', stemmer.stem(w), 'lemma:', nlp(w)[0].lemma_)

from emmorphpy import EmMorphPy
m = EmMorphPy()
m.stem('fejetlenség')    # noun lemma
m.dstem('fejetlenség')   # derivational stem -> fej`,
    result: `studies  stem: studi   lemma: study\nbetter   stem: better  lemma: good\nfejetlenség -> dstem: fej`,
    tip: 'Stemmers chop characters (fast, language-crude, may output non-words). Lemmatisers return dictionary base forms.',
  },
  {
    id: 'balance',
    emoji: '🎵',
    title: 'GeneralizedLemmaTransformation & suffix balancing',
    code: `g = GeneralizedLemmaTransformation()
g.encode('legrosszabb', 'rossz', 1000)   # (_, <-3+'', >-3+'')
g.encode('Bokrot', 'Bokor', 1000)        # casing + LCS edit script

HARMONY_GROUPS = [('ban', 'ben'), ('nak', 'nek'), ('hoz', 'hez', 'höz')]
# Group suffix counts by harmony class and redistribute equally`,
    result: `Unbalanced: {'ban': 435, 'ben': 46, 'nak': 385, 'nek': 42, ...}\nBalanced:   {'ban': 240, 'ben': 240, 'nak': 213, 'nek': 213, ...}`,
    tip: 'Using Longest Common Substring handles circumfixes (leg- + -abb) and casing. Balancing prevents back-vowel suffixes from drowning out front-vowel ones.',
  },
  {
    id: 'brill',
    emoji: '🩹',
    title: 'Brill Transformation-Based POS Tagger',
    code: `unigram = UnigramTagger(train)
bigram = BigramTagger(train, backoff=unigram)
trainer = BrillTaggerTrainer(bigram, templates=nltk.brill.brill24())
brill = trainer.train(train, max_rules=100, min_score=2)

print('Baseline:', bigram.accuracy(test))
print('Brill:', brill.accuracy(test))
for rule in brill.rules()[:5]:
    print(rule)   # e.g. TO -> IN if Pos:[1] == AT`,
    result: `Baseline: ~0.89 -> Brill: ~0.91+\nTO -> IN if Pos:AT@[1]`,
    tip: 'Brill tagging is error-driven: start with a baseline tagger, then greedily learn the contextual patch rule that fixes the most remaining errors.',
  },
]

export function PyLab4() {
  const [open, setOpen] = useState('hunspell')
  return (
    <Section id="lab" num="06" emoji="🐍" title="Python lab cheat-sheet" tagline="The practical pipeline from lab4.py — with outputs.">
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
                  <div className="result"><span>▶ output</span><pre>{s.result}</pre></div>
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

const CARDS4 = [
  ['Non-word vs. Real-word error', 'A non-word error ("housess") is not in the dictionary. A real-word error ("I went two the shop") is a valid word in the wrong context.'],
  ['Damerau–Levenshtein', 'Edit distance with insertion, deletion, substitution, AND adjacent transposition (cost 1 instead of 2 for "teh → the").'],
  ['Hunspell', 'Dictionary + affix-rule morphological model. Compresses huge inflectional paradigms (like Hungarian’s 5,040 verb forms) into fast lookup + generation.'],
  ['Agglutinative vs. Fusional', 'Agglutinative languages (Hungarian, Turkish) stack clear, single-feature suffixes; fusional languages (Russian) fuse multiple features and alter stems.'],
  ['Non-concatenative morphology', 'Semitic root-and-pattern systems (e.g. Arabic k-t-b → kataba, kitaab, maktub) interleave vowels into a consonant skeleton.'],
  ['Morfessor (MDL)', 'Unsupervised morphological segmentation using Minimum Description Length: balances lexicon size against corpus encoding length.'],
  ['BPE vs. Morphemes', 'BPE optimises subword frequency for vocabulary control; morphological segmentation aims for reusable, linguistically meaningful units.'],
  ['Stemming vs. Lemmatisation', 'Stemming chops suffixes crudely (may yield non-words like "studi"); lemmatisation returns the canonical dictionary base form ("study", "good").'],
  ['Generalized Lemma Transformation', 'Encodes (word, lemma) via Longest Common Substring + casing + start/end edits — handles circumfixes like legrosszabb → rossz.'],
  ['Suffix balancing', 'Re-weighting training counts across vowel-harmony groups (e.g. -ban/-ben, -hoz/-hez/-höz) so rare front-vowel forms aren’t drowned out.'],
  ['Markov principle (POS)', 'Approximate the full tag history with only the last 1–2 tags: P(tᵢ | t₁…tᵢ₋₁) ≈ P(tᵢ | tᵢ₋₁, tᵢ₋₂), paired with emission Q(wᵢ | tᵢ).'],
  ['Viterbi algorithm', 'Dynamic programming that finds the most probable POS tag sequence in O(n|T|²) time ("dragging a stick behind in the forest").'],
  ['Penn Treebank vs. UD', 'PTB uses ~45 English-specific tags mixing POS + morphology. Universal Dependencies uses 17 UPOS tags + separate morphological features.'],
  ['Brill tagger', 'Transformation-based learning: start from a baseline tagger and greedily learn contextual patch rules (OLD → NEW if condition).'],
]

const QUIZ4 = [
  {
    q: 'What edit distance does Damerau–Levenshtein assign to "teh" → "the"?',
    a: ['0', '1', '2', '3'],
    ok: 1,
    why: 'Damerau–Levenshtein counts an adjacent transposition ("eh" → "he") as 1 edit, whereas plain Levenshtein needs 2 (delete + insert).',
  },
  {
    q: 'Why does a plain dictionary spell checker fail on "I went two the shop"?',
    a: ['"two" is a real-word error — it is in the dictionary', 'Edit distance is too slow', 'UTF-8 encoding broke "two"', 'Hunspell only works on nouns'],
    ok: 0,
    why: '"two" is a valid English word, so dictionary lookup marks it ✓. You need context (an n-gram LM or neural model) to catch it.',
  },
  {
    q: 'In lab4.py, why did the noisy-channel model fail to fix "he runned fast" to "ran"?',
    a: ['KenLM assigned 0 to "ran"', 'Hunspell’s edit-distance suggestions for "runned" did not include irregular "ran"', 'PorterStemmer turned "runned" into "run"', 'The sentence was too short'],
    ok: 1,
    why: 'Hunspell only proposes candidates within a small edit distance ("ruined", "runner", "tuned"); "ran" is too far from "runned".',
  },
  {
    q: 'Which language type stacks clear, single-feature suffixes onto stems (e.g. ház + ak + ban)?',
    a: ['Analytic', 'Agglutinative', 'Fusional', 'Non-concatenative'],
    ok: 1,
    why: 'Agglutinative languages (Hungarian, Turkish, Finnish) build long words by chaining transparent morphemes.',
  },
  {
    q: 'What inductive bias does Morfessor use to segment words without labelled data?',
    a: ['Minimum Description Length (compression)', 'Subword frequency only (BPE)', 'Penn Treebank syntax trees', 'Keyboard proximity'],
    ok: 0,
    why: 'Morfessor minimises L(Lexicon) + L(Corpus | Lexicon), balancing a compact morpheme lexicon against compact corpus encoding.',
  },
  {
    q: 'What is the output of PorterStemmer on "studies" vs. spaCy’s lemmatiser?',
    a: ['Porter: "study", spaCy: "studi"', 'Porter: "studi", spaCy: "study"', 'Both output "study"', 'Both output "studies"'],
    ok: 1,
    why: 'PorterStemmer applies heuristic suffix rules producing "studi" (not a real word); spaCy’s lemmatiser returns the dictionary lemma "study".',
  },
  {
    q: 'Why does GeneralizedLemmaTransformation use Longest Common Substring (LCS) instead of just stripping suffixes?',
    a: ['To handle circumfixes (like legrosszabb → rossz) and stem-internal matches', 'To make the vocabulary larger', 'To avoid using UTF-8', 'To compute perplexity'],
    ok: 0,
    why: 'LCS finds the shared core anywhere in the word, allowing edits at BOTH the start (leg-) and end (-abb) plus casing.',
  },
  {
    q: 'Why does lab4.py balance suffix counts across ("ban", "ben") and ("hoz", "hez", "höz")?',
    a: ['To remove stop words', 'So over-represented back-vowel suffixes don’t drown out rarer front-vowel allomorphs', 'To convert Hungarian into English', 'To speed up Viterbi from O(n|T|²) to O(n)'],
    ok: 1,
    why: 'Back-vowel stems are much more frequent in the sample; equalising counts within harmony groups prevents the classifier from ignoring front-vowel suffixes.',
  },
  {
    q: 'What is the time complexity of the Viterbi algorithm for a sentence of length n and tagset T?',
    a: ['O(|T|ⁿ)', 'O(n · |T|²)', 'O(n² · |T|)', 'O(log n)'],
    ok: 1,
    why: 'At each of the n positions, Viterbi checks |T| current tags × |T| previous tags, giving O(n |T|²).',
  },
  {
    q: 'How does Universal Dependencies (UD) avoid tagset explosion in morphologically rich languages?',
    a: ['By using 17 UPOS tags and factoring inflectional features separately: P(POS) · P(features | POS)', 'By using 45 Penn Treebank tags', 'By dropping all verbs', 'By running BPE first'],
    ok: 0,
    why: 'Separating syntactic category (UPOS) from structured morphological features keeps the core tagset small and cross-lingual.',
  },
  {
    q: 'How does a Brill tagger improve on a baseline Unigram/Bigram tagger?',
    a: ['It trains a 5-gram neural LM', 'It greedily learns ordered contextual patch rules (OLD → NEW if condition)', 'It deletes unknown words', 'It uses Damerau–Levenshtein distance'],
    ok: 1,
    why: 'Brill’s transformation-based learning patches baseline mistakes using interpretable contextual rules like TO → IN if NEXT_TAG == AT.',
  },
  {
    q: 'In lab4.py, what does h_hu.add_with_affix("blalavaluta", "valuta") do?',
    a: ['Translates "blalavaluta" to English', 'Teaches Hunspell the new stem AND lets it inherit all inflectional affixes of "valuta"', 'Trains a Morfessor model', 'Runs Viterbi on the word'],
    ok: 1,
    why: 'add_with_affix() copies the affix flags from an existing dictionary word ("valuta"), instantly enabling inflections like blalavalutáitoknak.',
  },
]

export const QUIZ4_LENGTH = QUIZ4.length

export function Study4() {
  return (
    <Section id="study" num="07" emoji="🎯" title="Warm-up arena" tagline="Lock in Week 4: 14 flashcards, then a 12-question quiz.">
      <Flashcards cards={CARDS4} missionId="w4-flashcards" />
      <Quiz questions={QUIZ4} prefix="w4q" doneMission="w4-quiz-done" />
    </Section>
  )
}
