import React, { useState } from 'react'
import { Section, CopyChip } from '../ui.jsx'
import { Flashcards, Quiz } from '../sections/Study.jsx'

const SNIPPETS = [
  {
    id: 'stanza_dep',
    emoji: '🌲',
    title: 'Stanza Universal Dependencies Pipeline',
    code: `import stanza
import networkx as nx

# Initialize pipeline with depparse
nlp = stanza.Pipeline('hu', processors='tokenize,pos,lemma,depparse', verbose=False)
doc = nlp('Göncz Árpád Amerikában élő magyarokkal találkozott')
sent = doc.sentences[0]

print(f'{"ID":<4}{"FORM":<16}{"LEMMA":<16}{"UPOS":<8}{"HEAD":<6}{"DEP":<16}')
for word in sent.words:
    print(f'{word.id:<4}{word.text:<16}{word.lemma:<16}{word.upos:<8}{word.head:<6}{word.deprel:<16}')`,
    result: `ID  FORM            LEMMA           UPOS    HEAD  DEP             
1   Göncz           Göncz           PROPN   2     flat:name       
2   Árpád           Árpád           PROPN   6     nsubj           
3   Amerikában      Amerika         PROPN   4     obl             
4   élő             él              ADJ     5     acl             
5   magyarokkal     magyar          NOUN    6     obl             
6   találkozott     találkozik      VERB    0     root`,
    tip: 'Stanza returns CoNLL-U structured word objects where head is the integer ID of the parent token and 0 marks ROOT.',
  },
  {
    id: 'proj_check',
    emoji: '⚡',
    title: 'Projectivity Check Algorithm (from lab5.py)',
    code: `def is_projective(tokens):
    """If the descendant structure of any intermediate token extends beyond
    either endpoint of a dependency edge, the tree is non-projective.
    """
    heads = {token['id']: token['head'] for token in tokens}
    n = len(tokens)

    def descendants(node):
        result = {node}
        changed = True
        while changed:
            changed = False
            for child in range(1, n + 1):
                if heads.get(child) in result and child not in result:
                    result.add(child)
                    changed = True
        return result

    for dependent, head in heads.items():
        if head == 0:
            continue
        left, right = sorted((head, dependent))
        for middle in range(left + 1, right):
            if any(d < left or d > right for d in descendants(middle)):
                return False
    return True

# Non-projective Hungarian test:
tokens, _ = dependency_parse('János meg tudja írni a házit.', 'hu')
print('Projective:', is_projective(tokens))  # -> False`,
    result: `Projective: False  # "meg" (dep of "írni") crosses "tudja" (head of "írni")!`,
    tip: 'Free word order in Hungarian and German frequently produces non-projective trees, requiring graph-based or enhanced shift-reduce parsers.',
  },
  {
    id: 'shallow_chunk',
    emoji: '🥪',
    title: 'POS-based Shallow Parsing / Chunking',
    code: `def shallow_parse(tokens):
    """Identifies first-level constituent chunks (NP, VP, PP, O)."""
    chunks = []
    current = []
    current_type = None

    noun_tags = {'NOUN', 'PROPN', 'PRON', 'DET', 'ADJ', 'NUM'}
    verb_tags = {'VERB', 'AUX'}
    prep_tags = {'ADP'}

    def close_chunk():
        nonlocal current, current_type
        if current:
            chunks.append((current_type, current))
            current = []
            current_type = None

    for token in tokens:
        pos = token['upos']
        if pos in noun_tags:
            if current_type != 'NP':
                close_chunk()
                current_type = 'NP'
            current.append(token['text'])
        elif pos in verb_tags:
            if current_type != 'VP':
                close_chunk()
                current_type = 'VP'
            current.append(token['text'])
        elif pos in prep_tags:
            close_chunk()
            current_type = 'PP'
            current.append(token['text'])
        else:
            if current:
                current.append(token['text'])
            else:
                chunks.append(('O', [token['text']]))
    close_chunk()
    return chunks`,
    result: `[NP The young scientist]\n[VP published]\n[NP a new paper]`,
    tip: 'Chunking avoids the O(n³) combinatorial explosion of full parsing and runs in linear time with 96–98% accuracy.',
  },
  {
    id: 'benepar_cfg',
    emoji: '🌳',
    title: 'Constituency Parsing with Benepar & NLTK Tree',
    code: `import benepar
from nltk import Tree

# Download & load Berkeley Neural Parser
# benepar.download('benepar_en3')
parser = benepar.Parser('benepar_en3')

tree = parser.parse('I shot an elephant in my pajamas.')
tree_text = tree.pformat(margin=10**9)
print('Constituency Parse Tree:\\n', tree_text)

nltk_tree = Tree.fromstring(tree_text)
# nltk_tree.draw()  # Opens GUI tree visualizer`,
    result: `(S (NP (PRP I)) (VP (VBD shot) (NP (DT an) (NN elephant)) (PP (IN in) (NP (PRP$ my) (NNS pajamas)))) (. .))`,
    tip: 'Benepar uses self-attentive neural encoders to score all possible constituent spans, returning phrase trees in Penn Treebank format.',
  },
  {
    id: 'ner_stanza',
    emoji: '🕵️',
    title: 'Named Entity Recognition (NER) with Stanza',
    code: `nlp = stanza.Pipeline('hu', processors='tokenize,pos,lemma,ner', verbose=False)
doc = nlp('Orbán Viktor Budapesten találkozott az Európai Bizottság képviselőivel.')

for sent in doc.sentences:
    entities = {(ent.start_char, ent.end_char): ent.type for ent in doc.ents if ent.sent == sent}
    for token in sent.tokens:
        start, end = token.start_char, token.end_char
        tag = 'O'
        for (e_start, e_end), ent_type in entities.items():
            if e_start <= start and end <= e_end:
                tag = f'I-{ent_type}' if start > e_start else f'B-{ent_type}'
                break
        print(f'{token.text:<16} {tag}')`,
    result: `Orbán            B-PER\nViktor           I-PER\nBudapesten       B-LOC\ntalálkozott      O\naz               O\nEurópai          B-ORG\nBizottság        I-ORG\nképviselőivel    O`,
    tip: 'The BIO scheme disambiguates entity boundaries so adjacent entities (e.g. B-PER followed by B-PER) do not merge.',
  },
  {
    id: 'np_dep_extract',
    emoji: '🧬',
    title: 'Noun Phrase (NP) Extraction from Dependencies',
    code: `nlp = stanza.Pipeline('hu', processors='tokenize,pos,lemma,depparse', verbose=False)
doc = nlp('A nagy barna kutya a kertben megette a finom húsdarabot.')

deps = {'det', 'amod', 'nmod', 'nummod', 'compound'}

for s in doc.sentences:
    chunks = []
    for w in s.words:
        if w.upos in {'NOUN', 'PROPN', 'PRON'}:
            np_ids = {w.id}
            # Gather all modifiers attached to the noun head
            np_ids |= {x.id for x in s.words if x.head == w.id and x.deprel.split(':')[0] in deps}
            chunks.append(np_ids)
    
    tags = ['O'] * len(s.words)
    for ids in chunks:
        first = min(i for i, w in enumerate(s.words) if w.id in ids)
        for i, w in enumerate(s.words):
            if w.id in ids:
                tags[i] = 'B-NP' if i == first else 'I-NP'
    
    for w, tag in zip(s.words, tags):
        print(f'{w.text:<12} {tag}')`,
    result: `A            B-NP\nnagy         I-NP\nbarna        I-NP\nkutya        I-NP\na            B-NP\nkertben      I-NP\nmegette      O\na            B-NP\nfinom        I-NP\nhúsdarabot   I-NP`,
    tip: 'Dependency subtrees allow extracting exact phrase boundaries for downstream information retrieval and question answering without running a separate constituency parser.',
  },
]

export function PyLab5() {
  const [open, setOpen] = useState('stanza_dep')
  return (
    <Section id="lab" num="06" emoji="🐍" title="Python lab cheat-sheet" tagline="The practical syntax &amp; parsing pipeline from lab5.py — with outputs.">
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

const CARDS5 = [
  ['Constituency vs. Dependency', 'Constituency breaks sentences into nested phrase blocks (S, NP, VP). Dependency connects individual words via directed labeled relations (nsubj, obj, obl).'],
  ['Structural Ambiguity', 'When a single sentence can generate multiple valid syntax trees (e.g. PP attachment: "I saw the man with a telescope").'],
  ['Groucho Marx Pajamas Ambiguity', '"I shot an elephant in my pajamas": attaches PP to VP (speaker wore pajamas) vs. attaches PP to NP (elephant wore pajamas!).'],
  ['Garden-Path Sentence', 'A sentence that lures the incremental human parser into an early structural commitment that later crashes (e.g. "The old man the boat").'],
  ['Context-Free Grammar (CFG)', 'Generative rewriting rules S → NP VP. Invented by Noam Chomsky; fast for artificial/code languages but suffers combinatorial explosion on natural languages.'],
  ['Chomsky Normal Form (CNF)', 'CFG restricted to rules of form A → BC (two non-terminals) or A → a (one terminal). Required by chart parsers like CYK.'],
  ['CYK Algorithm', 'Cocke–Younger–Kasami: O(n³ |G|) dynamic programming chart parser that builds triangular span tables to find all valid CFG parses.'],
  ['Universal Dependencies (UD)', 'Cross-lingual standard defining 17 UPOS tags and ~37 directed syntactic relations across 150+ human languages.'],
  ['Projectivity', 'A tree is projective if no dependency arcs cross when drawn above the sentence. Equivalent to contiguous non-crossing phrase yield.'],
  ['Non-Projective Dependencies', 'Crossing dependency arcs caused by free word order or detached prefixes/coverbs (common in Hungarian, German, Czech, and Latin).'],
  ['Shift-Reduce Parsing', 'Transition-based parser operating with a Stack and Buffer using SHIFT, LEFT-ARC, and RIGHT-ARC in linear O(n) time.'],
  ['UAS vs. LAS', 'UAS (Unlabeled Attachment Score) = % correct head parents. LAS (Labeled Attachment Score) = % correct head parents AND correct dependency relation labels.'],
  ['Shallow Parsing (Chunking)', 'First-level non-overlapping phrase bracketing (NP, VP, PP) solved via fast linear sequence tagging (96–98% accuracy).'],
  ['BIO / IOB Tagging', 'B- (Begin), I- (Inside), O- (Outside): tagging scheme to mark multi-token entity or chunk spans.'],
]

const QUIZ5 = [
  {
    q: 'In Groucho Marx’s "I shot an elephant in my pajamas", which attachment gives the comedic punchline (the elephant wearing pajamas)?',
    o: [
      'Attaching "in my pajamas" to the VP ("shot")',
      'Attaching "in my pajamas" to the NP ("an elephant")',
      'Attaching "I" to "pajamas"',
      'Making "pajamas" the ROOT',
    ],
    a: 1,
    why: 'If the PP "in my pajamas" modifies the noun phrase "an elephant", the elephant is syntactically inside the pajamas!',
  },
  {
    q: 'Why does "The old man the boat" trigger a garden-path effect?',
    o: [
      'Because "boat" is an adjective',
      'The parser initially misinterprets "old" as adjective and "man" as noun subject, before realizing "man" is the transitive verb',
      'It contains a non-projective crossing arc',
      'It violates Chomsky Normal Form',
    ],
    a: 1,
    why: 'Incremental parsers eagerly group "The old man" as a subject NP. When "the boat" appears, they must backtrack to re-parse "The old" as plural noun and "man" as verb.',
  },
  {
    q: 'What is the primary advantage of Dependency parsing over Constituency parsing for Hungarian?',
    o: [
      'Hungarian has no verbs',
      'Dependency relations connect words regardless of free word order, avoiding the combinatorial explosion of nested phrases',
      'Dependency parsing only works in English',
      'It eliminates the need for POS tagging',
    ],
    a: 1,
    why: 'Constituency trees assume contiguous phrase blocks. Free word order in Hungarian scrambles phrases across the sentence, making word-level dependency relations far more robust.',
  },
  {
    q: 'What is the time complexity of the CYK chart parsing algorithm for sentence length n and grammar size |G|?',
    o: ['O(n)', 'O(n²)', 'O(n³ · |G|)', 'O(2ⁿ)'],
    a: 2,
    why: 'CYK checks all O(n²) spans, and for each span iterates over O(n) split points and all grammar rules, yielding O(n³ |G|).',
  },
  {
    q: 'In Hungarian: "János meg tudja írni a házit", why is the dependency structure non-projective?',
    o: [
      'The sentence is missing a subject',
      'The verbal prefix "meg" attaches to the infinitive "írni", but the root verb "tudja" intervenes, causing crossing arcs',
      'Stanza does not support Hungarian',
      'There are no nouns in the sentence',
    ],
    a: 1,
    why: 'The edge between "írni" (#4) and its prefix "meg" (#2) spans across "tudja" (#3), which is the head of "írni", creating a crossing dependency arc.',
  },
  {
    q: 'How many transitions does an Arc-Standard Shift-Reduce parser take to parse a sentence of n words?',
    o: ['Exactly 2n actions (O(n) time)', 'O(n³)', 'O(log n)', 'O(n!)'],
    a: 0,
    why: 'Each of the n words is shifted onto the stack exactly once (n shifts) and reduced via left/right arc exactly once (n reductions) → exactly 2n actions.',
  },
  {
    q: 'What is the difference between UAS (Unlabeled Attachment Score) and LAS (Labeled Attachment Score)?',
    o: [
      'UAS checks words; LAS checks characters',
      'UAS checks if the predicted head is correct; LAS requires BOTH head AND dependency relation label to be correct',
      'LAS ignores the ROOT token',
      'UAS is only for constituency trees',
    ],
    a: 1,
    why: 'LAS is strictly harder than UAS because it penalizes both head attachment mistakes and relation classification errors.',
  },
  {
    q: 'Why is shallow parsing (chunking) often preferred over full parsing for information retrieval?',
    o: [
      'Full parsing cannot find nouns',
      'Chunking runs in fast linear time (O(n)) with 96–98% accuracy and is robust to unedited noisy text',
      'Chunking uses non-projective graphs',
      'It eliminates stop words automatically',
    ],
    a: 1,
    why: 'Chunking brackets first-level phrases (NP, VP, PP) using sequential taggers, bypassing the combinatorial explosion and brittleness of full tree search.',
  },
  {
    q: 'In the BIO tagging scheme, why do we need the "B-" prefix instead of just "I-" and "O"?',
    o: [
      'To increase training loss',
      'To disambiguate boundaries between two adjacent entities of the same type (e.g. "John Mary" → B-PER I-PER vs B-PER B-PER)',
      'To encode uppercase letters',
      'To support UTF-8 encoding',
    ],
    a: 1,
    why: 'Without B-, adjacent entities like two consecutive names would blur into a single continuous entity span.',
  },
  {
    q: 'In Universal Dependencies, what is the special head index assigned to the root verb of a sentence?',
    o: ['-1', '0', '1', 'None'],
    a: 1,
    why: 'In CoNLL-U format, the root predicate has HEAD = 0 and DEPREL = "root".',
  },
  {
    q: 'Which parsing strategy avoids greedy local errors by scoring all n² possible edges globally and finding the Maximum Spanning Tree?',
    o: ['Arc-Standard Shift-Reduce', 'Biaffine Graph-Based Parsing', 'Greedy Top-Down Parsing', 'N-gram backoff'],
    a: 1,
    why: 'Graph-based parsers (e.g. Dozat & Manning Biaffine parser) evaluate all directed word pairs globally and use Chu–Liu–Edmonds / Eisner algorithms to extract the optimal tree.',
  },
  {
    q: 'In lab5.py, what is the purpose of the benepar package?',
    o: [
      'To compute Levenshtein distance',
      'To perform neural constituency parsing and produce phrase trees',
      'To train n-gram KenLM models',
      'To sort Hungarian words',
    ],
    a: 1,
    why: 'Berkeley Neural Parser (benepar) is a neural constituency parser integrated with spaCy and NLTK for phrase structure extraction.',
  },
]

export const QUIZ5_LENGTH = QUIZ5.length

export function Study5() {
  return (
    <Section id="study" num="07" emoji="🎯" title="Warm-up arena" tagline="Lock in Week 5: 14 flashcards, then a 12-question quiz.">
      <Flashcards cards={CARDS5} missionId="w5-flashcards" />
      <Quiz items={QUIZ5} prefix="w5q" missionId="w5-quiz-done" />
    </Section>
  )
}
