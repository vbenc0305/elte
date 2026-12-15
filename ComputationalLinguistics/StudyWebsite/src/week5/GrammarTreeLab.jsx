import React, { useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'

const SENTENCES_UD = [
  {
    id: 'scientist',
    title: 'The young scientist published a new paper',
    lang: 'English · Simple SVO',
    tokens: [
      { id: 1, text: 'The', lemma: 'the', upos: 'DET', head: 3, deprel: 'det', feats: 'Definite=Def|PronType=Art', color: '#ffd23f' },
      { id: 2, text: 'young', lemma: 'young', upos: 'ADJ', head: 3, deprel: 'amod', feats: 'Degree=Pos', color: '#5cff9d' },
      { id: 3, text: 'scientist', lemma: 'scientist', upos: 'NOUN', head: 4, deprel: 'nsubj', feats: 'Number=Sing', color: '#36e2ff' },
      { id: 4, text: 'published', lemma: 'publish', upos: 'VERB', head: 0, deprel: 'root', feats: 'Mood=Ind|Tense=Past|VerbForm=Fin', color: '#ff6bd6' },
      { id: 5, text: 'a', lemma: 'a', upos: 'DET', head: 7, deprel: 'det', feats: 'Definite=Ind|PronType=Art', color: '#ffd23f' },
      { id: 6, text: 'new', lemma: 'new', upos: 'ADJ', head: 7, deprel: 'amod', feats: 'Degree=Pos', color: '#5cff9d' },
      { id: 7, text: 'paper', lemma: 'paper', upos: 'NOUN', head: 4, deprel: 'obj', feats: 'Number=Sing', color: '#36e2ff' },
    ],
    note: 'Root verb "published" governs subject "scientist" (nsubj) and direct object "paper" (obj).',
  },
  {
    id: 'goncz',
    title: 'Göncz Árpád Amerikában élő magyarokkal találkozott',
    lang: 'Hungarian · Participial relative clause',
    tokens: [
      { id: 1, text: 'Göncz', lemma: 'Göncz', upos: 'PROPN', head: 2, deprel: 'flat:name', feats: 'Case=Nom|Number=Sing', color: '#36e2ff' },
      { id: 2, text: 'Árpád', lemma: 'Árpád', upos: 'PROPN', head: 6, deprel: 'nsubj', feats: 'Case=Nom|Number=Sing', color: '#36e2ff' },
      { id: 3, text: 'Amerikában', lemma: 'Amerika', upos: 'PROPN', head: 4, deprel: 'obl', feats: 'Case=Ine|Number=Sing', color: '#ffd23f' },
      { id: 4, text: 'élő', lemma: 'él', upos: 'ADJ', head: 5, deprel: 'acl', feats: 'VerbForm=PartPres', color: '#5cff9d' },
      { id: 5, text: 'magyarokkal', lemma: 'magyar', upos: 'NOUN', head: 6, deprel: 'obl', feats: 'Case=Ins|Number=Plur', color: '#36e2ff' },
      { id: 6, text: 'találkozott', lemma: 'találkozik', upos: 'VERB', head: 0, deprel: 'root', feats: 'Definite=Ind|Mood=Ind|Number=Sing|Person=3|Tense=Past', color: '#ff6bd6' },
    ],
    note: '"Amerikában" is an oblique modifier of the participle "élő", which modifies "magyarokkal" (acl), which attaches to "találkozott".',
  },
  {
    id: 'grammar_book',
    title: 'She gave the new student from Germany a book about English grammar',
    lang: 'English · Ditransitive with PPs',
    tokens: [
      { id: 1, text: 'She', lemma: 'she', upos: 'PRON', head: 2, deprel: 'nsubj', feats: 'Case=Nom|Gender=Fem|Number=Sing', color: '#7c5cff' },
      { id: 2, text: 'gave', lemma: 'give', upos: 'VERB', head: 0, deprel: 'root', feats: 'Tense=Past|VerbForm=Fin', color: '#ff6bd6' },
      { id: 3, text: 'the', lemma: 'the', upos: 'DET', head: 5, deprel: 'det', feats: 'Definite=Def', color: '#ffd23f' },
      { id: 4, text: 'new', lemma: 'new', upos: 'ADJ', head: 5, deprel: 'amod', feats: 'Degree=Pos', color: '#5cff9d' },
      { id: 5, text: 'student', lemma: 'student', upos: 'NOUN', head: 2, deprel: 'iobj', feats: 'Number=Sing', color: '#36e2ff' },
      { id: 6, text: 'from', lemma: 'from', upos: 'ADP', head: 7, deprel: 'case', feats: '—', color: '#ffd23f' },
      { id: 7, text: 'Germany', lemma: 'Germany', upos: 'PROPN', head: 5, deprel: 'nmod', feats: 'Number=Sing', color: '#36e2ff' },
      { id: 8, text: 'a', lemma: 'a', upos: 'DET', head: 9, deprel: 'det', feats: 'Definite=Ind', color: '#ffd23f' },
      { id: 9, text: 'book', lemma: 'book', upos: 'NOUN', head: 2, deprel: 'obj', feats: 'Number=Sing', color: '#36e2ff' },
      { id: 10, text: 'about', lemma: 'about', upos: 'ADP', head: 12, deprel: 'case', feats: '—', color: '#ffd23f' },
      { id: 11, text: 'English', lemma: 'English', upos: 'ADJ', head: 12, deprel: 'amod', feats: 'Degree=Pos', color: '#5cff9d' },
      { id: 12, text: 'grammar', lemma: 'grammar', upos: 'NOUN', head: 9, deprel: 'nmod', feats: 'Number=Sing', color: '#36e2ff' },
    ],
    note: 'Two direct dependents of "gave": indirect object "student" (iobj) and direct object "book" (obj), each with nested PP modifiers (nmod).',
  },
]

// CYK Chart Demo
const CYK_WORDS = ['the', 'young', 'scientist', 'published', 'papers']
const CYK_RULES = [
  'S → NP VP',
  'NP → Det N | Adj N | Det Adj N | N',
  'VP → V NP | V',
  'Det → the',
  'Adj → young',
  'N → scientist | papers',
  'V → published',
]

const CYK_GRID = [
  // row 0 (length 1)
  [
    { span: [0, 1], words: 'the', tags: ['Det'] },
    { span: [1, 2], words: 'young', tags: ['Adj'] },
    { span: [2, 3], words: 'scientist', tags: ['N'] },
    { span: [3, 4], words: 'published', tags: ['V'] },
    { span: [4, 5], words: 'papers', tags: ['N', 'NP'] },
  ],
  // row 1 (length 2)
  [
    { span: [0, 2], words: 'the young', tags: [] },
    { span: [1, 3], words: 'young scientist', tags: ['NP'] },
    { span: [2, 4], words: 'scientist published', tags: [] },
    { span: [3, 5], words: 'published papers', tags: ['VP'] },
  ],
  // row 2 (length 3)
  [
    { span: [0, 3], words: 'the young scientist', tags: ['NP'] },
    { span: [1, 4], words: 'young scientist published', tags: [] },
    { span: [2, 5], words: 'scientist published papers', tags: [] },
  ],
  // row 3 (length 4)
  [
    { span: [0, 4], words: 'the young scientist published', tags: [] },
    { span: [1, 5], words: 'young scientist published papers', tags: ['S'] },
  ],
  // row 4 (length 5)
  [
    { span: [0, 5], words: 'the young scientist published papers', tags: ['S ★ (Goal)'] },
  ],
]

export function GrammarTreeLab() {
  const mission = useMission()
  const [duelMode, setDuelMode] = useState('both')
  const [sentIdx, setSentIdx] = useState(0)
  const [selectedWordId, setSelectedWordId] = useState(4) // default root
  const [cykStep, setCykStep] = useState(1)
  const [clickedWords, setClickedWords] = useState(() => new Set([4]))

  const curSent = SENTENCES_UD[sentIdx]
  const selWord = curSent.tokens.find((t) => t.id === selectedWordId) || curSent.tokens[0]

  const onWordClick = (t) => {
    setSelectedWordId(t.id)
    const next = new Set(clickedWords).add(t.id)
    setClickedWords(next)
    if (next.size >= curSent.tokens.length) {
      mission('w5-ud-inspect')
    }
  }

  const changeSent = (idx) => {
    setSentIdx(idx)
    const defRoot = SENTENCES_UD[idx].tokens.find((t) => t.head === 0)?.id || 1
    setSelectedWordId(defRoot)
    setClickedWords(new Set([defRoot]))
  }

  const selectDuel = (mode) => {
    setDuelMode(mode)
    mission('w5-tree-duel')
  }

  // Calculate SVG arc parameters for current sentence
  const n = curSent.tokens.length
  const svgWidth = Math.max(680, n * 110 + 40)
  const svgHeight = 220
  const tokenX = (id) => (id - 0.5) * (svgWidth / n)

  return (
    <Section
      id="tree"
      num="02"
      emoji="🌲"
      title="Constituency vs. Universal Dependencies"
      tagline="Phrase structure trees vs. word-to-word dependency graphs: representations, CYK charts, and CoNLL-U annotations."
    >
      <div className="card">
        <h3>The Great Duel: Constituents (CFG) vs. Dependencies (UD)</h3>
        <p className="muted">
          Linguists and engineers approach syntax from two competing philosophies:
          <b> Phrase Structure Grammars</b> (nested constituent brackets) vs. <b>Dependency Grammars</b> (binary directed arcs between words).
        </p>

        <div className="btn-row">
          <button
            className={`btn small toggle ${duelMode === 'both' ? 'on' : ''}`}
            onClick={() => selectDuel('both')}
          >
            ⚖️ Side-by-Side Comparison
          </button>
          <button
            className={`btn small toggle ${duelMode === 'const' ? 'on' : ''}`}
            onClick={() => selectDuel('const')}
          >
            🌳 Constituency (Penn Treebank / CFG)
          </button>
          <button
            className={`btn small toggle ${duelMode === 'dep' ? 'on' : ''}`}
            onClick={() => selectDuel('dep')}
          >
            🌲 Dependency (Universal Dependencies)
          </button>
        </div>

        <div className="grid-2" style={{ marginTop: 14 }}>
          {(duelMode === 'both' || duelMode === 'const') && (
            <div className="card flat" style={{ borderLeft: '4px solid var(--violet)' }}>
              <h4>🌳 Constituency (Phrase Structure)</h4>
              <p className="small-note"><b>Premise:</b> Sentences are composed of nested phrase blocks (NP, VP, PP).</p>
              <pre className="code" style={{ fontSize: '0.8rem', padding: 8 }}>
{`       [S]
     ┌──┴──┐
   [NP]   [VP]
  ┌──┴──┐ ┌─┴─┐
DET    N  V  [NP]
 │     │  │   │
The  cat sat mat`}
              </pre>
              <ul className="plain" style={{ fontSize: '0.85rem' }}>
                <li><b>Pros:</b> Directly models phrase chunks; maps cleanly to formal language theory (Chomsky CFG).</li>
                <li><b>Cons:</b> Assumes contiguous phrases — suffers catastrophic combinatorial explosion on free word order (Hungarian, German).</li>
                <li><b>Standard:</b> Penn Treebank (PTB), Berkeley Neural Parser (Benepar).</li>
              </ul>
            </div>
          )}

          {(duelMode === 'both' || duelMode === 'dep') && (
            <div className="card flat" style={{ borderLeft: '4px solid var(--cyan)' }}>
              <h4>🌲 Dependency Grammar (Universal Dependencies)</h4>
              <p className="small-note"><b>Premise:</b> Syntax consists of binary directed relations between actual words.</p>
              <pre className="code" style={{ fontSize: '0.8rem', padding: 8 }}>
{`        ROOT
         │ root
       [sat] (VERB)
     ┌───┴───┐
nsubj│       │obl
   [cat]   [mat]
     │det    │case
   [The]    [on]`}
              </pre>
              <ul className="plain" style={{ fontSize: '0.85rem' }}>
                <li><b>Pros:</b> Independent of word order; fits agglutinative &amp; free-word-order languages naturally; concise CoNLL-U format.</li>
                <li><b>Cons:</b> Non-projective crossing arcs require graph-based or enhanced transition algorithms.</li>
                <li><b>Standard:</b> Universal Dependencies (UD), Stanza, spaCy.</li>
              </ul>
            </div>
          )}
        </div>
      </div>

      <div className="card">
        <h3>Interactive Universal Dependencies (UD) Arc Visualizer</h3>
        <p className="muted">
          Explore real dependency parses. Click any word below to inspect its incoming head arc, outgoing dependent relations, and CoNLL-U features!
        </p>

        <div className="btn-row">
          {SENTENCES_UD.map((s, i) => (
            <button
              key={s.id}
              className={`btn small toggle ${sentIdx === i ? 'on' : ''}`}
              onClick={() => changeSent(i)}
            >
              “{s.title.length > 28 ? s.title.slice(0, 26) + '…' : s.title}”
            </button>
          ))}
        </div>

        <div className="ud-arc-box" style={{ marginTop: 14 }}>
          <div className="svg-container" style={{ overflowX: 'auto' }}>
            <svg width={svgWidth} height={svgHeight} className="dep-svg">
              <defs>
                <marker
                  id="arrow-cyan"
                  viewBox="0 0 10 10"
                  refX="6"
                  refY="5"
                  markerWidth="6"
                  markerHeight="6"
                  orient="auto-start-reverse"
                >
                  <path d="M 0 1 L 10 5 L 0 9 z" fill="#36e2ff" />
                </marker>
                <marker
                  id="arrow-pink"
                  viewBox="0 0 10 10"
                  refX="6"
                  refY="5"
                  markerWidth="6"
                  markerHeight="6"
                  orient="auto-start-reverse"
                >
                  <path d="M 0 1 L 10 5 L 0 9 z" fill="#ff6bd6" />
                </marker>
                <marker
                  id="arrow-default"
                  viewBox="0 0 10 10"
                  refX="6"
                  refY="5"
                  markerWidth="5"
                  markerHeight="5"
                  orient="auto-start-reverse"
                >
                  <path d="M 0 1 L 10 5 L 0 9 z" fill="#a4a8cc" />
                </marker>
              </defs>

              {/* Dependency Arcs */}
              {curSent.tokens.map((tok) => {
                if (tok.head === 0) {
                  // Root arc
                  const x = tokenX(tok.id)
                  const isSel = tok.id === selectedWordId
                  return (
                    <g key={`arc-${tok.id}`} className={`dep-arc-group ${isSel ? 'highlight' : ''}`}>
                      <line
                        x1={x}
                        y1={24}
                        x2={x}
                        y2={150}
                        stroke={isSel ? '#ff6bd6' : '#a4a8cc'}
                        strokeWidth={isSel ? 2.5 : 1.5}
                        strokeDasharray="4 3"
                        markerEnd={`url(#${isSel ? 'arrow-pink' : 'arrow-default'})`}
                      />
                      <text x={x} y={16} fill={isSel ? '#ff6bd6' : '#a4a8cc'} fontSize="11" textAnchor="middle" fontWeight="bold">
                        ★ ROOT
                      </text>
                    </g>
                  )
                }

                const headTok = curSent.tokens.find((t) => t.id === tok.head)
                if (!headTok) return null

                const x1 = tokenX(headTok.id)
                const x2 = tokenX(tok.id)
                const yBase = 150
                const dist = Math.abs(tok.id - tok.head)
                const arcHeight = Math.min(115, 30 + dist * 22)
                const midX = (x1 + x2) / 2
                const midY = yBase - arcHeight

                const isHeadOfSel = headTok.id === selectedWordId
                const isDepOfSel = tok.id === selectedWordId
                const isHighlighted = isHeadOfSel || isDepOfSel

                // Cubic Bézier curve
                const d = `M ${x1} ${yBase - 10} C ${x1} ${midY} ${x2} ${midY} ${x2} ${yBase - 10}`

                return (
                  <g key={`arc-${tok.id}`} className={`dep-arc-group ${isHighlighted ? 'highlight' : ''}`}>
                    <path
                      d={d}
                      fill="none"
                      stroke={isDepOfSel ? '#36e2ff' : isHeadOfSel ? '#ffd23f' : 'rgba(255,255,255,0.22)'}
                      strokeWidth={isHighlighted ? 2.5 : 1.4}
                      markerEnd={`url(#${isDepOfSel ? 'arrow-cyan' : 'arrow-default'})`}
                    />
                    <rect
                      x={midX - 28}
                      y={midY - 10}
                      width={56}
                      height={18}
                      rx="4"
                      fill="#12122a"
                      stroke={isHighlighted ? '#36e2ff' : 'rgba(255,255,255,0.1)'}
                    />
                    <text
                      x={midX}
                      y={midY + 3}
                      fill={isHighlighted ? '#36e2ff' : '#a4a8cc'}
                      fontSize="10"
                      textAnchor="middle"
                      fontFamily="var(--mono)"
                      fontWeight="bold"
                    >
                      {tok.deprel}
                    </text>
                  </g>
                )
              })}

              {/* Tokens row in SVG */}
              {curSent.tokens.map((tok) => {
                const x = tokenX(tok.id)
                const isSel = tok.id === selectedWordId
                return (
                  <g
                    key={`tok-${tok.id}`}
                    className="dep-svg-token"
                    style={{ cursor: 'pointer' }}
                    onClick={() => onWordClick(tok)}
                  >
                    <rect
                      x={x - 45}
                      y={155}
                      width={90}
                      height={50}
                      rx="10"
                      fill={isSel ? 'rgba(54, 226, 255, 0.22)' : 'rgba(255, 255, 255, 0.05)'}
                      stroke={isSel ? '#36e2ff' : 'rgba(255, 255, 255, 0.12)'}
                      strokeWidth={isSel ? 2 : 1}
                    />
                    <text x={x} y={175} fill="#fff" fontSize="13" textAnchor="middle" fontWeight="bold">
                      {tok.text}
                    </text>
                    <text x={x} y={193} fill="#a4a8cc" fontSize="10" textAnchor="middle" fontFamily="var(--mono)">
                      #{tok.id} · {tok.upos}
                    </text>
                  </g>
                )
              })}
            </svg>
          </div>

          {/* Word Inspector Card */}
          <div className="conllu-inspector" style={{ marginTop: 14 }}>
            <h4>CoNLL-U Node Inspector: Word #{selWord.id} ("{selWord.text}")</h4>
            <div className="table-wrap">
              <table className="mini-table conllu-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>FORM</th>
                    <th>LEMMA</th>
                    <th>UPOS</th>
                    <th>HEAD</th>
                    <th>DEPREL</th>
                    <th>FEATS</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td><code>{selWord.id}</code></td>
                    <td><b>{selWord.text}</b></td>
                    <td><code>{selWord.lemma}</code></td>
                    <td><span className="badge" style={{ background: 'var(--violet)' }}>{selWord.upos}</span></td>
                    <td>
                      <code>
                        {selWord.head === 0 ? '0 (ROOT)' : `#${selWord.head} (${curSent.tokens.find((t) => t.id === selWord.head)?.text})`}
                      </code>
                    </td>
                    <td><span className="badge" style={{ background: 'var(--cyan)', color: '#0b0b1a' }}>{selWord.deprel}</span></td>
                    <td><small className="muted">{selWord.feats}</small></td>
                  </tr>
                </tbody>
              </table>
            </div>

            <div className="inspector-relations" style={{ marginTop: 10 }}>
              <span>
                <b>Incoming Head:</b> {selWord.head === 0 ? '★ Sentence ROOT' : `Word #${selWord.head} ("${curSent.tokens.find((t) => t.id === selWord.head)?.text}") via ${selWord.deprel}`}
              </span>
              <br />
              <span>
                <b>Outgoing Dependents:</b>{' '}
                {curSent.tokens.filter((t) => t.head === selWord.id).length === 0
                  ? 'None (Leaf token)'
                  : curSent.tokens
                      .filter((t) => t.head === selWord.id)
                      .map((d) => `#${d.id} "${d.text}" (${d.deprel})`)
                      .join(', ')}
              </span>
            </div>
          </div>
        </div>

        <p className="mission-hint">
          🎯 Mission: Click all {curSent.tokens.length} words in the sentence to complete the CoNLL-U inspection (+15 XP).
          ({clickedWords.size}/{curSent.tokens.length} inspected)
        </p>
      </div>

      <div className="card">
        <h3>CYK Chart Parsing (Cocke–Younger–Kasami)</h3>
        <p className="muted">
          CYK is the classic <code>O(n³ |G|)</code> dynamic programming algorithm for Context-Free Grammars in <b>Chomsky Normal Form (CNF)</b>.
          It builds triangular charts by combining smaller constituent spans into larger ones!
        </p>

        <div className="btn-row">
          <button className="btn small" onClick={() => setCykStep(1)}>↺ Span length 1</button>
          <button
            className="btn primary small"
            onClick={() => setCykStep(Math.min(5, cykStep + 1))}
            disabled={cykStep >= 5}
          >
            Expand Span Length → ({cykStep}/5)
          </button>
          <button className="btn small" onClick={() => setCykStep(5)}>⚡ Fill Complete Chart</button>
        </div>

        <div className="cyk-chart-wrap" style={{ marginTop: 14 }}>
          <div className="table-wrap">
            <table className="dp-table cyk-table">
              <thead>
                <tr>
                  <th>Span Length</th>
                  {CYK_WORDS.map((w, i) => (
                    <th key={i}>{w} [w{i}]</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {CYK_GRID.map((row, rowIdx) => {
                  const spanLen = rowIdx + 1
                  const isVisible = spanLen <= cykStep
                  return (
                    <tr key={rowIdx} className={!isVisible ? 'dim-col' : ''}>
                      <th>Length {spanLen}</th>
                      {CYK_WORDS.map((_, colIdx) => {
                        const cell = row[colIdx]
                        if (!cell) return <td key={colIdx} className="empty-cell">—</td>
                        const hasTag = cell.tags.length > 0
                        return (
                          <td key={colIdx} className={hasTag && isVisible ? 'on-path' : ''}>
                            {isVisible ? (
                              hasTag ? (
                                <b>{cell.tags.join(', ')}</b>
                              ) : (
                                <span className="muted">∅</span>
                              )
                            ) : (
                              '·'
                            )}
                          </td>
                        )
                      })}
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
          <p className="small-note muted" style={{ marginTop: 8 }}>
            CNF Grammar rules used: <code>{CYK_RULES.join(' · ')}</code>. CYK guarantees finding the optimal parse without infinite recursion loops.
          </p>
        </div>
      </div>

      <Callout kind="fun" title="Why Universal Dependencies Won the NLP World">
        In 2014, computational linguists realized that writing a new custom grammar for every language is a dead end.
        <b> Universal Dependencies (UD)</b> created a single cross-lingual taxonomy of 17 UPOS tags and ~37 syntactic relations
        that now covers over <b>150+ languages</b> and 250+ treebanks!
      </Callout>
    </Section>
  )
}
