import React, { useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'

const CHUNK_PRESETS = [
  {
    id: 'scientist_award',
    text: 'The extremely talented young scientist won the prestigious award',
    tokens: [
      { text: 'The', upos: 'DET' },
      { text: 'extremely', upos: 'ADV' },
      { text: 'talented', upos: 'ADJ' },
      { text: 'young', upos: 'ADJ' },
      { text: 'scientist', upos: 'NOUN' },
      { text: 'won', upos: 'VERB' },
      { text: 'the', upos: 'DET' },
      { text: 'prestigious', upos: 'ADJ' },
      { text: 'award', upos: 'NOUN' },
    ],
  },
  {
    id: 'company_energy',
    text: 'The company has recently started investing in renewable energy',
    tokens: [
      { text: 'The', upos: 'DET' },
      { text: 'company', upos: 'NOUN' },
      { text: 'has', upos: 'AUX' },
      { text: 'recently', upos: 'ADV' },
      { text: 'started', upos: 'VERB' },
      { text: 'investing', upos: 'VERB' },
      { text: 'in', upos: 'ADP' },
      { text: 'renewable', upos: 'ADJ' },
      { text: 'energy', upos: 'NOUN' },
    ],
  },
  {
    id: 'research_team',
    text: 'The results of the experiment conducted by the research team were unexpected',
    tokens: [
      { text: 'The', upos: 'DET' },
      { text: 'results', upos: 'NOUN' },
      { text: 'of', upos: 'ADP' },
      { text: 'the', upos: 'DET' },
      { text: 'experiment', upos: 'NOUN' },
      { text: 'conducted', upos: 'VERB' },
      { text: 'by', upos: 'ADP' },
      { text: 'the', upos: 'DET' },
      { text: 'research', upos: 'NOUN' },
      { text: 'team', upos: 'NOUN' },
      { text: 'were', upos: 'AUX' },
      { text: 'unexpected', upos: 'ADJ' },
    ],
  },
]

// Algorithm from lab5.py: shallow_parse(tokens)
function runShallowParse(tokens) {
  const nounTags = new Set(['NOUN', 'PROPN', 'PRON', 'DET', 'ADJ', 'NUM'])
  const verbTags = new Set(['VERB', 'AUX'])
  const prepTags = new Set(['ADP'])

  const chunks = []
  let currentWords = []
  let currentType = null

  const closeChunk = () => {
    if (currentWords.length > 0) {
      chunks.push({ type: currentType, words: currentWords })
      currentWords = []
      currentType = null
    }
  }

  for (const token of tokens) {
    const pos = token.upos

    if (nounTags.has(pos)) {
      if (currentType !== 'NP') {
        closeChunk()
        currentType = 'NP'
      }
      currentWords.push(token.text)
    } else if (verbTags.has(pos)) {
      if (currentType !== 'VP') {
        closeChunk()
        currentType = 'VP'
      }
      currentWords.push(token.text)
    } else if (prepTags.has(pos)) {
      closeChunk()
      currentType = 'PP'
      currentWords.push(token.text)
    } else {
      if (currentWords.length > 0) {
        currentWords.push(token.text)
      } else {
        chunks.push({ type: 'O', words: [token.text] })
      }
    }
  }
  closeChunk()
  return chunks
}

// Named Entity Recognition Presets from lab5.py
const NER_PRESETS = [
  {
    id: 'orban',
    text: 'Orbán Viktor Budapesten találkozott az Európai Bizottság képviselőivel',
    lang: 'Hungarian',
    tokens: [
      { text: 'Orbán', tag: 'B-PER', type: 'PER', color: '#ff6bd6' },
      { text: 'Viktor', tag: 'I-PER', type: 'PER', color: '#ff6bd6' },
      { text: 'Budapesten', tag: 'B-LOC', type: 'LOC', color: '#36e2ff' },
      { text: 'találkozott', tag: 'O', type: 'O', color: '#a4a8cc' },
      { text: 'az', tag: 'O', type: 'O', color: '#a4a8cc' },
      { text: 'Európai', tag: 'B-ORG', type: 'ORG', color: '#5cff9d' },
      { text: 'Bizottság', tag: 'I-ORG', type: 'ORG', color: '#5cff9d' },
      { text: 'képviselőivel', tag: 'O', type: 'O', color: '#a4a8cc' },
    ],
    note: 'Named entities: Orbán Viktor (Person), Budapesten (Location), Európai Bizottság (Organization).',
  },
  {
    id: 'goncz_us',
    text: 'Göncz Árpád Amerikában élő magyarokkal találkozott',
    lang: 'Hungarian',
    tokens: [
      { text: 'Göncz', tag: 'B-PER', type: 'PER', color: '#ff6bd6' },
      { text: 'Árpád', tag: 'I-PER', type: 'PER', color: '#ff6bd6' },
      { text: 'Amerikában', tag: 'B-LOC', type: 'LOC', color: '#36e2ff' },
      { text: 'élő', tag: 'O', type: 'O', color: '#a4a8cc' },
      { text: 'magyarokkal', tag: 'O', type: 'O', color: '#a4a8cc' },
      { text: 'találkozott', tag: 'O', type: 'O', color: '#a4a8cc' },
    ],
    note: 'Entities: Göncz Árpád (Person), Amerikában (Location).',
  },
  {
    id: 'turing',
    text: 'Alan Turing worked at Bletchley Park in England during World War II',
    lang: 'English',
    tokens: [
      { text: 'Alan', tag: 'B-PER', type: 'PER', color: '#ff6bd6' },
      { text: 'Turing', tag: 'I-PER', type: 'PER', color: '#ff6bd6' },
      { text: 'worked', tag: 'O', type: 'O', color: '#a4a8cc' },
      { text: 'at', tag: 'O', type: 'O', color: '#a4a8cc' },
      { text: 'Bletchley', tag: 'B-LOC', type: 'LOC', color: '#36e2ff' },
      { text: 'Park', tag: 'I-LOC', type: 'LOC', color: '#36e2ff' },
      { text: 'in', tag: 'O', type: 'O', color: '#a4a8cc' },
      { text: 'England', tag: 'B-LOC', type: 'LOC', color: '#36e2ff' },
      { text: 'during', tag: 'O', type: 'O', color: '#a4a8cc' },
      { text: 'World', tag: 'B-MISC', type: 'MISC', color: '#ffd23f' },
      { text: 'War', tag: 'I-MISC', type: 'MISC', color: '#ffd23f' },
      { text: 'II', tag: 'I-MISC', type: 'MISC', color: '#ffd23f' },
    ],
    note: 'Entities: Alan Turing (Person), Bletchley Park (Location/Facility), England (Location), World War II (Event/Misc).',
  },
]

export function ChunkingNerLab() {
  const mission = useMission()
  const [chunkIdx, setChunkIdx] = useState(0)
  const [nerIdx, setNerIdx] = useState(0)
  const [visitedChunks, setVisitedChunks] = useState(() => new Set([0]))

  const curChunkPreset = CHUNK_PRESETS[chunkIdx]
  const chunks = useMemo(() => runShallowParse(curChunkPreset.tokens), [curChunkPreset])
  const curNer = NER_PRESETS[nerIdx]

  const selectChunkPreset = (idx) => {
    setChunkIdx(idx)
    const next = new Set(visitedChunks).add(idx)
    setVisitedChunks(next)
    if (next.size >= CHUNK_PRESETS.length) {
      mission('w5-chunk')
    }
  }

  const selectNerPreset = (idx) => {
    setNerIdx(idx)
    mission('w5-ner')
  }

  return (
    <Section
      id="chunk"
      num="05"
      emoji="🥪"
      title="Shallow Parsing (Chunking) &amp; Named Entity Recognition"
      tagline="Linear-time phrase bracketing, BIO/IOB sequence tagging, and multi-token entity extraction."
    >
      <div className="card">
        <h3>Shallow Parsing (Chunking): Fast First-Level Bracketing</h3>
        <p className="muted">
          Full parsing is computationally heavy (O(n³)) and brittle on unedited text.
          <b> Shallow parsing (chunking)</b> only identifies non-overlapping phrase chunks (NP, VP, PP),
          running as fast linear sequential tagging with <b>96–98% accuracy</b>!
        </p>

        <div className="btn-row">
          {CHUNK_PRESETS.map((p, i) => (
            <button
              key={p.id}
              className={`btn small toggle ${chunkIdx === i ? 'on' : ''}`}
              onClick={() => selectChunkPreset(i)}
            >
              Preset #{i + 1}: “{p.text.slice(0, 24)}…”
            </button>
          ))}
        </div>

        {/* Visual Chunk Bars */}
        <div className="chunk-visualizer" style={{ marginTop: 14 }}>
          <div className="chunk-row">
            {chunks.map((ch, idx) => {
              const color = ch.type === 'NP' ? '#36e2ff' : ch.type === 'VP' ? '#ff6bd6' : ch.type === 'PP' ? '#ffd23f' : '#a4a8cc'
              return (
                <div key={idx} className="chunk-span-box" style={{ '--chunk-c': color }}>
                  <div className="chunk-header-bar">
                    <span className="chunk-badge">{ch.type}</span>
                  </div>
                  <div className="chunk-words">
                    {ch.words.map((w, wi) => (
                      <span key={wi} className="chunk-word-pill">{w}</span>
                    ))}
                  </div>
                </div>
              )
            })}
          </div>

          {/* BIO Representation of Chunks */}
          <div className="bio-table-box" style={{ marginTop: 14 }}>
            <h4>BIO Tagged Sequence:</h4>
            <div className="pos-row">
              {chunks.flatMap((ch) =>
                ch.words.map((w, wi) => {
                  const tag = ch.type === 'O' ? 'O' : wi === 0 ? `B-${ch.type}` : `I-${ch.type}`
                  const color = ch.type === 'NP' ? '#36e2ff' : ch.type === 'VP' ? '#ff6bd6' : ch.type === 'PP' ? '#ffd23f' : '#a4a8cc'
                  return (
                    <div key={`${w}-${wi}`} className="pos-tok" style={{ '--c': color }}>
                      <b>{w}</b>
                      <span className="pos-tag">{tag}</span>
                    </div>
                  )
                })
              )}
            </div>
          </div>
        </div>

        <p className="mission-hint">
          🎯 Mission: Test all 3 shallow parsing presets to complete the chunking tour (+15 XP).
          ({visitedChunks.size}/{CHUNK_PRESETS.length} visited)
        </p>
      </div>

      <div className="card">
        <h3>Named Entity Recognition (NER) with BIO Tags (from lab5.py)</h3>
        <p className="muted">
          NER finds and classifies real-world entities (<b>PER</b>son, <b>LOC</b>ation, <b>ORG</b>anization, <b>MISC</b>ellaneous)
          using the BIO scheme: <code>B-</code> marks the beginning of an entity, <code>I-</code> marks continuation, and <code>O</code> is outside.
        </p>

        <div className="btn-row">
          {NER_PRESETS.map((p, i) => (
            <button
              key={p.id}
              className={`btn small toggle ${nerIdx === i ? 'on' : ''}`}
              onClick={() => selectNerPreset(i)}
            >
              “{p.text.length > 28 ? p.text.slice(0, 26) + '…' : p.text}”
            </button>
          ))}
        </div>

        <div className="ner-display" style={{ marginTop: 14 }}>
          <div className="pos-row">
            {curNer.tokens.map((t, idx) => (
              <div key={idx} className="pos-tok" style={{ '--c': t.color }}>
                <b>{t.text}</b>
                <span className="pos-tag">{t.tag}</span>
                <small className="pos-feats">{t.type === 'O' ? 'non-entity' : `Entity: ${t.type}`}</small>
              </div>
            ))}
          </div>

          <div className="ner-entities-summary" style={{ marginTop: 12 }}>
            <p className="muted">💡 <b>Annotations:</b> {curNer.note}</p>
          </div>
        </div>

        <p className="mission-hint">
          🎯 Mission: Inspect the NER sequences with Stanza BIO tags (+15 XP).
        </p>
      </div>

      <Callout kind="story" title="BIO vs. SBIEO vs. IO Tagging Schemes">
        Why not just label every person word as <code>PER</code>? Because of adjacent entities:
        if you write <em>“John Mary arrived”</em>, simple <code>IO</code> tagging produces <code>PER PER</code>, which looks like one person named "John Mary"!
        <code> B-PER</code> forces a boundary between separate adjacent entities.
        Extended schemes like <b>SBIEO</b> (Single, Begin, Inside, End, Outside) give higher accuracy but increase the Softmax layer size!
      </Callout>
    </Section>
  )
}
