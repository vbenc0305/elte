import React, { useState } from 'react'
import { Section, Callout, Tabs } from '../ui.jsx'
import { useMission } from '../xp.jsx'

const HUNSPELL_SAMPLES = {
  hu: [
    {
      word: 'házakban',
      spell: true,
      stem: ['ház'],
      analyze: ['st:ház fl:Plural fl:Inessive'],
      hyph: ['há', 'zak', 'ban'],
      note: 'Valid Hungarian noun: stem + plural (-ak) + inessive (-ban).',
    },
    {
      word: 'rendőr',
      spell: true,
      stem: ['rendőr'],
      analyze: ['st:rendőr (rend + őr)'],
      hyph: ['rend', 'őr'],
      note: 'Hyphenation vs. syllabification: compound boundary splits rend + őr, NOT ren-dőr!',
    },
    {
      word: 'számítógéppel',
      spell: true,
      stem: ['számítógép'],
      analyze: ['st:számítógép fl:Instrumental (-vel → -pel)'],
      hyph: ['szá', 'mí', 'tó', 'gép', 'pel'],
      note: 'Assimilating -val/-vel doubles the final consonant p → -pel.',
    },
    {
      word: 'házakbann',
      spell: false,
      stem: [],
      analyze: [],
      suggest: ['házakban', 'házaknak', 'házakból'],
      hyph: ['há', 'zak', 'bann'],
      note: 'Unknown form! Hunspell flags it ✗ and proposes edit-distance neighbours.',
    },
  ],
  en: [
    {
      word: 'running',
      spell: true,
      stem: ['run'],
      analyze: ['st:run fl:G'],
      hyph: ['run', 'ning'],
      note: 'Regular doubling of final consonant before -ing.',
    },
    {
      word: 'runned',
      spell: false,
      stem: [],
      analyze: [],
      suggest: ['runner', 'ruined', 'tuned'],
      hyph: ['run', 'ned'],
      note: 'Over-regularised past tense: Hunspell rejects it, and irregular "ran" is too far away!',
    },
    {
      word: 'table',
      spell: true,
      stem: ['t', 'table'],
      analyze: ['st:t fl:B', 'st:table'],
      hyph: ['ta', 'ble'],
      note: 'Famous lab4.py quirk! Hunspell’s English dictionary analyses "table" as t + -able (fl:B) as well as the noun "table".',
    },
    {
      word: 'colour',
      spell: false,
      stem: [],
      analyze: [],
      suggest: ['color', 'colloquy', 'colon'],
      hyph: ['co', 'lour'],
      note: 'In en_US dictionary, British "colour" is flagged ✗ and corrected to "color".',
    },
  ],
  de: [
    {
      word: 'Häusern',
      spell: true,
      stem: ['Haus', 'haus'],
      analyze: ['st:Haus fl:DatPl (umlaut a→ä + -ern)'],
      hyph: ['Häu', 'sern'],
      note: 'German umlaut stem change: linguistic root is Haus, even though the surface says Häus-.',
    },
    {
      word: 'ging',
      spell: true,
      stem: ['gehen'],
      analyze: ['st:gehen fl:PastInd'],
      hyph: ['ging'],
      note: 'Suppletive irregular verb (gehen → ging): requires explicit lexicon mapping.',
    },
    {
      word: 'Donaudampfschiff',
      spell: true,
      stem: ['Donau', 'Dampf', 'Schiff'],
      analyze: ['pa:Donau pa:dampf st:Schiff'],
      hyph: ['Do', 'nau', 'dampf', 'schiff'],
      note: 'Compound word (Danube steamboat) recognised via Hunspell compound flags.',
    },
    {
      word: 'Fuss',
      spell: false,
      stem: [],
      analyze: [],
      suggest: ['Fuß', 'Fluss', 'Kuss'],
      hyph: ['Fuss'],
      note: 'Swiss German "Fuss" is rejected by standard de_DE dictionary (expects "Fuß").',
    },
    {
      word: 'Arbeitzimmer',
      spell: false,
      stem: [],
      analyze: [],
      suggest: ['Arbeitszimmer'],
      hyph: ['Ar', 'beit', 'zim', 'mer'],
      note: 'Missing linking -s- (Fugenelement) between Arbeit and Zimmer!',
    },
  ],
}

function inflectCustomHu(word, model) {
  const clean = word.trim() || 'blalavaluta'
  if (model === 'valuta') {
    const base = clean.endsWith('a') ? `${clean.slice(0, -1)}á` : clean
    return [
      `${clean} (Nom Sg)`,
      `${base}k (Plural)`,
      `${base}ban (in ...)`,
      `${base}itoknak (to your pl. ...)`,
    ]
  }
  if (model === 'kert') {
    return [
      `${clean} (Nom Sg)`,
      `${clean}ek (Plural)`,
      `${clean}ben (in ...)`,
      `${clean}hez (to ...)`,
    ]
  }
  return [
    `${clean} (Nom Sg)`,
    `${clean}ak (Plural)`,
    `${clean}ban (in ...)`,
    `${clean}hoz (to ...)`,
  ]
}

export function HunspellLab() {
  const mission = useMission()
  const [lang, setLang] = useState('hu')
  const [wordIdx, setWordIdx] = useState(0)
  const [seenLangs, setSeenLangs] = useState(() => new Set(['hu']))
  const [customNoun, setCustomNoun] = useState('blalavaluta')
  const [affixModel, setAffixModel] = useState('valuta')
  const [added, setAdded] = useState(false)

  const list = HUNSPELL_SAMPLES[lang]
  const cur = list[wordIdx] || list[0]

  const switchLang = (l) => {
    setLang(l)
    setWordIdx(0)
    const next = new Set(seenLangs)
    next.add(l)
    setSeenLangs(next)
    if (next.size >= 2 && added) mission('w4-hunspell')
  }

  const teachWord = () => {
    setAdded(true)
    if (seenLangs.size >= 2) mission('w4-hunspell')
  }

  return (
    <Section
      id="hunspell"
      num="02"
      emoji="📖"
      title="Hunspell, affixes &amp; hyphenation"
      tagline="Dictionary + affix rules compress millions of inflections into a fast finite-state model."
    >
      <div className="card">
        <h3>Multi-language Hunspell inspector (from lab4.py)</h3>
        <Tabs
          tabs={[
            { id: 'hu', emoji: '🇭🇺', label: 'Hungarian (hu_HU)' },
            { id: 'en', emoji: '🇬🇧', label: 'English (en_US)' },
            { id: 'de', emoji: '🇩🇪', label: 'German (de_DE)' },
          ]}
          active={lang}
          onChange={switchLang}
        />

        <div className="btn-row">
          {list.map((item, i) => (
            <button
              key={item.word}
              className={`btn small toggle ${wordIdx === i ? 'on' : ''}`}
              onClick={() => setWordIdx(i)}
            >
              {item.word} {item.spell ? '✓' : '✗'}
            </button>
          ))}
        </div>

        <div className="hun-grid">
          <div className="mini">
            <b>spell("{cur.word}")</b>
            <span className={cur.spell ? 'pill good' : 'pill bad'}>
              {cur.spell ? '✓ True (in lexicon/affixes)' : '✗ False (unknown)'}
            </span>
          </div>
          <div className="mini">
            <b>stem()</b>
            <span>{cur.stem.length ? cur.stem.map((s) => <code key={s}>{s}</code>) : '—'}</span>
          </div>
          <div className="mini">
            <b>analyze()</b>
            <span>{cur.analyze.length ? cur.analyze.map((a) => <code key={a}>{a}</code>) : '—'}</span>
          </div>
          <div className="mini">
            <b>hyphenate()</b>
            <span>{cur.hyph.join(' · ')}</span>
          </div>
        </div>

        {cur.suggest && (
          <p style={{ marginTop: 10 }}>
            <b>suggest():</b> {cur.suggest.map((s) => <code key={s} style={{ marginRight: 6 }}>{s}</code>)}
          </p>
        )}
        <Callout kind="tip" title="What’s happening here?">
          {cur.note}
        </Callout>
      </div>

      <div className="card">
        <h3>Teach Hunspell a brand-new word: <code>add_with_affix()</code></h3>
        <p className="muted">
          In <code>lab4.py</code>, <code>blalavaluta</code> is rejected by Hunspell — until you call{' '}
          <code>h_hu.add_with_affix('blalavaluta', 'valuta')</code>. Suddenly Hunspell knows all its inflections!
        </p>
        <div className="duo">
          <div>
            <span className="field-label">Invent a Hungarian noun</span>
            <input value={customNoun} onChange={(e) => setCustomNoun(e.target.value)} spellCheck="false" />
          </div>
          <div>
            <span className="field-label">Borrow affix paradigm from</span>
            <div className="btn-row" style={{ marginTop: 6 }}>
              {['valuta', 'ház', 'kert'].map((m) => (
                <button key={m} className={`btn small toggle ${affixModel === m ? 'on' : ''}`} onClick={() => setAffixModel(m)}>
                  {m}
                </button>
              ))}
            </div>
          </div>
        </div>
        <button className="btn primary" onClick={teachWord}>
          ✨ Run add_with_affix('{customNoun || 'blalavaluta'}', '{affixModel}')
        </button>
        {added && (
          <div className="tk-row" style={{ marginTop: 12 }}>
            {inflectCustomHu(customNoun, affixModel).map((f) => (
              <span key={f} className="tk" style={{ '--c': '#5cff9d' }}>{f}</span>
            ))}
          </div>
        )}
        <p className="mission-hint">🎯 Mission: switch to at least 2 languages AND run <code>add_with_affix()</code> (+15 XP).</p>
      </div>
    </Section>
  )
}

/* ------------------------------------------------------------------ Section 03: Morphology & Morfessor */

const LANG_TYPES = [
  {
    id: 'analytic',
    title: 'Analytic (English, Mandarin)',
    ex: 'the + cat + s   |   will + go',
    desc: 'Few inflections; grammatical roles are expressed by word order and helper words (prepositions, auxiliaries).',
  },
  {
    id: 'agglutinative',
    title: 'Agglutinative (Hungarian, Turkish, Finnish)',
    ex: 'ház + ak + ban  (house + PL + in)',
    desc: 'Many suffixes stacked in clear, regular boundaries — one morpheme per feature. Causes severe n-gram sparsity!',
  },
  {
    id: 'fusional',
    title: 'Fusional (Russian, Latin, Spanish)',
    ex: 'дом → дом-а́х  (Prep + Pl fused)',
    desc: 'Single affixes fuse multiple grammatical features (case + number + gender) and often alter the stem.',
  },
  {
    id: 'polysynthetic',
    title: 'Polysynthetic (Inuktitut)',
    ex: 'tusaatsiarunnanngittualuujunga',
    desc: 'Entire sentences (subject, verb, object, negation, tense) packed into a single giant word.',
  },
  {
    id: 'nonconcat',
    title: 'Non-concatenative (Arabic, Hebrew)',
    ex: 'k-t-b → kataba (wrote), kitaab (book), maktub (written)',
    desc: 'Consonant root + vowel template interleaved! Simple substring splitting cannot capture this.',
  },
]

const SEG_EXAMPLES = [
  {
    word: 'unbelievable',
    bpe: ['un', 'bel', 'iev', 'able'],
    morfessor: ['un', 'believ', 'e', 'able'],
    ling: ['un-', 'believe', '-able'],
    note: 'BPE merges frequent chunks ("bel", "iev"). Morfessor finds reusable morphemes via compression.',
  },
  {
    word: 'running',
    bpe: ['runn', 'ing'],
    morfessor: ['run', 'ning'],
    ling: ['run', '+ing'],
    note: 'Notice how BPE keeps "runn" together because "runn" is frequent in the training corpus.',
  },
  {
    word: 'fejetlenség',
    bpe: ['fej', 'et', 'len', 'ség'],
    morfessor: ['fej', 'etlen', 'ség'],
    ling: ['fej', '+etlen (priv.)', '+ség (nom.)'],
    note: 'In agglutinative languages, linguistically informed segmentation improves perplexity & agreement.',
  },
  {
    word: 'megfigyelhetősége',
    bpe: ['meg', 'figy', 'el', 'het', 'ő', 'ség', 'e'],
    morfessor: ['meg', 'figyel', 'hető', 'ség', 'e'],
    ling: ['meg+', 'figyel', '+hető', '+ség', '+e'],
    note: '5 morphemes in one word: prefix + verb + modal + nominaliser + 3Sg possessive!',
  },
]

export function MorphLab() {
  const mission = useMission()
  const [typeId, setTypeId] = useState('agglutinative')
  const [unlockSide, setUnlockSide] = useState('A')
  const [segIdx, setSegIdx] = useState(0)
  const [seenSegs, setSeenSegs] = useState(() => new Set([0]))
  const [mdlSplit, setMdlSplit] = useState(50) // 0 = chars, 50 = morfessor, 100 = whole words

  const curType = LANG_TYPES.find((t) => t.id === typeId)
  const curSeg = SEG_EXAMPLES[segIdx]

  // U-shaped MDL curve values
  const lexCost = Math.round(15 + (mdlSplit / 100) * 180)
  const corpusCost = Math.round(190 - (mdlSplit / 100) * 155 + Math.pow((mdlSplit - 50) / 18, 2) * 4)
  const totalCost = lexCost + corpusCost

  const pickSeg = (i) => {
    setSegIdx(i)
    const next = new Set(seenSegs)
    next.add(i)
    setSeenSegs(next)
    if (next.size >= 3 && Math.abs(mdlSplit - 50) <= 15) mission('w4-mdl')
  }

  const onSlideMdl = (val) => {
    setMdlSplit(val)
    if (seenSegs.size >= 3 && Math.abs(val - 50) <= 15) mission('w4-mdl')
  }

  return (
    <Section
      id="morph"
      num="03"
      emoji="🧬"
      title="Morphological typology &amp; splitting"
      tagline="BPE optimises frequency; Morfessor optimises compression (MDL); FSTs follow grammar."
    >
      <div className="card">
        <h3>How languages build words</h3>
        <div className="btn-row">
          {LANG_TYPES.map((t) => (
            <button key={t.id} className={`btn small toggle ${typeId === t.id ? 'on' : ''}`} onClick={() => setTypeId(t.id)}>
              {t.title.split(' (')[0]}
            </button>
          ))}
        </div>
        <div className="mystery">
          <b>{curType.title}</b>
          <p style={{ margin: '6px 0' }}><code>{curType.ex}</code></p>
          <p className="muted">{curType.desc}</p>
        </div>

        <h4>Structural ambiguity: "unlockable"</h4>
        <div className="btn-row">
          <button className={`btn small toggle ${unlockSide === 'A' ? 'on' : ''}`} onClick={() => setUnlockSide('A')}>
            [un + [lock + able]]
          </button>
          <button className={`btn small toggle ${unlockSide === 'B' ? 'on' : ''}`} onClick={() => setUnlockSide('B')}>
            [[un + lock] + able]
          </button>
        </div>
        <p className="muted">
          {unlockSide === 'A'
            ? 'Meaning A: "not able to be locked" (e.g. a broken door). Here un- attaches to the adjective lockable.'
            : 'Meaning B: "able to be unlocked" (e.g. a secret level). Here -able attaches to the verb unlock.'}
        </p>
      </div>

      <div className="card">
        <h3>BPE vs. Morfessor (MDL) vs. Linguistic Morphemes</h3>
        <div className="btn-row">
          {SEG_EXAMPLES.map((s, i) => (
            <button key={s.word} className={`btn small toggle ${segIdx === i ? 'on' : ''}`} onClick={() => pickSeg(i)}>
              {s.word} {seenSegs.has(i) ? '✓' : ''}
            </button>
          ))}
        </div>

        <div className="seg-compare">
          <div>
            <span className="field-label">BPE (frequency bias)</span>
            <div className="tk-row">
              {curSeg.bpe.map((p, i) => <span key={i} className="tk" style={{ '--c': '#ffd23f' }}>{p}</span>)}
            </div>
          </div>
          <div>
            <span className="field-label">Morfessor (MDL compression bias)</span>
            <div className="tk-row">
              {curSeg.morfessor.map((p, i) => <span key={i} className="tk" style={{ '--c': '#36e2ff' }}>{p}</span>)}
            </div>
          </div>
          <div>
            <span className="field-label">Linguistic / FST (grammar bias)</span>
            <div className="tk-row">
              {curSeg.ling.map((p, i) => <span key={i} className="tk" style={{ '--c': '#5cff9d' }}>{p}</span>)}
            </div>
          </div>
        </div>
        <p className="muted">{curSeg.note}</p>

        <h4>Minimum Description Length (MDL) Balance</h4>
        <p className="muted">
          Morfessor minimises <code>L(Lexicon) + L(Corpus | Lexicon)</code>. Too few units → huge corpus encoding; too many units → huge lexicon!
        </p>
        <input
          type="range"
          min={0}
          max={100}
          value={mdlSplit}
          onChange={(e) => onSlideMdl(Number(e.target.value))}
          aria-label="Morpheme granularity"
        />
        <div className="mdl-bars">
          <div className="lang-row">
            <span>Lexicon size</span>
            <div className="bar"><div style={{ width: `${Math.min(100, lexCost / 2)}%`, background: 'var(--pink)' }} /></div>
            <span className="mono">{lexCost}</span>
            <small>{mdlSplit < 25 ? 'tiny (chars)' : mdlSplit > 75 ? 'huge (whole words)' : 'balanced'}</small>
          </div>
          <div className="lang-row">
            <span>Corpus length</span>
            <div className="bar"><div style={{ width: `${Math.min(100, corpusCost / 2.2)}%`, background: 'var(--cyan)' }} /></div>
            <span className="mono">{corpusCost}</span>
            <small>{mdlSplit < 25 ? 'long sequences' : 'compact'}</small>
          </div>
          <div className="lang-row top">
            <span>Total MDL cost</span>
            <div className="bar"><div style={{ width: `${Math.min(100, totalCost / 3.5)}%`, background: Math.abs(mdlSplit - 50) <= 15 ? 'var(--green)' : 'var(--yellow)' }} /></div>
            <span className="mono">{totalCost}</span>
            <small>{Math.abs(mdlSplit - 50) <= 15 ? '🎯 sweet spot!' : 'suboptimal'}</small>
          </div>
        </div>
        <p className="mission-hint">🎯 Mission: inspect 3 words above and tune the MDL slider into the sweet spot (+15 XP).</p>
      </div>
    </Section>
  )
}
