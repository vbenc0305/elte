import React, { useState } from 'react'
import { Section, CopyChip } from '../ui.jsx'
import { Flashcards, Quiz } from '../sections/Study.jsx'

/* ------------------------------------------------------------------ python lab cheat-sheet */
const SNIPPETS = [
  {
    id: 'gen', emoji: '🎰', title: 'N-gram text generator (Brown corpus)',
    code: `model = defaultdict(Counter)
for ngram in zip(*(islice(it, i, None) for i, it in enumerate(tee(inp_data, n)))):
    model[ngram[:-1]][ngram[-1]] += 1      # context (n-1 words) -> Counter of next words

out = list(context)                         # e.g. ("This", "is")
for _ in range(100):
    if (counter := model.get(context)) is not None:
        word = random.choices(list(counter.keys()), weights=list(counter.values()))[0]
        out.append(word)
        context = (*context[1:], word)      # sliding context window`,
    result: 'A 100-word babble that is locally fluent and globally meaningless. Set five_gram = True and it starts to copy Brown verbatim.',
    tip: 'tee + islice is the classic trick for sliding windows. The dict of Counters IS the model: counts, not weights.',
  },
  {
    id: 'lmplz', emoji: '🏗️', title: 'Build a KenLM model',
    code: `# 1. save the corpus, one lower-cased sentence per line
for sent in brown.sents():
    print(" ".join(w.lower() for w in sent), file=fh)

# 2. build a 3-gram ARPA file (command line, or via Docker)
lmplz -o 3 < corpus.txt > corpus.arpa
docker run --rm -it -v $(pwd):/data dlazesz/kenlm bash -c "lmplz -o 3 < /data/corpus.txt > /data/corpus.arpa"`,
    result: '\\data\\\nngram 1=49818\nngram 2=434952\nngram 3=864381',
    tip: 'lmplz uses modified Kneser–Ney smoothing with interpolation. The ARPA file stores log10 probabilities and back-off weights.',
  },
  {
    id: 'score', emoji: '📏', title: 'Score sentences',
    code: `kenlm_model = kenlm.Model("corpus.arpa")

def print_score(model, text):
    prob = model.score(text, bos=True, eos=False)      # log10 P(text)
    print(f"{prob:10.3f}  {10 ** prob:12.6g}  {10 ** (-prob / len(text.split())):12.3f}  {text}")

print_score(kenlm_model, "to be or not to be")
print_score(kenlm_model, "dfg df gas sf sdffh ghjgj")   # gibberish -> <unk>`,
    result: 'log10 prob · probability · perplexity · text. Gibberish gets a hugely negative score; the real Brown sentences score far better.',
    tip: 'Perplexity = 10^(−log10 P / N): the “effective branching factor” per word. Lower is better — and comparable across lengths, unlike raw probability.',
  },
  {
    id: 'auto', emoji: '⌨️', title: 'Autocomplete & generation',
    code: `def autocomplete(model, text, candidate_words):
    candidates = [(w, model.score(f"{text} {w}", bos=True, eos=False)) for w in candidate_words]
    candidates.sort(key=lambda x: x[1], reverse=True)       # higher log prob = more likely
    probs = [10 ** s for _, s in candidates]
    total = sum(probs)
    return [(w, s, p / total) for (w, s), p in zip(candidates, probs)]

autocomplete(kenlm_model, "I would like some", ["coffee", "tea", "beer", "water", "sleep", "school", "work", "home"])`,
    result: 'Candidates ranked by log-probability, then renormalised among the candidates only (so they sum to 1).',
    tip: '“He went to” and “she went to” score identically: a trigram model only sees the last two words (“went to”). The generate_text helper just samples from the top_k.',
  },
  {
    id: 'colloc', emoji: '🧲', title: 'Collocations with NLTK',
    code: `finder = BigramCollocationFinder.from_words([w.lower() for w in brown.words()
                                             if w not in string.punctuation and w.isalpha()])
finder.nbest(BigramAssocMeasures.pmi, 10)               # biased to rare pairs (terms)
finder.nbest(BigramAssocMeasures.student_t, 10)         # biased to frequent pairs (syntax)
finder.nbest(BigramAssocMeasures.likelihood_ratio, 10)  # the balanced one

finder.apply_freq_filter(2)                             # keep bigrams seen >= 2 times
finder.apply_word_filter(lambda w: w in stop_words)     # drop stop words`,
    result: 'PMI: rare pairs such as “cottage cheese”. t-score / LLR: “of the”, “in the” — unless you filter.',
    tip: 'The “Mohamed Lee problem”: two very common words need not form a phrase. Where is the boundary of a phrase?',
  },
  {
    id: 'style', emoji: '🖋️', title: 'Stylometric features',
    code: `ttr = len(set(words)) / len(words)                       # type-token ratio
hapax = sum(1 for f in Counter(words).values() if f == 1) / len(words)
entropy = -sum((f/N) * math.log2(f/N) for f in Counter(words).values())

def yules_k(words):
    freqs = Counter(words); m1 = len(words); m2 = sum(f ** 2 for f in freqs.values())
    return 10000 * (m2 - m1) / (m1 ** 2)

function_word_ratio = sum(w in stop_words for w in words) / len(words)`,
    result: 'Compare Macbeth vs. Hamlet vs. Emma vs. Persuasion: features separate the authors but also vary with text length and genre.',
    tip: 'Also in the lab: sentence-length mean and standard deviation, plus POS-tag frequencies from pos_tag().',
  },
  {
    id: 'langid', emoji: '🌍', title: 'Language identification (py3langid)',
    code: `from py3langid.langid import LanguageIdentifier, MODEL_FILE
li = LanguageIdentifier.from_model_file(MODEL_FILE, norm_probs=True)

li.classify("Das ist ein deutscher Satz.")      # ('de', 1.0)
li.rank("Hola, how are you today?")             # all languages with scores
li.classify("😀😀😀😀")                           # garbage in, a language out`,
    result: "('de', 1.0)  — the interesting part is what happens with ambiguous words (“Radio”, “Taxi”), similar languages (es/pt/it), code-switching and proper names.",
    tip: 'langid is a character n-gram model with a linear classifier. It always answers — even for input that is not language. Same idea powers libmagic file-type detection.',
  },
]

export function PyLab3() {
  const [open, setOpen] = useState('score')
  return (
    <Section id="lab" num="08" emoji="🐍" title="Python lab cheat-sheet" tagline="The practical consequences from lab3.py — with outputs.">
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

/* ------------------------------------------------------------------ flashcards & quiz */
const CARDS3 = [
  ['N-gram', 'A contiguous sequence of n items (words, characters, subwords…) from a text. 1 = unigram, 2 = bigram, 3 = trigram.'],
  ['Markov assumption', 'The next word depends only on the previous n−1 words: P(wᵢ | w₁…wᵢ₋₁) ≈ P(wᵢ | wᵢ₋ₙ₊₁…wᵢ₋₁).'],
  ['Chain rule', 'P(w₁…wₙ) = Π P(wᵢ | w₁…wᵢ₋₁): a sentence probability is the product of conditional word probabilities.'],
  ['MLE estimate', 'P(w | h) = c(h w) / c(h): relative frequency. Maximises the training likelihood — and gives 0 to everything unseen.'],
  ['Sparsity', 'The number of possible n-grams explodes with n (|V|ⁿ), so most are never observed. The gap between possible and seen grows fast.'],
  ['Add-k (Laplace) smoothing', 'Pretend every n-gram was seen k more times. Simple, but steals far too much mass from seen events.'],
  ['Back-off', 'If the trigram was never seen, use the bigram probability (times a back-off weight); if not that, the unigram.'],
  ['Interpolation', 'Always mix the trigram, bigram and unigram estimates with weights λ instead of falling back only on failure.'],
  ['Kneser–Ney smoothing', 'Discounts counts and backs off to a continuation probability: how many different contexts does a word follow? (“Francisco” follows one, “glasses” many.)'],
  ['Perplexity', 'The inverse probability normalised by length: PPL = P(w₁…wₙ)^(−1/n). The effective branching factor; lower is better.'],
  ['KenLM / ARPA', 'A fast n-gram LM toolkit. The ARPA file lists log10 probabilities and back-off weights per n-gram; lmplz builds it with modified Kneser–Ney.'],
  ['<unk>', 'The token for out-of-vocabulary words. It reserves a little probability for anything the model has never seen.'],
  ['Language identification', 'Classifying the language of a text, typically with character n-gram statistics. Weak on very short texts, similar languages and code-switching.'],
  ['Collocation', 'A word pair (or longer phrase) that co-occurs more than chance predicts. Measured by PMI, t-score, likelihood ratio…'],
  ['PMI vs. t-score', 'PMI favours rare, exclusive pairs; t-score favours frequent ones (rediscovers syntax); the likelihood ratio balances both.'],
  ['Stylometry', 'Authorship and style analysis from countable features: vocabulary richness, sentence length, function-word frequencies, Yule’s K, Burrows’ Delta.'],
]

const QUIZ3 = [
  { q: 'What does a trigram language model condition on?', o: ['The whole sentence so far', 'The previous two words', 'The previous three words', 'Only the next word'], a: 1, why: 'An n-gram model looks at n−1 words of history; for n=3 that is two words.' },
  { q: 'What is the maximum-likelihood estimate of P(sat | the cat)?', o: ['c(sat) / N', 'c(the cat sat) / c(the cat)', 'c(the cat sat) / N', 'c(cat sat) / c(sat)'], a: 1, why: 'Relative frequency: how often the trigram occurred divided by how often its context occurred.' },
  { q: 'Why does an unsmoothed n-gram model give probability 0 to many sentences?', o: ['Floating point underflow', 'One unseen n-gram zeroes the whole product', 'Because probabilities are negative', 'It ignores rare words'], a: 1, why: 'The sentence probability is a product, so a single zero factor wipes it out.' },
  { q: 'What happens to sparsity as n grows?', o: ['It shrinks', 'It stays the same', 'Most possible n-grams are never observed', 'Only unigrams become sparse'], a: 2, why: 'There are |V|ⁿ possible n-grams but only as many observed ones as the corpus has tokens.' },
  { q: 'Why does Kneser–Ney rank “glasses” above “Francisco” after “his”?', o: ['“glasses” is more frequent overall', 'It uses the number of distinct contexts a word follows', 'It always prefers longer words', 'It ignores the unigram level'], a: 1, why: '“Francisco” is frequent but nearly always follows “San”: its continuation count is tiny.' },
  { q: 'What does back-off do?', o: ['Deletes rare words', 'Uses a shorter context when the longer n-gram is unseen', 'Doubles all counts', 'Sorts the n-grams'], a: 1, why: 'Trigram missing → bigram × back-off weight → unigram.' },
  { q: 'In an ARPA file, the numbers next to an n-gram are …', o: ['counts and ranks', 'log10 probability and (optionally) a back-off weight', 'perplexity and entropy', 'word IDs'], a: 1, why: 'Format: log10 P, the n-gram, then the log10 back-off weight if it can be extended.' },
  { q: 'Why do “he went to” and “she went to” get identical scores from the 3-gram KenLM model?', o: ['KenLM ignores pronouns', 'Only the last two words of the context matter', 'Both sentences are unseen', 'Case is ignored'], a: 1, why: 'A trigram model’s history is two words: “went to”. The pronoun falls outside the window.' },
  { q: 'A model assigns perplexity 100 to a text. Roughly what does that mean?', o: ['100 % accuracy', 'It is as uncertain as picking uniformly among 100 words at each step', 'The text has 100 words', 'The model is perfect'], a: 1, why: 'Perplexity is the effective branching factor.' },
  { q: 'Which statement about language identification is TRUE?', o: ['It is perfect for one-word inputs', 'It works well on long monolingual text but is weak on short, mixed or similar-language input', 'It needs a dictionary of every word', 'It cannot output a language for nonsense'], a: 1, why: 'Character n-gram statistics need enough evidence; classifiers always answer, even for garbage.' },
  { q: 'Which association measure is biased towards LOW-frequency pairs?', o: ['t-score', 'Raw frequency', 'PMI', 'Perplexity'], a: 2, why: 'A pair seen once with two rare words has a huge PMI by chance.' },
  { q: 'What is the “Mohamed Lee” problem?', o: ['A tokenisation bug', 'Two very frequent words need not form a phrase', 'A name cannot be a bigram', 'PMI is undefined for names'], a: 1, why: 'High-frequency words create high-frequency bigrams by chance; a phrase boundary needs more than co-occurrence.' },
]

export const QUIZ3_LENGTH = QUIZ3.length

export function Study3() {
  return (
    <Section id="study" num="09" emoji="🎯" title="Warm-up arena" tagline="Lock in the knowledge: flashcards first, then a 12-question quiz.">
      <Flashcards cards={CARDS3} missionId="w3-flashcards" />
      <Quiz items={QUIZ3} prefix="w3q" missionId="w3-quiz-done" />
    </Section>
  )
}
