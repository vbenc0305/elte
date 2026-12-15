import React, { useState } from 'react'
import { Section, CopyChip } from '../ui.jsx'
import { Flashcards, Quiz } from '../sections/Study.jsx'

/* ------------------------------------------------------------------ python lab cheat-sheet */
const SNIPPETS = [
  {
    id: 'greedy', emoji: '🐘', title: 'Greedy vs. lazy',
    code: `text = "<b>Hello</b><b>World</b>"
re.findall(r"<b>.*</b>", text)    # greedy
re.findall(r"<b>.*?</b>", text)   # lazy`,
    result: "['<b>Hello</b><b>World</b>']\n['<b>Hello</b>', '<b>World</b>']",
    tip: 'Challenge: negate strings instead of single characters to skip a substring (e.g. character references).',
  },
  {
    id: 'ahead', emoji: '👀', title: 'Lookahead',
    code: `text2 = "100 USD 200 EUR 300 USD"
re.findall(r"\\d+(?= USD)", text2)      # positive
re.findall(r"\\d+(?! USD)", text2)      # negative — can you guess?
re.findall(r"cat(?!alog)", "cat catalog car")`,
    result: "['100', '300']\n['10', '200', '30']\n['cat']",
    tip: 'The negative lookahead lets \\d+ back off to "10". A linguistic use: stems that must not be followed by a suffix.',
  },
  {
    id: 'behind', emoji: '🔙', title: 'Lookbehind',
    code: `text4 = "Price: $100, €250, $50"
re.findall(r"(?<=\\$)\\d+", text4)     # positive
re.findall(r"(?<!\\$)\\d+", text4)     # negative`,
    result: "['100', '50']\n['00', '250', '0']",
    tip: 'Lookbehind is zero-width, too: the $ is not consumed. The negative version is as sneaky as the negative lookahead.',
  },
  {
    id: 'named', emoji: '🏷️', title: 'Named groups & backreferences',
    code: `pattern = r"(?P<word>\\w+)\\s+(?P=word)"
m = re.search(pattern, "hello hello")
m.group()          # 'hello hello'
m.group("word")    # 'hello'

pattern = r"(?P<quote>['\\"])(?P<word>\\w+)(?P=quote)"
re.search(pattern, "'hello'").group("word")`,
    result: "hello hello\nhello\nhello",
    tip: '(?P<name>…) defines, (?P=name) refers back. The twin language ww is not regular — backreferences exceed finite automata.',
  },
  {
    id: 'sed', emoji: '🪄', title: 'sed-style arbitrary delimiter',
    code: `pattern = r"s(?P<delim>[^A-Za-z0-9\\s])(?P<old>.*?)(?P=delim)(?P<new>.*?)(?P=delim)"
for t in ["s/foo/bar/", "s'foo'bar'", "s#foo#bar#"]:
    print(t, re.fullmatch(pattern, t).groupdict())`,
    result: "s/foo/bar/ {'delim': '/', 'old': 'foo', 'new': 'bar'}\ns'foo'bar' {'delim': \"'\", 'old': 'foo', 'new': 'bar'}\ns#foo#bar# {'delim': '#', 'old': 'foo', 'new': 'bar'}",
    tip: 'Cheat sheet: (?P<name>…) define · (?P=name) backreference · (?=…) (?!…) lookahead · (?<=…) (?<!…) lookbehind.',
  },
  {
    id: 'bt', emoji: '💥', title: 'Catastrophic backtracking',
    code: `pattern = r"^(a+)+$"
for n in (10, 15, 20, 22, 24, 26):
    helper_timed_match("nested quantifiers", pattern, "a" * n + "X")
# red flags: (a+)+  (.*)+  (.*a)+  (a|aa)+  (.+)*
# sneaky:    ^(.*a){10}$     backreference:  ^(.*)\\1$  (quadratic)`,
    result: 'Time roughly doubles with every extra "a" — see the real timings above (your machine will differ).',
    tip: 'Note: (?=(.*a)){10} repeats a lookahead at the same position and does NOT show the same exponential behaviour in CPython.',
  },
  {
    id: 'basic', emoji: '🔪', title: 'Simple regex tokenizer',
    code: `def tokenize_basic(text):
    word_re = r"\\w+"
    punctuation_re = r"[^\\w\\s]"
    return re.findall(f"{word_re}|{punctuation_re}", text)

tokenize_basic("Hello, world!")
tokenize_basic("I can't believe it's not butter!")`,
    result: "['Hello', ',', 'world', '!']\n['I', 'can', \"'\", 't', 'believe', 'it', \"'\", 's', 'not', 'butter', '!']",
    tip: 'Known problems: contractions, emoji, URLs, abbreviations… an uphill battle.',
  },
  {
    id: 'cascade', emoji: '🪜', title: 'Cascade of ordered rules',
    code: `patterns = [r"https?://\\S+",        # URLs first: longest / most specific
            r"\\d+\\.\\d+|\\d+",        # numbers
            r"\\w+'\\w+",             # contractions
            r"[A-Z]\\.(?:[A-Z]\\.)+", # abbreviations
            r"\\w+",                 # words
            r"[^\\w\\s]"]             # punctuation
master = re.compile("|".join(patterns))
master.findall("Dr. Smith bought 3.14kg of apples from www.shop.com 🍎!")`,
    result: "['Dr', '.', 'Smith', 'bought', '3.14', 'kg', 'of', 'apples', 'from', 'www', '.', 'shop', '.', 'com', '🍎', '!']",
    tip: 'Errors: “Dr.” split, “3.14kg” split, the domain broken up, the emoji treated as punctuation. Fix with more rules — and mind their order (see the Lexer builder).',
  },
  {
    id: 'action', emoji: '🎬', title: 'Pattern–action lexer',
    code: `patterns_named = {"URL": (r"https?://\\S+", handle_url),
                  "NUMBER": (r"\\d+\\.\\d+|\\d+", handle_number),
                  ...}
master = re.compile("|".join(f"(?P<{name}>{pattern})" for name, (pattern, _) in patterns_named.items()))
for match in master.finditer(text):
    kind = match.lastgroup          # which named group fired?
    tokens.append(patterns_named[kind][1](match.group()))`,
    result: "[('WORD', 'visit'), ('URL', 'https://test.com'), ('WORD', 'at'), ('NUM', 3.14), ('WORD', 'pm'), ('PUNCT', '!')]",
    tip: 'match.lastgroup tells which named alternative matched. Flex/AWK/Quex work like this and generate optimised C.',
  },
  {
    id: 'regexmod', emoji: '🧰', title: 'The regex module & \\p{…}',
    code: `import regex
regex.compile(r"\\p{Emoji}")             # NB: Emoji includes the digits 0-9, # and *
regex.compile(r"\\p{Extended_Pictographic}")   # what you usually mean`,
    result: 'Python’s built-in re has no \\p{…} classes — install the third-party “regex”.',
    tip: 'In the lab the emoji rule sits after \\w+, so digits never reach it. Order again!',
  },
  {
    id: 'nltk', emoji: '📚', title: 'NLTK tokenizers',
    code: `from nltk.tokenize import word_tokenize, wordpunct_tokenize, TreebankWordTokenizer, RegexpTokenizer, sent_tokenize
word_tokenize(s); wordpunct_tokenize(s); TreebankWordTokenizer().tokenize(s)
RegexpTokenizer(r"\\w+|\\$[\\d\\.]+|\\S+").tokenize("The price is $12.50!!!")
sent_tokenize("Dr. Smith went home. He arrived at 3.14 p.m. It was late.")`,
    result: "['The', 'price', 'is', '$12.50', '!!!']   ← RegexpTokenizer\n(other outputs depend on your NLTK / punkt_tab version)",
    tip: 'word_tokenize = Punkt + Treebank rules; wordpunct = pure regex; Treebank = linguistically informed. All hybrids of regex and learned abbreviations.',
  },
  {
    id: 'sp', emoji: '🌊', title: 'sentencePiece',
    code: `import sentencepiece as spm
spm.SentencePieceTrainer.train(input="text_english_prose.txt",
                               model_prefix="sp", vocab_size=200, model_type="bpe")
sp = spm.SentencePieceProcessor(model_file="sp.model")
sp.encode("Tokenization is powerful!", out_type=str)`,
    result: 'A list of ▁-prefixed subwords — the exact pieces depend on the training run (200 pieces only: expect many short ones).',
    tip: 'Train on 20 000 characters of Austen’s Emma (NLTK gutenberg). Try model_type="unigram" and compare!',
  },
]

export function PyLab2() {
  const [open, setOpen] = useState('ahead')
  return (
    <Section id="lab" num="06" emoji="🐍" title="Python lab cheat-sheet" tagline="The practical consequences from lab2.py — with outputs.">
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
const CARDS2 = [
  ['Token', 'The unit a text is cut into for downstream processing: a word, number, punctuation mark, URL… or a subword.'],
  ['Zipf’s law', 'Word frequency ∝ 1/rank: a scale-free power law with a long tail of rare words. Needs resampling for stochastic models.'],
  ['Corpus', 'A collection of texts that were actually said or written.'],
  ['Regular language', 'Closed under concatenation, alternation and Kleene star (and intersection / complement). Expressed by FSAs and regexes. The twin language ww is not regular.'],
  ['Greedy vs. lazy', 'Greedy quantifiers take as much as possible (<.*>), lazy ones as little as possible (<.*?>).'],
  ['Lookaround', '(?=…) (?!…) look ahead, (?<=…) (?<!…) look behind: zero-width assertions that can be referenced.'],
  ['Capturing group', '(…) stores its match. If you do not need the value, use a non-capturing group (?:…).'],
  ['Backreference', '\\1 or (?P=name) re-matches the same text as an earlier group — beyond regular languages.'],
  ['Catastrophic backtracking', 'Exponential running time on failure, e.g. ^(a+)+$ on aaaa…X. Red flags: nested or overlapping quantifiers.'],
  ['Lexer', 'A lexical analyser: ordered pattern–action rules that turn text into typed tokens (AWK, (F)lex, Quex).'],
  ['Pre-tokenisation', 'Rule-based splitting (e.g. punctuation) before a subword tokeniser runs.'],
  ['OOV', 'Out-of-vocabulary word: not in the vocabulary. Subwords and byte fallback make it (almost) disappear.'],
  ['BPE', 'Byte Pair Encoding: repeatedly merge the most frequent pair into a new symbol until the vocabulary is small enough.'],
  ['WordPiece', 'Merges chosen by statistical fit (association measure). Encodes with greedy longest-match from the left; no match → UNK.'],
  ['Unigram LM', 'Start big, prune the vocabulary by probability, encode by finding the best path in the segmentation lattice (SentencePiece).'],
  ['sentencePiece', 'Treats text as a stream (no pre-tokenisation), BPE or Unigram based. Intentionally separates tokenisation from language modelling.'],
]

const QUIZ2 = [
  { q: 'Which law says a word’s frequency is roughly proportional to 1/rank?', o: ['Heaps’ law', 'Zipf’s law', 'Moore’s law', 'Bayes’ rule'], a: 1, why: 'A scale-free power law: a few very frequent words, a long tail of rare ones.' },
  { q: 'What does re.findall(r"<b>.*</b>", "<b>Hello</b><b>World</b>") return?', o: ["['<b>Hello</b>', '<b>World</b>']", "['<b>Hello</b><b>World</b>']", "['Hello', 'World']", '[]'], a: 1, why: 'Greedy .* runs to the end and backs off to the last </b>.' },
  { q: 'How do you make a quantifier lazy?', o: ['Add ? after it', 'Add + after it', 'Wrap it in (?:…)', 'Use ^ and $'], a: 0, why: '.*? matches as little as possible.' },
  { q: 'Which pattern is the textbook example of catastrophic backtracking?', o: ['^\\d{3}-\\d{4}$', '<[^>]*>', '^(a+)+$', '(?:ab)+'], a: 2, why: 'Nested quantifiers: on aaaa…X the engine tries exponentially many partitions.' },
  { q: 'Why is the “twin language” ww (a word followed by itself) interesting?', o: ['It is regular', 'It needs backreferences — it is not a regular language', 'It is context-sensitive only in Python', 'It cannot be matched at all'], a: 1, why: 'Backreferences go beyond finite-state automata.' },
  { q: 'What does (?<!\\$)\\d+ do on "$100"?', o: ['Matches nothing', 'Matches 100', 'Matches 00', 'Raises an error'], a: 2, why: 'The match can start one digit later, where the preceding character is not $.' },
  { q: 'In a lexer’s ordered rule list, which rules should come first?', o: ['The shortest ones', 'The most generic ones', 'The longest / most specific ones', 'The alphabetically first'], a: 2, why: 'Earlier matches override later ones, so URLs and numbers must come before the generic \\w+.' },
  { q: 'Why does \\w+ fail on Japanese text without spaces?', o: ['It glues the whole run of letters into one “word”', 'It crashes on Unicode', 'It only matches ASCII', 'It splits every character'], a: 0, why: 'No whitespace means no boundaries to split on — you need a statistical segmenter.' },
  { q: 'How does BPE training work?', o: ['Split at the most frequent character', 'Repeatedly merge the most frequent pair of symbols', 'Prune a huge vocabulary by probability', 'Look up words in a dictionary'], a: 1, why: 'The “reverse the task” idea: instead of segmenting, merge — like a compression algorithm.' },
  { q: 'How does WordPiece encode a word?', o: ['Viterbi over a lattice', 'Applying merges in order', 'Greedy longest match from the start; UNK if nothing fits', 'Random sampling'], a: 2, why: 'Still greedy — which splits rare and unknown words unnecessarily.' },
  { q: 'What is special about sentencePiece?', o: ['It needs a hand-written regex per language', 'It treats text as a stream without pre-tokenisation', 'It only works on English', 'It is rule-based'], a: 1, why: 'That is why it handles Chinese or Japanese without spaces.' },
  { q: 'Tokenisation is …', o: ['the same as language modelling', 'an intentionally context-free way to compress the corpus', 'only needed for English', 'obsolete since Unicode'], a: 1, why: 'Context is deliberately not considered; its role is efficient compression of the vocabulary for downstream processing.' },
]

export const QUIZ2_LENGTH = QUIZ2.length

export function Study2() {
  return (
    <Section id="study" num="07" emoji="🎯" title="Warm-up arena" tagline="Lock in the knowledge: flashcards first, then a 12-question quiz.">
      <Flashcards cards={CARDS2} missionId="w2-flashcards" />
      <Quiz items={QUIZ2} prefix="w2q" missionId="w2-quiz-done" />
    </Section>
  )
}
