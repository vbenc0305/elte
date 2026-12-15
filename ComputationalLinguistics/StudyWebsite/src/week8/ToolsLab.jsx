import React, { useState } from 'react'
import { Section, Callout } from '../ui.jsx'
import { useMission } from '../xp.jsx'

const SCENARIOS = [
  {
    id: 'solo',
    emoji: '🧑‍🎓',
    title: 'Solo thesis · 500 sentences · no server',
    pick: 'Spreadsheet or a tiny custom tool + Git',
    why: 'Setup cost dominates. A custom or spreadsheet-based workflow has smoother UX and throughput at small scale, and Git versions the data for free.',
    watch: 'Enforce label constraints (drop-down validation) so invalid labels can’t be entered — they’re hard to correct later.',
  },
  {
    id: 'team',
    emoji: '👩‍🏫',
    title: '6 trained annotators · IT staff · a server · spans & relations',
    pick: 'Label Studio · doccano · brat · INCEpTION',
    why: 'These tools are designed for scale: multi-user projects, span/relation editors, adjudication views and export formats.',
    watch: 'Check which metadata the export keeps (annotator ID, timestamps, guideline version, label changes, reviewer comments).',
  },
  {
    id: 'gdpr',
    emoji: '🏥',
    title: 'Clinical notes with patient data (GDPR)',
    pick: 'Self-hosted tool with access control — after redaction',
    why: 'Ask: does the data contain sensitive information? Where is it stored? Who has access? Minimise personal data, redact or mask where feasible.',
    watch: 'Document consent, licensing, retention and allowed use — and check the originality of the source, as other licenses may apply.',
  },
]

const META = [
  ['annotator_id', '"ann_07"'],
  ['timestamp', '"2026-11-05T10:42:13Z"'],
  ['guideline_version', '"v1.3"'],
  ['label_history', '["OTHER", "COMPLAINT"]'],
  ['reviewer_comment', '"sarcasm → rule 2.4"'],
]

const RAW = 'Hi, I’m Anna Kovács (anna.kovacs@example.hu). Call me on +36 30 123 4567. My card 4929 1234 5678 9010 was charged on 2026-03-14, ship it to Váci út 12, Budapest.'
const CATS = [
  { id: 'name', label: 'Names', re: /Anna Kovács/g, mask: '[PERSON]' },
  { id: 'email', label: 'E-mail', re: /[\w.+-]+@[\w-]+\.[\w.]+[a-z]/g, mask: '[EMAIL]' },
  { id: 'phone', label: 'Phone', re: /\+\d{2}(?:[ -]?\d{2,4}){3,}/g, mask: '[PHONE]' },
  { id: 'card', label: 'Card no.', re: /\b(?:\d{4}[ -]){3}\d{4}\b/g, mask: '[CARD]' },
  { id: 'date', label: 'Date', re: /\b\d{4}-\d{2}-\d{2}\b/g, mask: '[DATE]' },
  { id: 'addr', label: 'Address', re: /[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]+ út \d+/g, mask: '[ADDRESS]' },
]

function Scrubber() {
  const mission = useMission()
  const [on, setOn] = useState(() => new Set())
  const hits = CATS.flatMap((c) => [...RAW.matchAll(c.re)].map((m) => ({ s: m.index, e: m.index + m[0].length, c })))
    .sort((a, b) => a.s - b.s)
  const parts = []
  let pos = 0
  hits.forEach((h) => {
    if (h.s < pos) return
    if (h.s > pos) parts.push({ t: RAW.slice(pos, h.s) })
    parts.push({ t: RAW.slice(h.s, h.e), c: h.c })
    pos = h.e
  })
  if (pos < RAW.length) parts.push({ t: RAW.slice(pos) })

  const toggle = (id) => {
    const next = new Set(on)
    if (next.has(id)) next.delete(id)
    else next.add(id)
    setOn(next)
    if (next.size === CATS.length) mission('w8-redact')
  }

  return (
    <div className="card">
      <h3>🕶️ Privacy scrubber — mask personal data before annotation</h3>
      <p className="muted">Toggle the redaction rules. Red underlines are still exposed to every annotator and exporter.</p>
      <div className="btn-row">
        {CATS.map((c) => (
          <button key={c.id} className={`btn small toggle ${on.has(c.id) ? 'on' : ''}`} onClick={() => toggle(c.id)}>
            {on.has(c.id) ? '✓ ' : ''}{c.label}
          </button>
        ))}
      </div>
      <div className="mystery scrub">
        {parts.map((p, i) =>
          p.c ? (
            on.has(p.c.id) ? <span key={i} className="mask">{p.c.mask}</span> : <span key={i} className="exposed">{p.t}</span>
          ) : (
            <span key={i}>{p.t}</span>
          ),
        )}
      </div>
      <p className="muted small-note">
        {on.size === CATS.length
          ? '✅ Everything masked — but remember quasi-identifiers (rare job + town) can still re-identify people, and masked data still needs access control.'
          : `${CATS.length - on.size} categor${CATS.length - on.size === 1 ? 'y' : 'ies'} still exposed.`}
      </p>
      <p className="mission-hint">🎯 Mission: switch on every redaction rule (+15 XP).</p>
    </div>
  )
}

export function ToolsLab() {
  const mission = useMission()
  const [sid, setSid] = useState('solo')
  const [seen, setSeen] = useState(() => new Set(['solo']))
  const [meta, setMeta] = useState(() => new Set(['annotator_id']))
  const sc = SCENARIOS.find((s) => s.id === sid)

  const pickScenario = (id) => {
    setSid(id)
    const next = new Set(seen).add(id)
    setSeen(next)
    if (next.size === SCENARIOS.length) mission('w8-tool')
  }
  const toggleMeta = (k) => {
    const next = new Set(meta)
    if (next.has(k)) next.delete(k)
    else next.add(k)
    setMeta(next)
  }
  const rows = [['"id"', '"msg_0042"'], ['"text"', '"Great, another crash."'], ['"label"', '"COMPLAINT"'], ...META.filter(([k]) => meta.has(k)).map(([k, v]) => [`"${k}"`, v])]

  return (
    <Section
      id="tools"
      num="06"
      emoji="🛠️"
      title="Tools, exports & GDPR"
      tagline="Simplicity wins. The tool supports the process — it cannot repair a broken schema."
    >
      <div className="card">
        <h3>Which tool for which job?</h3>
        <div className="btn-row">
          {SCENARIOS.map((s) => (
            <button key={s.id} className={`btn small toggle ${sid === s.id ? 'on' : ''}`} onClick={() => pickScenario(s.id)}>
              {s.emoji} {s.title.split(' · ')[0]} {seen.has(s.id) ? '✓' : ''}
            </button>
          ))}
        </div>
        <div className="mystery">
          <b>{sc.emoji} {sc.title}</b>
          <div style={{ marginTop: 6 }}>👉 <b>{sc.pick}</b></div>
          <p className="muted">{sc.why}</p>
          <p className="muted">⚠️ {sc.watch}</p>
        </div>
        <p className="mission-hint">🎯 Mission: read all 3 scenarios (+10 XP).</p>
      </div>

      <div className="card">
        <h3>What does your export remember?</h3>
        <p className="muted">The more metadata, the better — post-mortems, adjudication and drift analysis all need provenance. Tick what the tool stores:</p>
        <div className="btn-row">
          {META.map(([k]) => (
            <button key={k} className={`btn small toggle ${meta.has(k) ? 'on' : ''}`} onClick={() => toggleMeta(k)}>{meta.has(k) ? '✓ ' : ''}{k}</button>
          ))}
        </div>
        <pre className="code">{`{\n${rows.map(([k, v]) => `  ${k}: ${v}`).join(',\n')}\n}`}</pre>
        {meta.size < META.length && <p className="muted small-note">Missing: {META.filter(([k]) => !meta.has(k)).map(([k]) => k).join(', ')} — you can’t reconstruct this later.</p>}
      </div>

      <Scrubber />

      <Callout kind="tip" title="Git is (usually) enough">
        Simple file upload on GitHub — directly or through the API — versions data and guides alike. Quality analysis with Python, pandas, scikit-learn and statsmodels can even run
        as CI with a static GitHub-Pages dashboard. In the age of vibe coding, the tool should adapt to the task, not the other way round.
      </Callout>
    </Section>
  )
}
