import React, { useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'

const PROJ_PRESETS = [
  {
    id: 'meg_tudja',
    title: 'János meg tudja írni a házit',
    lang: 'Hungarian · Verbal Prefix Detachment',
    tokens: [
      { id: 1, text: 'János', head: 3, deprel: 'nsubj', upos: 'PROPN' },
      { id: 2, text: 'meg', head: 4, deprel: 'compound:prt', upos: 'PART' },
      { id: 3, text: 'tudja', head: 0, deprel: 'root', upos: 'VERB' },
      { id: 4, text: 'írni', head: 3, deprel: 'xcomp', upos: 'VERB' },
      { id: 5, text: 'a', head: 6, deprel: 'det', upos: 'DET' },
      { id: 6, text: 'házit', head: 4, deprel: 'obj', upos: 'NOUN' },
    ],
    explanation: '⚡ Non-projective! The coverb "meg" (#2) modifies infinitive "írni" (#4), crossing the root verb "tudja" (#3).',
  },
  {
    id: 'konyv_tegnap',
    title: 'A könyvet tegnap olvasta el János',
    lang: 'Hungarian · Fronted Focus & Split Coverb',
    tokens: [
      { id: 1, text: 'A', head: 2, deprel: 'det', upos: 'DET' },
      { id: 2, text: 'könyvet', head: 4, deprel: 'obj', upos: 'NOUN' },
      { id: 3, text: 'tegnap', head: 4, deprel: 'advmod', upos: 'ADV' },
      { id: 4, text: 'olvasta', head: 0, deprel: 'root', upos: 'VERB' },
      { id: 5, text: 'el', head: 4, deprel: 'compound:prt', upos: 'PART' },
      { id: 6, text: 'János', head: 4, deprel: 'nsubj', upos: 'PROPN' },
    ],
    explanation: 'Projective variant when all modifiers stay within the verb’s domain without crossing external branches.',
  },
  {
    id: 'kutya_haza',
    title: 'A háza le lett festve a kutyának',
    lang: 'Hungarian · Discontinuous Dative Possessor',
    tokens: [
      { id: 1, text: 'A', head: 2, deprel: 'det', upos: 'DET' },
      { id: 2, text: 'háza', head: 5, deprel: 'nsubj:pass', upos: 'NOUN' },
      { id: 3, text: 'le', head: 5, deprel: 'compound:prt', upos: 'PART' },
      { id: 4, text: 'lett', head: 5, deprel: 'aux:pass', upos: 'AUX' },
      { id: 5, text: 'festve', head: 0, deprel: 'root', upos: 'VERB' },
      { id: 6, text: 'a', head: 7, deprel: 'det', upos: 'DET' },
      { id: 7, text: 'kutyának', head: 2, deprel: 'nmod:poss', upos: 'NOUN' },
    ],
    explanation: '⚡ Non-projective! The dative possessor "kutyának" (#7) modifies "háza" (#2), spanning across the predicate "le lett festve".',
  },
  {
    id: 'polo_golf',
    title: 'Von Dienstag an droht die Fertigung des Polo und Golf stillzuliegen',
    lang: 'German · Discontinuous Verb Construction',
    tokens: [
      { id: 1, text: 'Von', head: 2, deprel: 'case', upos: 'ADP' },
      { id: 2, text: 'Dienstag', head: 4, deprel: 'obl', upos: 'NOUN' },
      { id: 3, text: 'an', head: 2, deprel: 'case', upos: 'ADP' },
      { id: 4, text: 'droht', head: 0, deprel: 'root', upos: 'VERB' },
      { id: 5, text: 'die', head: 6, deprel: 'det', upos: 'DET' },
      { id: 6, text: 'Fertigung', head: 4, deprel: 'nsubj', upos: 'NOUN' },
      { id: 7, text: 'des', head: 8, deprel: 'det', upos: 'DET' },
      { id: 8, text: 'Polo', head: 6, deprel: 'nmod', upos: 'PROPN' },
      { id: 9, text: 'und', head: 10, deprel: 'cc', upos: 'CCONJ' },
      { id: 10, text: 'Golf', head: 8, deprel: 'conj', upos: 'PROPN' },
      { id: 11, text: 'stillzuliegen', head: 4, deprel: 'xcomp', upos: 'VERB' },
    ],
    explanation: '⚡ German bracket sentence (Satzklammer): auxiliary/finite verb "droht" and infinitive "stillzuliegen" surround the subject phrase.',
  },
  {
    id: 'projective_base',
    title: 'The young scientist published a new paper',
    lang: 'English · Standard Projective Baseline',
    tokens: [
      { id: 1, text: 'The', head: 3, deprel: 'det', upos: 'DET' },
      { id: 2, text: 'young', head: 3, deprel: 'amod', upos: 'ADJ' },
      { id: 3, text: 'scientist', head: 4, deprel: 'nsubj', upos: 'NOUN' },
      { id: 4, text: 'published', head: 0, deprel: 'root', upos: 'VERB' },
      { id: 5, text: 'a', head: 7, deprel: 'det', upos: 'DET' },
      { id: 6, text: 'new', head: 7, deprel: 'amod', upos: 'ADJ' },
      { id: 7, text: 'paper', head: 4, deprel: 'obj', upos: 'NOUN' },
    ],
    explanation: '✓ Strictly projective! No dependency arcs cross each other anywhere in the sentence.',
  },
]

// Algorithm from lab5.py: is_projective(tokens)
function checkProjectivity(tokens) {
  const heads = {}
  tokens.forEach((t) => {
    heads[t.id] = t.head
  })
  const n = tokens.length

  const getDescendants = (node) => {
    const result = new Set([node])
    let changed = true
    while (changed) {
      changed = false
      for (let child = 1; child <= n; child++) {
        if (heads[child] !== undefined && result.has(heads[child]) && !result.has(child)) {
          result.add(child)
          changed = true
        }
      }
    }
    return result
  }

  const crossingEdges = []
  let isProj = true

  for (const [depStr, head] of Object.entries(heads)) {
    const dep = Number(depStr)
    if (head === 0) continue

    const left = Math.min(head, dep)
    const right = Math.max(head, dep)

    for (let middle = left + 1; middle < right; middle++) {
      const descs = Array.from(getDescendants(middle))
      const escapes = descs.some((d) => d < left || d > right)
      if (escapes) {
        isProj = false
        crossingEdges.push({ head, dep, middle })
      }
    }
  }

  return { isProjective: isProj, crossingEdges }
}

export function ProjectivityLab() {
  const mission = useMission()
  const [presetIdx, setPresetIdx] = useState(0)
  const [customTokens, setCustomTokens] = useState(() => PROJ_PRESETS[0].tokens)

  const curPreset = PROJ_PRESETS[presetIdx]

  const loadPreset = (idx) => {
    setPresetIdx(idx)
    setCustomTokens(PROJ_PRESETS[idx].tokens)
    if (idx === 0 || idx === 2 || idx === 3) {
      mission('w5-nonprojective')
    }
  }

  const projResult = useMemo(() => checkProjectivity(customTokens), [customTokens])

  // Move token left or right to explore word-order effects
  const moveToken = (idx, dir) => {
    const target = idx + dir
    if (target < 0 || target >= customTokens.length) return
    const next = [...customTokens]
    const temp = next[idx]
    next[idx] = next[target]
    next[target] = temp
    // Re-index token positions (ids stay with words, but position order changes)
    setCustomTokens(next)
  }

  const n = customTokens.length
  const svgWidth = Math.max(680, n * 110 + 40)
  const svgHeight = 220
  const tokenX = (posIdx) => (posIdx + 0.5) * (svgWidth / n)

  // Map token id to its current visual position index
  const posOfId = {}
  customTokens.forEach((t, i) => {
    posOfId[t.id] = i
  })

  return (
    <Section
      id="projective"
      num="03"
      emoji="⚡"
      title="Projectivity &amp; Crossing Dependencies"
      tagline="Why free word order breaks standard parsers: crossing arcs in Hungarian, German, and Latin."
    >
      <div className="card">
        <h3>What is Projectivity?</h3>
        <p className="muted">
          A dependency tree is <b>projective</b> if you can draw all dependency arcs above the sentence without any of them crossing.
          If two arcs cross each other (or a word’s modifier falls outside the span between the word and its head), the structure is <b>non-projective</b>!
        </p>

        <div className="btn-row">
          {PROJ_PRESETS.map((p, i) => (
            <button
              key={p.id}
              className={`btn small toggle ${presetIdx === i ? 'on' : ''}`}
              onClick={() => loadPreset(i)}
            >
              “{p.title.length > 25 ? p.title.slice(0, 23) + '…' : p.title}”
            </button>
          ))}
        </div>

        <div className="proj-status-bar" style={{ marginTop: 14 }}>
          <div className={`proj-badge ${projResult.isProjective ? 'badge-proj' : 'badge-nonproj'}`}>
            {projResult.isProjective ? '✓ Projective Tree' : '⚡ Non-Projective (Crossing Arcs!)'}
          </div>
          <span className="muted" style={{ fontSize: '0.88rem' }}>
            {curPreset.explanation}
          </span>
        </div>

        {/* SVG Crossing Arc Diagram */}
        <div className="svg-container" style={{ overflowX: 'auto', marginTop: 14 }}>
          <svg width={svgWidth} height={svgHeight} className="dep-svg">
            <defs>
              <marker
                id="arrow-proj"
                viewBox="0 0 10 10"
                refX="6"
                refY="5"
                markerWidth="5"
                markerHeight="5"
                orient="auto-start-reverse"
              >
                <path d="M 0 1 L 10 5 L 0 9 z" fill="#5cff9d" />
              </marker>
              <marker
                id="arrow-cross"
                viewBox="0 0 10 10"
                refX="6"
                refY="5"
                markerWidth="6"
                markerHeight="6"
                orient="auto-start-reverse"
              >
                <path d="M 0 1 L 10 5 L 0 9 z" fill="#ff6b7a" />
              </marker>
            </defs>

            {customTokens.map((tok) => {
              if (tok.head === 0) {
                const x = tokenX(posOfId[tok.id])
                return (
                  <g key={`proj-arc-${tok.id}`}>
                    <line
                      x1={x}
                      y1={24}
                      x2={x}
                      y2={150}
                      stroke="#ff6bd6"
                      strokeWidth={2}
                      strokeDasharray="4 3"
                    />
                    <text x={x} y={16} fill="#ff6bd6" fontSize="11" textAnchor="middle" fontWeight="bold">
                      ★ ROOT
                    </text>
                  </g>
                )
              }

              const headPos = posOfId[tok.head]
              const depPos = posOfId[tok.id]
              if (headPos === undefined || depPos === undefined) return null

              const x1 = tokenX(headPos)
              const x2 = tokenX(depPos)
              const yBase = 150
              const dist = Math.abs(headPos - depPos)
              const arcHeight = Math.min(115, 30 + dist * 24)
              const midX = (x1 + x2) / 2
              const midY = yBase - arcHeight

              const isCrossing = projResult.crossingEdges.some(
                (e) => (e.head === tok.head && e.dep === tok.id) || (e.head === tok.id && e.dep === tok.head)
              )

              const d = `M ${x1} ${yBase - 10} C ${x1} ${midY} ${x2} ${midY} ${x2} ${yBase - 10}`

              return (
                <g key={`proj-arc-${tok.id}`}>
                  <path
                    d={d}
                    fill="none"
                    stroke={isCrossing ? '#ff6b7a' : '#5cff9d'}
                    strokeWidth={isCrossing ? 2.8 : 1.6}
                    markerEnd={`url(#${isCrossing ? 'arrow-cross' : 'arrow-proj'})`}
                  />
                  <rect
                    x={midX - 30}
                    y={midY - 10}
                    width={60}
                    height={18}
                    rx="4"
                    fill="#12122a"
                    stroke={isCrossing ? '#ff6b7a' : 'rgba(255,255,255,0.1)'}
                  />
                  <text
                    x={midX}
                    y={midY + 3}
                    fill={isCrossing ? '#ff6b7a' : '#a4a8cc'}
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

            {/* Tokens row */}
            {customTokens.map((tok, i) => {
              const x = tokenX(i)
              return (
                <g key={`proj-tok-${tok.id}`}>
                  <rect
                    x={x - 45}
                    y={155}
                    width={90}
                    height={50}
                    rx="10"
                    fill="rgba(255, 255, 255, 0.05)"
                    stroke="rgba(255, 255, 255, 0.12)"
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

        {/* Word Re-order Interactive Controls */}
        <div className="reorder-controls" style={{ marginTop: 16 }}>
          <h4>🔀 Word Reorder Sandbox: Re-arrange words to see crossing arcs change!</h4>
          <div className="pos-row">
            {customTokens.map((tok, idx) => (
              <div key={tok.id} className="pos-tok" style={{ '--c': '#36e2ff', padding: '8px 12px' }}>
                <b>{tok.text}</b>
                <div className="btn-row" style={{ marginTop: 4, gap: 4 }}>
                  <button
                    className="btn small"
                    style={{ padding: '2px 6px', fontSize: '0.75rem' }}
                    onClick={() => moveToken(idx, -1)}
                    disabled={idx === 0}
                    title="Move word left"
                  >
                    ←
                  </button>
                  <button
                    className="btn small"
                    style={{ padding: '2px 6px', fontSize: '0.75rem' }}
                    onClick={() => moveToken(idx, 1)}
                    disabled={idx === customTokens.length - 1}
                    title="Move word right"
                  >
                    →
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>

        <p className="mission-hint">
          🎯 Mission: Inspect one of the non-projective Hungarian or German sentences to catch the crossing arcs (+20 XP).
        </p>
      </div>

      <Callout kind="warn" title="Why Non-Projectivity is a Hard Computational Problem">
        Standard <b>Arc-Standard / Arc-Eager Shift-Reduce</b> parsers can ONLY produce projective trees because the stack
        strictly reduces adjacent elements. To handle Hungarian and German non-projectivity, parsers must either use
        <b> pseudo-projective tree transformation</b> (flattening &amp; unflattening crossing edges), <b>swap transitions</b>, or
        global <b>Biaffine graph-based parsing</b> (scoring all possible n² edges via Chu–Liu–Edmonds / Eisner algorithms)!
      </Callout>
    </Section>
  )
}
