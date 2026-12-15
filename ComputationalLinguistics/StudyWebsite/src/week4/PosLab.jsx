import React, { useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'

const TAGSET_SENTENCES = [
  {
    id: 'time',
    text: 'Time flies like an arrow',
    tokens: [
      { w: 'Time', ptb: 'NN', upos: 'NOUN', feats: 'Number=Sing', color: '#36e2ff' },
      { w: 'flies', ptb: 'VBZ', upos: 'VERB', feats: 'Mood=Ind|Number=Sing|Person=3|Tense=Pres', color: '#ff6bd6' },
      { w: 'like', ptb: 'IN', upos: 'ADP', feats: '—', color: '#ffd23f' },
      { w: 'an', ptb: 'DT', upos: 'DET', feats: 'Definite=Ind|PronType=Art', color: '#5cff9d' },
      { w: 'arrow', ptb: 'NN', upos: 'NOUN', feats: 'Number=Sing', color: '#36e2ff' },
    ],
    note: 'Fun ambiguity: "Time flies" could also be NOUN+NOUN ("fruit flies"), or VERB+NOUN ("time the flies!"). Context decides.',
  },
  {
    id: 'duck',
    text: 'I saw her duck',
    tokens: [
      { w: 'I', ptb: 'PRP', upos: 'PRON', feats: 'Case=Nom|Number=Sing|Person=1', color: '#7c5cff' },
      { w: 'saw', ptb: 'VBD', upos: 'VERB', feats: 'Mood=Ind|Tense=Past|VerbForm=Fin', color: '#ff6bd6' },
      { w: 'her', ptb: 'PRP$', upos: 'PRON', feats: 'Gender=Fem|Poss=Yes', color: '#7c5cff' },
      { w: 'duck', ptb: 'NN', upos: 'NOUN', feats: 'Number=Sing', color: '#36e2ff' },
    ],
    note: 'Or: "her" = OBJ PRON and "duck" = VERB (she crouched down)!',
  },
  {
    id: 'boat',
    text: 'The old man the boat',
    tokens: [
      { w: 'The', ptb: 'DT', upos: 'DET', feats: 'Definite=Def|PronType=Art', color: '#5cff9d' },
      { w: 'old', ptb: 'JJ', upos: 'ADJ', feats: 'Degree=Pos', color: '#ffd23f' },
      { w: 'man', ptb: 'VBP', upos: 'VERB', feats: 'Mood=Ind|Tense=Pres|VerbForm=Fin', color: '#ff6bd6' },
      { w: 'the', ptb: 'DT', upos: 'DET', feats: 'Definite=Def|PronType=Art', color: '#5cff9d' },
      { w: 'boat', ptb: 'NN', upos: 'NOUN', feats: 'Number=Sing', color: '#36e2ff' },
    ],
    note: 'Garden-path sentence! "old" is a plural noun/adj ("the old people"), and "man" is a VERB ("operate")!',
  },
]

// Viterbi HMM demo on "Time flies like an arrow"
const V_WORDS = ['Time', 'flies', 'like', 'an', 'arrow']
const V_TAGS = ['NOUN', 'VERB', 'ADP', 'DET']
const V_START = { NOUN: 0.45, VERB: 0.15, ADP: 0.05, DET: 0.35 }
const V_TRANS = {
  NOUN: { NOUN: 0.15, VERB: 0.55, ADP: 0.25, DET: 0.05 },
  VERB: { NOUN: 0.35, VERB: 0.05, ADP: 0.35, DET: 0.25 },
  ADP:  { NOUN: 0.30, VERB: 0.05, ADP: 0.05, DET: 0.60 },
  DET:  { NOUN: 0.85, VERB: 0.02, ADP: 0.03, DET: 0.10 },
}
const V_EMIT = {
  Time:  { NOUN: 0.70, VERB: 0.20, ADP: 0.001, DET: 0.001 },
  flies: { NOUN: 0.35, VERB: 0.50, ADP: 0.001, DET: 0.001 },
  like:  { NOUN: 0.05, VERB: 0.30, ADP: 0.60,  DET: 0.001 },
  an:    { NOUN: 0.001, VERB: 0.001, ADP: 0.001, DET: 0.90 },
  arrow: { NOUN: 0.85, VERB: 0.05, ADP: 0.001, DET: 0.001 },
}

function runViterbi() {
  const cols = []
  const col0 = {}
  for (const t of V_TAGS) {
    col0[t] = { prob: V_START[t] * V_EMIT[V_WORDS[0]][t], prev: null }
  }
  cols.push(col0)

  for (let i = 1; i < V_WORDS.length; i++) {
    const w = V_WORDS[i]
    const prevCol = cols[i - 1]
    const curCol = {}
    for (const t of V_TAGS) {
      let bestP = -1
      let bestPrev = null
      for (const pt of V_TAGS) {
        const p = prevCol[pt].prob * V_TRANS[pt][t] * V_EMIT[w][t]
        if (p > bestP) {
          bestP = p
          bestPrev = pt
        }
      }
      curCol[t] = { prob: bestP, prev: bestPrev }
    }
    cols.push(curCol)
  }

  // Backtrack
  const path = Array(V_WORDS.length).fill('')
  let bestLast = V_TAGS[0]
  for (const t of V_TAGS) {
    if (cols[V_WORDS.length - 1][t].prob > cols[V_WORDS.length - 1][bestLast].prob) bestLast = t
  }
  path[V_WORDS.length - 1] = bestLast
  for (let i = V_WORDS.length - 1; i > 0; i--) {
    path[i - 1] = cols[i][path[i]].prev
  }
  return { cols, path }
}

// Brill tagger simulation
const BRILL_INITIAL = [
  { w: 'Go', tag: 'VB', gold: 'VB' },
  { w: 'to', tag: 'TO', gold: 'IN' },
  { w: 'the', tag: 'AT', gold: 'AT' },
  { w: 'quick', tag: 'NN', gold: 'JJ' },
  { w: 'brown', tag: 'JJ', gold: 'JJ' },
  { w: 'fox', tag: 'NN', gold: 'NN' },
  { w: 'near', tag: 'RB', gold: 'IN' },
  { w: 'the', tag: 'AT', gold: 'AT' },
  { w: 'store', tag: 'NN', gold: 'NN' },
]

const BRILL_RULES = [
  {
    id: 'r1',
    label: 'TO → IN  if  NEXT_TAG == AT',
    desc: 'From lab4.py! "to" before an article ("the") is a preposition (IN), not an infinitive marker (TO).',
    apply: (toks) => toks.map((t, i) => (t.tag === 'TO' && toks[i + 1]?.tag === 'AT' ? { ...t, tag: 'IN' } : t)),
  },
  {
    id: 'r2',
    label: 'NN → JJ  if  PREV_TAG == AT and NEXT_TAG == JJ',
    desc: 'A word sandwiched between an article and an adjective is an adjective, not a noun.',
    apply: (toks) =>
      toks.map((t, i) => (t.tag === 'NN' && toks[i - 1]?.tag === 'AT' && toks[i + 1]?.tag === 'JJ' ? { ...t, tag: 'JJ' } : t)),
  },
  {
    id: 'r3',
    label: 'RB → IN  if  NEXT_TAG == AT',
    desc: '"near" right before "the" functions as a preposition (IN), not an adverb (RB).',
    apply: (toks) => toks.map((t, i) => (t.tag === 'RB' && toks[i + 1]?.tag === 'AT' ? { ...t, tag: 'IN' } : t)),
  },
]

export function PosLab() {
  const mission = useMission()
  const [sentIdx, setSentIdx] = useState(0)
  const [tagset, setTagset] = useState('ud')
  const [vStep, setVStep] = useState(1)
  const [appliedRules, setAppliedRules] = useState([])

  const curSent = TAGSET_SENTENCES[sentIdx]
  const viterbi = useMemo(() => runViterbi(), [])

  const stepViterbi = (next) => {
    const clamped = Math.max(1, Math.min(V_WORDS.length, next))
    setVStep(clamped)
    if (clamped === V_WORDS.length) mission('w4-viterbi')
  }

  const brillTokens = useMemo(() => {
    let cur = BRILL_INITIAL
    for (const rid of appliedRules) {
      const rule = BRILL_RULES.find((r) => r.id === rid)
      if (rule) cur = rule.apply(cur)
    }
    return cur
  }, [appliedRules])

  const brillAcc = Math.round((brillTokens.filter((t) => t.tag === t.gold).length / brillTokens.length) * 100)

  const toggleRule = (rid) => {
    const next = appliedRules.includes(rid) ? appliedRules.filter((x) => x !== rid) : [...appliedRules, rid]
    setAppliedRules(next)
    if (next.length === BRILL_RULES.length) mission('w4-brill')
  }

  return (
    <Section
      id="pos"
      num="05"
      emoji="🌲"
      title="POS tagging, Viterbi &amp; Brill’s rules"
      tagline="Penn Treebank vs. Universal Dependencies, HMM decoding in O(n|T|²), and rule-based patching."
    >
      <div className="card">
        <h3>POS tagsets: Penn Treebank vs. Universal Dependencies (UD)</h3>
        <div className="btn-row">
          {TAGSET_SENTENCES.map((s, i) => (
            <button key={s.id} className={`btn small toggle ${sentIdx === i ? 'on' : ''}`} onClick={() => setSentIdx(i)}>
              “{s.text}”
            </button>
          ))}
        </div>
        <div className="btn-row">
          <button className={`btn small toggle ${tagset === 'ud' ? 'on' : ''}`} onClick={() => setTagset('ud')}>
            Universal Dependencies (17 UPOS + features)
          </button>
          <button className={`btn small toggle ${tagset === 'ptb' ? 'on' : ''}`} onClick={() => setTagset('ptb')}>
            Penn Treebank (~45 fine-grained tags)
          </button>
        </div>

        <div className="pos-row">
          {curSent.tokens.map((t, i) => (
            <div key={i} className="pos-tok" style={{ '--c': t.color }}>
              <b>{t.w}</b>
              <span className="pos-tag">{tagset === 'ud' ? t.upos : t.ptb}</span>
              {tagset === 'ud' && <small className="pos-feats">{t.feats}</small>}
            </div>
          ))}
        </div>

        <p className="muted" style={{ marginTop: 10 }}>
          {curSent.note} UD factors <code>P(POS, features) = P(POS) · P(features | POS)</code> so morphologically rich languages don’t explode the tagset.
        </p>
      </div>

      <div className="card">
        <h3>Viterbi Trellis: “drag a stick behind in the forest”</h3>
        <p className="muted">
          Instead of trying all <code>|T|ⁿ</code> tag sequences, Viterbi keeps only the best path into each tag at step <code>i</code>,
          running in <code>O(n |T|²)</code> time.
        </p>

        <div className="btn-row">
          <button className="btn small" onClick={() => stepViterbi(1)}>↺ Reset</button>
          <button className="btn primary small" onClick={() => stepViterbi(vStep + 1)} disabled={vStep >= V_WORDS.length}>
            Step → ({vStep}/{V_WORDS.length})
          </button>
          <button className="btn small" onClick={() => stepViterbi(V_WORDS.length)}>⚡ Run all</button>
        </div>

        <div className="dp-wrap">
          <table className="dp-table viterbi-table">
            <thead>
              <tr>
                <th>Tag \ Word</th>
                {V_WORDS.map((w, i) => (
                  <th key={i} className={i < vStep ? 'active-col' : 'dim-col'}>{w}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {V_TAGS.map((tag) => (
                <tr key={tag}>
                  <th>{tag}</th>
                  {V_WORDS.map((_, i) => {
                    const cell = viterbi.cols[i][tag]
                    const isWinner = vStep === V_WORDS.length && viterbi.path[i] === tag
                    const visible = i < vStep
                    return (
                      <td key={i} className={`${isWinner ? 'on-path' : ''} ${!visible ? 'dim-col' : ''}`}>
                        {visible ? (
                          <>
                            <div>{cell.prob.toExponential(1)}</div>
                            {cell.prev && <small>← {cell.prev}</small>}
                          </>
                        ) : (
                          '·'
                        )}
                      </td>
                    )
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {vStep === V_WORDS.length && (
          <div className="tk-row" style={{ marginTop: 12 }}>
            {V_WORDS.map((w, i) => (
              <span key={i} className="tk" style={{ '--c': '#5cff9d' }}>
                {w} / <b>{viterbi.path[i]}</b>
              </span>
            ))}
          </div>
        )}
        <p className="mission-hint">🎯 Mission: step through all {V_WORDS.length} words of the Viterbi trellis (+20 XP).</p>
      </div>

      <div className="card">
        <h3>Brill Transformation-Based Tagger (from lab4.py)</h3>
        <p className="muted">
          Start with a fast baseline tagger, then apply ordered <b>contextual patch rules</b>:
          <code> OLD_TAG → NEW_TAG if CONDITION</code>.
        </p>

        <div className="pos-row">
          {brillTokens.map((t, i) => {
            const ok = t.tag === t.gold
            return (
              <div key={i} className="pos-tok" style={{ '--c': ok ? '#5cff9d' : '#ff6b7a' }}>
                <b>{t.w}</b>
                <span className="pos-tag">{t.tag}</span>
                <small className="pos-feats">{ok ? '✓' : `gold: ${t.gold}`}</small>
              </div>
            )
          })}
        </div>

        <p style={{ marginTop: 10 }}>
          Accuracy: <b className={brillAcc === 100 ? 'green' : 'yellow'}>{brillAcc}%</b>
        </p>

        <div className="brill-rules">
          {BRILL_RULES.map((r) => {
            const on = appliedRules.includes(r.id)
            return (
              <button key={r.id} className={`btn small toggle ${on ? 'on' : ''}`} onClick={() => toggleRule(r.id)} title={r.desc}>
                {on ? '✓ ' : '+ '}<code>{r.label}</code>
              </button>
            )
          })}
        </div>
        <p className="mission-hint">🎯 Mission: apply all 3 Brill rules to reach 100% accuracy (+15 XP).</p>
      </div>
    </Section>
  )
}
