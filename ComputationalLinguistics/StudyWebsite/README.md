# Computational Linguistics Quest

Interactive React study website for **Computational Linguistics** (ELTE). Use the **W1 / W2 / W3** switch in the top bar to change weeks.
XP, levels and missions are shared across weeks and stored in `localStorage`.

```bash
npm install
npm run dev      # http://localhost:5173
npm run build    # production build in dist/
```

## Week 1 — Characters & Encodings Quest
Lecture 1 slides + `lab1.py`: history timeline, ASCII bit lab, codepage chaos, mojibake lab + detective game, escape workshop,
UTF-8/16/32 explorer, Unicode trap house, locale sorting, Python lab cheat-sheet, flashcards, quiz and a trophy room.

## Week 2 — Tokenisation & Regex Quest
Lecture 2 slides + `lab2.py` (code in `src/week2/`, logic in `src/lib/tok.js`):

- **Tokens** — whitespace-lies cards, live Zipf's-law plot (log–log / linear, paste your own corpus or generate a Zipfian one)
- **Regex lab** — Python-syntax playground (greedy/lazy, lookahead/lookbehind, named groups, backreferences) running in a Web Worker, plus a "guess the output" game
- **Catastrophic backtracking** — enumerate the exponential partitions of `^(a+)+$`, measure real timings with a time-out, red-flag detector
- **Lexer lab** — ordered pattern–action rule builder (enable / reorder rules to hit 8 tokenisation targets), simple regex tokenizers, NLTK comparison, sentence splitter
- **Subword tokenisation** — step-by-step BPE trainer & encoder (with byte fallback), WordPiece vs Unigram-LM lattice, algorithm cards, final showdown
- Python lab cheat-sheet, 16 flashcards, 12-question quiz and a trophy room

## Week 3 — N-grams & Language Models Quest
Lecture 3 slides + `lab3.py` + `corpus.arpa` (code in `src/week3/`, logic in `src/lib/ngram.js`, real ARPA excerpt in `src/lib/arpaData.js`):

- **N-grams** — slice any text into character/word n-grams, a counting game, and "the company a word keeps" (distributional neighbours)
- **Babble machine** — a Markov text generator (`ngram_text_generator()`), click any word to see the odds it was drawn from, n = 1…5 trade-off and the "parrot" effect
- **Probabilities** — chain rule → Markov principle → counts; find a zero-probability sentence and rescue it (add-one, Kneser–Ney), the San Francisco problem, real sparsity numbers
- **KenLM in practice** — real lines of `corpus.arpa`, a back-off walker that scores sentences like `kenlm.Model.score`, a perplexity scoreboard, autocomplete ("he went to" = "she went to")
- **Language ID** — character-trigram naive Bayes, mystery-language game and a lab for the nastiest cases (ambiguous words, code-switching, keyboard mash)
- **Collocations** — PMI vs. t-score vs. likelihood ratio on bigrams, and the "Mohamed Lee" problem
- **Stylometry** — style fingerprints (TTR, hapax, entropy, Yule's K…) and an "unmask the author" game with an honest caveat about tiny samples
- Python lab cheat-sheet, 16 flashcards, 12-question quiz and a trophy room
