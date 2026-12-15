import React, { useMemo, useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'

const SR_PRESETS = [
  {
    id: 'john_apples',
    title: 'John buys fresh apples',
    words: ['John', 'buys', 'fresh', 'apples'],
    steps: [
      { action: 'INITIAL', stack: ['ROOT'], buffer: ['John', 'buys', 'fresh', 'apples'], arcs: [], desc: 'Initial configuration: ROOT on stack, all tokens in buffer.' },
      { action: 'SHIFT', stack: ['ROOT', 'John'], buffer: ['buys', 'fresh', 'apples'], arcs: [], desc: 'Shift "John" from buffer to stack.' },
      { action: 'SHIFT', stack: ['ROOT', 'John', 'buys'], buffer: ['fresh', 'apples'], arcs: [], desc: 'Shift "buys" from buffer to stack.' },
      { action: 'LEFT-ARC (nsubj)', stack: ['ROOT', 'buys'], buffer: ['fresh', 'apples'], arcs: [{ head: 'buys', dep: 'John', rel: 'nsubj' }], desc: 'Assert buys → John (nsubj) and pop John.' },
      { action: 'SHIFT', stack: ['ROOT', 'buys', 'fresh'], buffer: ['apples'], arcs: [{ head: 'buys', dep: 'John', rel: 'nsubj' }], desc: 'Shift "fresh" to stack.' },
      { action: 'SHIFT', stack: ['ROOT', 'buys', 'fresh', 'apples'], buffer: [], arcs: [{ head: 'buys', dep: 'John', rel: 'nsubj' }], desc: 'Shift "apples" to stack.' },
      { action: 'LEFT-ARC (amod)', stack: ['ROOT', 'buys', 'apples'], buffer: [], arcs: [{ head: 'buys', dep: 'John', rel: 'nsubj' }, { head: 'apples', dep: 'fresh', rel: 'amod' }], desc: 'Assert apples → fresh (amod) and pop fresh.' },
      { action: 'RIGHT-ARC (obj)', stack: ['ROOT', 'buys'], buffer: [], arcs: [{ head: 'buys', dep: 'John', rel: 'nsubj' }, { head: 'apples', dep: 'fresh', rel: 'amod' }, { head: 'buys', dep: 'apples', rel: 'obj' }], desc: 'Assert buys → apples (obj) and pop apples.' },
      { action: 'RIGHT-ARC (root)', stack: ['ROOT'], buffer: [], arcs: [{ head: 'buys', dep: 'John', rel: 'nsubj' }, { head: 'apples', dep: 'fresh', rel: 'amod' }, { head: 'buys', dep: 'apples', rel: 'obj' }, { head: 'ROOT', dep: 'buys', rel: 'root' }], desc: 'Assert ROOT → buys (root) and finish!' },
    ],
  },
  {
    id: 'scientist_papers',
    title: 'The scientist published papers',
    words: ['The', 'scientist', 'published', 'papers'],
    steps: [
      { action: 'INITIAL', stack: ['ROOT'], buffer: ['The', 'scientist', 'published', 'papers'], arcs: [], desc: 'Start with ROOT in stack.' },
      { action: 'SHIFT', stack: ['ROOT', 'The'], buffer: ['scientist', 'published', 'papers'], arcs: [], desc: 'Shift "The".' },
      { action: 'SHIFT', stack: ['ROOT', 'The', 'scientist'], buffer: ['published', 'papers'], arcs: [], desc: 'Shift "scientist".' },
      { action: 'LEFT-ARC (det)', stack: ['ROOT', 'scientist'], buffer: ['published', 'papers'], arcs: [{ head: 'scientist', dep: 'The', rel: 'det' }], desc: 'Assert scientist → The (det) and pop The.' },
      { action: 'SHIFT', stack: ['ROOT', 'scientist', 'published'], buffer: ['papers'], arcs: [{ head: 'scientist', dep: 'The', rel: 'det' }], desc: 'Shift "published".' },
      { action: 'LEFT-ARC (nsubj)', stack: ['ROOT', 'published'], buffer: ['papers'], arcs: [{ head: 'scientist', dep: 'The', rel: 'det' }, { head: 'published', dep: 'scientist', rel: 'nsubj' }], desc: 'Assert published → scientist (nsubj) and pop scientist.' },
      { action: 'SHIFT', stack: ['ROOT', 'published', 'papers'], buffer: [], arcs: [{ head: 'scientist', dep: 'The', rel: 'det' }, { head: 'published', dep: 'scientist', rel: 'nsubj' }], desc: 'Shift "papers".' },
      { action: 'RIGHT-ARC (obj)', stack: ['ROOT', 'published'], buffer: [], arcs: [{ head: 'scientist', dep: 'The', rel: 'det' }, { head: 'published', dep: 'scientist', rel: 'nsubj' }, { head: 'published', dep: 'papers', rel: 'obj' }], desc: 'Assert published → papers (obj) and pop papers.' },
      { action: 'RIGHT-ARC (root)', stack: ['ROOT'], buffer: [], arcs: [{ head: 'scientist', dep: 'The', rel: 'det' }, { head: 'published', dep: 'scientist', rel: 'nsubj' }, { head: 'published', dep: 'papers', rel: 'obj' }, { head: 'ROOT', dep: 'published', rel: 'root' }], desc: 'Assert ROOT → published (root).' },
    ],
  },
]

// Evaluation Arena sentences
const EVAL_SAMPLE = [
  { id: 1, word: 'The', goldHead: 2, goldRel: 'det', predHead: 2, predRel: 'det' },
  { id: 2, word: 'student', goldHead: 3, goldRel: 'nsubj', predHead: 3, predRel: 'nsubj' },
  { id: 3, word: 'read', goldHead: 0, goldRel: 'root', predHead: 0, predRel: 'root' },
  { id: 4, word: 'the', goldHead: 5, goldRel: 'det', predHead: 5, predRel: 'det' },
  { id: 5, word: 'book', goldHead: 3, goldRel: 'obj', predHead: 3, predRel: 'obj' },
  { id: 6, word: 'with', goldHead: 3, goldRel: 'case', predHead: 5, predRel: 'case' }, // Attachment mistake! Attached to book instead of read
  { id: 7, word: 'interest', goldHead: 3, goldRel: 'obl', predHead: 5, predRel: 'nmod' }, // Head and label mistake
]

export function ParserPlayground() {
  const mission = useMission()
  const [srIdx, setSrIdx] = useState(0)
  const [stepIdx, setStepIdx] = useState(0)
  const [evalTokens, setEvalTokens] = useState(EVAL_SAMPLE)

  const curSr = SR_PRESETS[srIdx]
  const curStep = curSr.steps[stepIdx] || curSr.steps[0]

  const setSrStep = (next) => {
    const clamped = Math.max(0, Math.min(curSr.steps.length - 1, next))
    setStepIdx(clamped)
    if (clamped === curSr.steps.length - 1) {
      mission('w5-shift-reduce')
    }
  }

  const toggleEvalHead = (tokId, newHead) => {
    const next = evalTokens.map((t) => (t.id === tokId ? { ...t, predHead: newHead } : t))
    setEvalTokens(next)
    mission('w5-eval')
  }

  const toggleEvalRel = (tokId, newRel) => {
    const next = evalTokens.map((t) => (t.id === tokId ? { ...t, predRel: newRel } : t))
    setEvalTokens(next)
    mission('w5-eval')
  }

  // Compute UAS and LAS
  const uasCount = evalTokens.filter((t) => t.predHead === t.goldHead).length
  const lasCount = evalTokens.filter((t) => t.predHead === t.goldHead && t.predRel === t.goldRel).length
  const uasPct = Math.round((uasCount / evalTokens.length) * 100)
  const lasPct = Math.round((lasCount / evalTokens.length) * 100)

  return (
    <Section
      id="parser"
      num="04"
      emoji="🥞"
      title="Shift-Reduce Transition Parsing &amp; Evaluation"
      tagline="Linear O(n) parsing with Stack &amp; Buffer, Arc-Standard actions, and LAS / UAS metrics."
    >
      <div className="card">
        <h3>Arc-Standard Shift-Reduce Transition Parser</h3>
        <p className="muted">
          Transition-based parsers process sentences in strictly <b>2n actions</b> (O(n) time).
          At each step, a neural classifier looks at the top stack elements and first buffer words to predict:
          <code> SHIFT</code>, <code>LEFT-ARC(label)</code>, or <code>RIGHT-ARC(label)</code>.
        </p>

        <div className="btn-row">
          {SR_PRESETS.map((p, i) => (
            <button
              key={p.id}
              className={`btn small toggle ${srIdx === i ? 'on' : ''}`}
              onClick={() => {
                setSrIdx(i)
                setStepIdx(0)
              }}
            >
              “{p.title}”
            </button>
          ))}
        </div>

        <div className="sr-machine" style={{ marginTop: 14 }}>
          <div className="btn-row">
            <button className="btn small" onClick={() => setSrStep(0)}>↺ Reset</button>
            <button
              className="btn primary small"
              onClick={() => setSrStep(stepIdx + 1)}
              disabled={stepIdx >= curSr.steps.length - 1}
            >
              Step Action → ({stepIdx + 1}/{curSr.steps.length})
            </button>
            <button className="btn small" onClick={() => setSrStep(curSr.steps.length - 1)}>
              ⚡ Run to Completion
            </button>
          </div>

          <div className="sr-action-banner" style={{ marginTop: 12 }}>
            <span className="badge" style={{ background: 'var(--pink)', color: '#0b0b1a', fontSize: '0.85rem' }}>
              Action #{stepIdx}: {curStep.action}
            </span>
            <span className="sr-desc">{curStep.desc}</span>
          </div>

          <div className="grid-2" style={{ marginTop: 14 }}>
            {/* Stack Visualizer */}
            <div className="card flat sr-card">
              <h4>🥞 STACK (Last-In First-Out)</h4>
              <p className="small-note muted">Words currently being held for dependency linking.</p>
              <div className="sr-pill-row">
                {curStep.stack.map((w, idx) => (
                  <span key={idx} className={`sr-pill ${idx === curStep.stack.length - 1 ? 'top-pill' : ''}`}>
                    {w} {idx === curStep.stack.length - 1 && <small>(TOP)</small>}
                  </span>
                ))}
              </div>
            </div>

            {/* Buffer Visualizer */}
            <div className="card flat sr-card">
              <h4>📦 BUFFER (Upcoming Words)</h4>
              <p className="small-note muted">Words waiting to be shifted onto the stack.</p>
              <div className="sr-pill-row">
                {curStep.buffer.length === 0 ? (
                  <span className="muted" style={{ fontStyle: 'italic' }}>[Buffer Empty]</span>
                ) : (
                  curStep.buffer.map((w, idx) => (
                    <span key={idx} className={`sr-pill ${idx === 0 ? 'head-pill' : ''}`}>
                      {w} {idx === 0 && <small>(NEXT)</small>}
                    </span>
                  ))
                )}
              </div>
            </div>
          </div>

          {/* Arcs Built So Far */}
          <div className="card flat" style={{ marginTop: 12 }}>
            <h4>🔗 Constructed Dependency Arcs ({curStep.arcs.length})</h4>
            <div className="pos-row">
              {curStep.arcs.length === 0 ? (
                <span className="muted small-note">No arcs formed yet.</span>
              ) : (
                curStep.arcs.map((a, i) => (
                  <div key={i} className="pos-tok" style={{ '--c': '#5cff9d' }}>
                    <b>{a.head}</b>
                    <span className="pos-tag">──({a.rel})──▶</span>
                    <small className="pos-feats">{a.dep}</small>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>

        <p className="mission-hint">
          🎯 Mission: Step through all transitions of the Shift-Reduce parser until the sentence is complete (+20 XP).
        </p>
      </div>

      <div className="card">
        <h3>Parser Evaluation: UAS vs. LAS Attachment Scores</h3>
        <p className="muted">
          How do we grade dependency parsers? Standard academic metrics are:
          <br />
          • <b>UAS (Unlabeled Attachment Score)</b>: Percentage of words assigned the correct head parent.
          <br />
          • <b>LAS (Labeled Attachment Score)</b>: Percentage of words assigned BOTH the correct head AND correct dependency relation label!
        </p>

        <div className="score-scoreboard" style={{ marginTop: 14 }}>
          <div className="score-box uas-box">
            <span className="score-title">UAS (Unlabeled)</span>
            <b className="score-val">{uasPct}%</b>
            <span className="score-count">{uasCount} / {evalTokens.length} heads correct</span>
          </div>
          <div className="score-box las-box">
            <span className="score-title">LAS (Labeled)</span>
            <b className="score-val">{lasPct}%</b>
            <span className="score-count">{lasCount} / {evalTokens.length} head+label correct</span>
          </div>
        </div>

        <div className="table-wrap" style={{ marginTop: 14 }}>
          <table className="mini-table eval-table">
            <thead>
              <tr>
                <th>Word</th>
                <th>Gold Head</th>
                <th>Predicted Head</th>
                <th>Gold Rel</th>
                <th>Predicted Rel</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {evalTokens.map((t) => {
                const headOk = t.predHead === t.goldHead
                const relOk = t.predRel === t.goldRel
                const bothOk = headOk && relOk
                return (
                  <tr key={t.id} className={bothOk ? 'row-ok' : headOk ? 'row-warn' : 'row-err'}>
                    <td><b>{t.word}</b></td>
                    <td><code>#{t.goldHead}</code></td>
                    <td>
                      <select
                        value={t.predHead}
                        onChange={(e) => toggleEvalHead(t.id, Number(e.target.value))}
                        className="small-select"
                      >
                        {[0, 1, 2, 3, 4, 5, 6, 7].map((h) => (
                          <option key={h} value={h}>#{h}</option>
                        ))}
                      </select>
                    </td>
                    <td><span className="badge">{t.goldRel}</span></td>
                    <td>
                      <select
                        value={t.predRel}
                        onChange={(e) => toggleEvalRel(t.id, e.target.value)}
                        className="small-select"
                      >
                        {['root', 'nsubj', 'obj', 'det', 'case', 'obl', 'nmod', 'amod'].map((r) => (
                          <option key={r} value={r}>{r}</option>
                        ))}
                      </select>
                    </td>
                    <td>
                      {bothOk ? (
                        <span className="green">✓ LAS &amp; UAS</span>
                      ) : headOk ? (
                        <span className="yellow">⚠️ UAS only (wrong label)</span>
                      ) : (
                        <span className="red">✗ Head attachment error</span>
                      )}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
        <p className="mission-hint">
          🎯 Mission: Fix the attachment mistakes on words #6 and #7 to reach 100% LAS score (+15 XP).
        </p>
      </div>

      <Callout kind="tip" title="Transition-Based vs. Graph-Based Parsers">
        <b>Transition-based</b> parsers (Shift-Reduce) are blazing fast (O(n)) and make greedy local decisions.
        <b> Graph-based</b> parsers (e.g. Dozat &amp; Manning’s Biaffine Parser) score all n² possible directed edges globally
        and run Maximum Spanning Tree algorithms (Chu–Liu–Edmonds) to avoid greedy local traps, reaching ~94–96% LAS!
      </Callout>
    </Section>
  )
}
