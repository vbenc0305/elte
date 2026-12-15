import React, { useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'

const AMBIGUITIES = [
  {
    id: 'pajamas',
    emoji: '🐘',
    title: 'Groucho Marx’s Elephant',
    sentence: 'I shot an elephant in my pajamas',
    author: 'Groucho Marx, Animal Crackers (1930)',
    subtitle: 'How he got into my pajamas, I’ll never know!',
    readings: [
      {
        id: 'rA',
        label: 'Reading A: Speaker wore pajamas (Intended)',
        ppAttachment: 'Attached to VP (Modifier of action "shot")',
        tree: `
           S
        ┌──┴───────────────┐
       NP                  VP
       │            ┌──────┴──────────────┐
       I            VP                    PP
              ┌─────┴─────┐          ┌────┴────┐
              V          NP          P        NP
              │       ┌───┴────┐     │     ┌───┴────┐
            shot     DET       N     in   PRON      N
                      │        │           │        │
                     an     elephant      my     pajamas`,
        meaning: 'Action modifier: The shooting happened while the speaker was dressed in pajamas.',
        bracket: '[S [NP I] [VP [VP [V shot] [NP an elephant]] [PP in my pajamas]]]',
        color: '#36e2ff',
      },
      {
        id: 'rB',
        label: 'Reading B: Elephant wore pajamas (Comedic punchline)',
        ppAttachment: 'Attached to NP (Modifier of noun "elephant")',
        tree: `
           S
        ┌──┴───────────────┐
       NP                  VP
       │            ┌──────┴──────────────┐
       I            V                     NP
                    │              ┌──────┴──────────────┐
                  shot            NP                     PP
                             ┌─────┴────┐           ┌────┴────┐
                            DET         N           P        NP
                             │          │           │     ┌───┴────┐
                            an       elephant      in   PRON      N
                                                          │        │
                                                         my     pajamas`,
        meaning: 'Noun modifier: The elephant was physically dressed inside the speaker’s pajamas!',
        bracket: '[S [NP I] [VP [V shot] [NP [NP an elephant] [PP in my pajamas]]]]',
        color: '#ff6bd6',
      },
    ],
  },
  {
    id: 'telescope',
    emoji: '🔭',
    title: 'The Classic Telescope PP Attachment',
    sentence: 'I saw the man on the hill with a telescope',
    author: 'Classic syntactic benchmark (5 Catalan parses)',
    subtitle: 'Who has the telescope? Who is on the hill?',
    readings: [
      {
        id: 'tA',
        label: 'Instrument of Seeing: [saw ... with a telescope]',
        ppAttachment: 'PP "with a telescope" attaches to highest VP',
        tree: `
          VP
       ┌──┴───────────────┐
       VP                 PP (Instrument)
  ┌────┴────┐          ┌──┴──┐
  V         NP         P     NP
 saw   [man on hill] with telescope`,
        meaning: 'I used a telescope as an optical instrument to observe the man standing on the hill.',
        bracket: '[S [NP I] [VP [VP [V saw] [NP the man [PP on the hill]]] [PP with a telescope]]]',
        color: '#36e2ff',
      },
      {
        id: 'tB',
        label: 'Feature of Man: [the man ... with a telescope]',
        ppAttachment: 'PP "with a telescope" attaches to NP "the man"',
        tree: `
          NP
       ┌──┴───────────────┐
       NP                 PP (Feature)
  ┌────┴────┐          ┌──┴──┐
 DET        N          P     NP
 the       man        with telescope`,
        meaning: 'The man himself was holding a telescope while he was standing on the hill.',
        bracket: '[S [NP I] [VP [V saw] [NP [NP the man [PP on the hill]] [PP with a telescope]]]]',
        color: '#ffd23f',
      },
      {
        id: 'tC',
        label: 'Feature of Hill: [the hill with a telescope]',
        ppAttachment: 'PP "with a telescope" attaches to NP "the hill"',
        tree: `
              PP
         ┌────┴────┐
         P         NP
        on   ┌─────┴──────────────┐
             NP                   PP
         ┌───┴───┐             ┌──┴──┐
        DET      N             P     NP
        the     hill          with telescope`,
        meaning: 'The hill has an astronomical observatory telescope built on top of it!',
        bracket: '[S [NP I] [VP [V saw] [NP the man [PP on [NP the hill [PP with a telescope]]]]]]',
        color: '#5cff9d',
      },
    ],
  },
  {
    id: 'visiting',
    emoji: '👵',
    title: 'Visiting Relatives vs. Visiting Professors',
    sentence: 'Visiting relatives can be boring',
    author: 'Noam Chomsky (1957)',
    subtitle: 'Same surface POS tags, opposite semantic agent/patient roles!',
    readings: [
      {
        id: 'vA',
        label: 'Reading 1: Act of visiting (Gerund Subject)',
        ppAttachment: 'VP / Gerund phrase is the subject: [Visiting relatives]',
        tree: `
              S
        ┌─────┴─────────────┐
       NP (Gerund clause)   VP
   ┌────┴────┐           ┌──┴───┐
   V         NP         AUX    ADJ
Visiting  relatives    can be boring`,
        meaning: 'The activity of you traveling to visit your family members is what is boring.',
        bracket: '[S [NP [V Visiting] [NP relatives]] [VP [AUX can be] [ADJ boring]]]',
        color: '#36e2ff',
      },
      {
        id: 'vB',
        label: 'Reading 2: The relatives who visit (Adjectival Modifier)',
        ppAttachment: 'Participial Adjective modifying Noun: [Visiting relatives]',
        tree: `
              S
        ┌─────┴─────────────┐
       NP (Noun Phrase)     VP
   ┌────┴────┐           ┌──┴───┐
  ADJ        N          AUX    ADJ
Visiting  relatives    can be boring`,
        meaning: 'The guests (your relatives who are currently visiting your house) are boring people.',
        bracket: '[S [NP [ADJ Visiting] [N relatives]] [VP [AUX can be] [ADJ boring]]]',
        color: '#ff6bd6',
      },
    ],
  },
  {
    id: 'coordination',
    emoji: '👥',
    title: 'Coordination Scope Ambiguity',
    sentence: 'The old men and women sat quietly',
    author: 'Classical coordination attachment dilemma',
    subtitle: 'Does "old" apply to just men, or both men and women?',
    readings: [
      {
        id: 'cA',
        label: 'Wide Scope: [old [men and women]]',
        ppAttachment: 'Adjective modifies the conjoined NP [men and women]',
        tree: `
            NP
     ┌──────┴──────────────┐
    DET                   NP
     │             ┌───────┴──────┐
    The           ADJ             NP
                   │         ┌────┴─────┐
                  old        N   CONJ   N
                             │    │     │
                            men  and  women`,
        meaning: 'Both the men and the women were old.',
        bracket: '[NP The [ADJ old] [NP men and women]]',
        color: '#5cff9d',
      },
      {
        id: 'cB',
        label: 'Narrow Scope: [[old men] and [women]]',
        ppAttachment: 'Adjective modifies only the first conjunct [men]',
        tree: `
                 NP
       ┌─────────┴───────────────┐
       NP                       NP
   ┌───┴────┐                    │
  ADJ       N                    N
   │        │                    │
  old      men     and         women`,
        meaning: 'The men were old, but the women could be of any age.',
        bracket: '[NP [NP [ADJ old] men] and [NP women]]',
        color: '#ffd23f',
      },
    ],
  },
]

const GARDEN_PATHS = [
  {
    id: 'horse',
    text: 'The horse raced past the barn fell',
    tokens: [
      { w: 'The', exp: 'Article: expecting a noun subject', status: 'ok' },
      { w: 'horse', exp: 'Noun: Subject identified ("The horse")', status: 'ok' },
      { w: 'raced', exp: 'Parser assumes main active VERB: "The horse ran fast..."', status: 'trap' },
      { w: 'past', exp: 'Preposition of location: "where did it race?"', status: 'ok' },
      { w: 'the', exp: 'Article for prepositional object', status: 'ok' },
      { w: 'barn', exp: 'Noun: "past the barn" finishes the location modifier', status: 'ok' },
      { w: 'fell', exp: '💥 CRASH! "fell" is a verb! "raced" was actually a passive reduced relative clause! ("The horse that was raced past the barn fell down")', status: 'boom' },
    ],
    explanation: 'The human brain prefers the simpler active clause reading until "fell" forces a massive structural backtrack!',
  },
  {
    id: 'man_boat',
    text: 'The old man the boat',
    tokens: [
      { w: 'The', exp: 'Article', status: 'ok' },
      { w: 'old', exp: 'Adjective (expecting a noun)', status: 'ok' },
      { w: 'man', exp: 'Noun: Parser assumes "The old man" is the subject...', status: 'trap' },
      { w: 'the', exp: 'Article (Wait, why another article right after subject?)', status: 'warn' },
      { w: 'boat', exp: '💥 CRASH! "man" is actually a VERB (= operate/crew), and "The old" is a plural noun (= elderly people)!', status: 'boom' },
    ],
    explanation: '"The old" = plural noun (the elderly); "man" = transitive verb (to crew/operate); "the boat" = direct object.',
  },
  {
    id: 'complex_houses',
    text: 'The complex houses married and single soldiers',
    tokens: [
      { w: 'The', exp: 'Article', status: 'ok' },
      { w: 'complex', exp: 'Adjective? (e.g. "The complex houses...")', status: 'trap' },
      { w: 'houses', exp: 'Noun? ("The complex buildings...")', status: 'warn' },
      { w: 'married', exp: 'Verb? Or Adjective? Brain tries: "buildings married soldiers??"', status: 'warn' },
      { w: 'and', exp: 'Conjunction linking adjectives', status: 'ok' },
      { w: 'single', exp: 'Adjective pairing with "married"', status: 'ok' },
      { w: 'soldiers', exp: '💥 RESOLUTION: "complex" is a NOUN (apartment complex), and "houses" is a VERB (provides lodging for)!', status: 'boom' },
    ],
    explanation: '"The complex" (Subject Noun) + "houses" (Transitive Verb) + "married and single soldiers" (Direct Object NP).',
  },
]

export function AmbiguityLab() {
  const mission = useMission()
  const [ambIdx, setAmbIdx] = useState(0)
  const [readingIdx, setReadingIdx] = useState(0)
  const [gardenIdx, setGardenIdx] = useState(0)
  const [gardenStep, setGardenStep] = useState(0)

  const curAmb = AMBIGUITIES[ambIdx]
  const curReading = curAmb.readings[readingIdx] || curAmb.readings[0]
  const curGarden = GARDEN_PATHS[gardenIdx]

  const switchAmb = (idx) => {
    setAmbIdx(idx)
    setReadingIdx(0)
  }

  const selectReading = (rIdx) => {
    setReadingIdx(rIdx)
    if (ambIdx === 0 && rIdx === 1) {
      mission('w5-ambiguity')
    }
  }

  const stepGarden = (next) => {
    const clamped = Math.max(0, Math.min(curGarden.tokens.length - 1, next))
    setGardenStep(clamped)
    if (clamped === curGarden.tokens.length - 1) {
      mission('w5-garden')
    }
  }

  return (
    <Section
      id="ambiguity"
      num="01"
      emoji="🎭"
      title="Structural Ambiguities &amp; Garden Paths"
      tagline="Why POS tags alone cannot parse human language: PP attachment, scope ambiguity, and garden-path traps."
    >
      <div className="card">
        <h3>Structural Ambiguity Arena</h3>
        <p className="muted">
          A single string of words can generate multiple radically different syntax trees.
          Click each reading below to see how phrase attachments transform the sentence's meaning!
        </p>

        <div className="btn-row">
          {AMBIGUITIES.map((a, i) => (
            <button
              key={a.id}
              className={`btn small toggle ${ambIdx === i ? 'on' : ''}`}
              onClick={() => switchAmb(i)}
            >
              <span>{a.emoji}</span> {a.title}
            </button>
          ))}
        </div>

        <div className="ambiguity-viewer" style={{ marginTop: 14 }}>
          <div className="ambiguity-headline">
            <b>“{curAmb.sentence}”</b>
            <span className="muted"> — {curAmb.author} ({curAmb.subtitle})</span>
          </div>

          <div className="btn-row" style={{ marginTop: 12 }}>
            {curAmb.readings.map((r, rIdx) => (
              <button
                key={r.id}
                className={`btn small toggle ${readingIdx === rIdx ? 'on' : ''}`}
                style={{ borderColor: readingIdx === rIdx ? r.color : undefined }}
                onClick={() => selectReading(rIdx)}
              >
                {r.label}
              </button>
            ))}
          </div>

          <div className="ambiguity-details" style={{ borderColor: curReading.color }}>
            <div className="ambiguity-meta">
              <span className="badge" style={{ background: curReading.color, color: '#0b0b1a' }}>
                Attachment Point
              </span>
              <b>{curReading.ppAttachment}</b>
            </div>

            <div className="syntax-tree-display">
              <pre className="code tree-ascii">{curReading.tree}</pre>
            </div>

            <div className="bracket-box">
              <span className="muted">Constituent Brackets:</span>
              <code>{curReading.bracket}</code>
            </div>

            <p className="ambiguity-meaning">
              💡 <b>Interpretation:</b> {curReading.meaning}
            </p>
          </div>
        </div>

        <p className="mission-hint">
          🎯 Mission: Toggle both readings of Groucho Marx's pajamas joke to uncover the comedic attachment (+15 XP).
        </p>
      </div>

      <div className="card">
        <h3>Garden-Path Simulator: Incremental Parsing in Action</h3>
        <p className="muted">
          Human sentence processing happens <em>word-by-word incrementally</em>. When a word violates the parser's early structural guess,
          the reader experiences a mental "crash" (the garden-path effect)!
        </p>

        <div className="btn-row">
          {GARDEN_PATHS.map((g, i) => (
            <button
              key={g.id}
              className={`btn small toggle ${gardenIdx === i ? 'on' : ''}`}
              onClick={() => {
                setGardenIdx(i)
                setGardenStep(0)
              }}
            >
              “{g.text.length > 25 ? g.text.slice(0, 23) + '…' : g.text}”
            </button>
          ))}
        </div>

        <div className="garden-stepper" style={{ marginTop: 14 }}>
          <div className="btn-row">
            <button className="btn small" onClick={() => stepGarden(0)}>↺ Reset</button>
            <button
              className="btn primary small"
              onClick={() => stepGarden(gardenStep + 1)}
              disabled={gardenStep >= curGarden.tokens.length - 1}
            >
              Next Word → ({gardenStep + 1}/{curGarden.tokens.length})
            </button>
            <button className="btn small" onClick={() => stepGarden(curGarden.tokens.length - 1)}>
              ⚡ Reveal Crash
            </button>
          </div>

          <div className="garden-tokens" style={{ marginTop: 12 }}>
            {curGarden.tokens.map((tok, idx) => {
              const seen = idx <= gardenStep
              const isCurrent = idx === gardenStep
              const statusClass = seen ? `status-${tok.status}` : 'status-future'
              return (
                <div key={idx} className={`garden-tok ${statusClass} ${isCurrent ? 'current' : ''}`}>
                  <span className="word">{seen ? tok.w : '···'}</span>
                  <span className="pos-idx">#{idx + 1}</span>
                </div>
              )
            })}
          </div>

          <div className="garden-feedback" style={{ marginTop: 14 }}>
            <b>Parser State at word #{gardenStep + 1} ("{curGarden.tokens[gardenStep].w}"):</b>
            <p className="garden-exp">{curGarden.tokens[gardenStep].exp}</p>
            {gardenStep === curGarden.tokens.length - 1 && (
              <div className="garden-resolution">
                <h4>🧠 Linguistic Explanation:</h4>
                <p>{curGarden.explanation}</p>
              </div>
            )}
          </div>
        </div>

        <p className="mission-hint">
          🎯 Mission: Step through all words of the garden path sentence to witness the structural backtrack (+15 XP).
        </p>
      </div>

      <Callout kind="tip" title="Combinatorial Explosion of PP-Attachment">
        A sentence with <em>n</em> prepositional phrases has <a href="https://en.wikipedia.org/wiki/Catalan_number" target="_blank" rel="noreferrer">Catalan number</a> <code>C(n+1)</code> possible parse trees!
        For 1 PP: 2 trees. For 2 PPs: 5 trees. For 4 PPs: <b>42 trees</b>. For 8 PPs: <b>4,862 trees</b>!
        This is why CFGs suffer from combinatorial explosion without probabilistic scoring or dependency constraints.
      </Callout>
    </Section>
  )
}
