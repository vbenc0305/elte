import React, { useEffect, useState } from 'react'
import { XPProvider, Toasts, Confetti, useXP, levelOf, titleOf, LEVEL_STEP } from './xp.jsx'
import { Hero, Briefing } from './sections/Intro.jsx'
import { Timeline } from './sections/Timeline.jsx'
import { AsciiLab } from './sections/AsciiLab.jsx'
import { Codepages, Mojibake } from './sections/Encodings.jsx'
import { Escapes } from './sections/Escapes.jsx'
import { Utf8Explorer } from './sections/Utf8Explorer.jsx'
import { Traps } from './sections/Traps.jsx'
import { Collation } from './sections/Collation.jsx'
import { PyLab } from './sections/PyLab.jsx'
import { Study, Trophies } from './sections/Study.jsx'
import { Hero2, Briefing2 } from './week2/Intro2.jsx'
import { Foundations } from './week2/Foundations.jsx'
import { RegexLab, Backtracking } from './week2/RegexLab.jsx'
import { LexerLab } from './week2/Tokenizers.jsx'
import { SubwordLab } from './week2/Subword.jsx'
import { PyLab2, Study2, QUIZ2_LENGTH } from './week2/Wrap2.jsx'
import { Hero3, Briefing3 } from './week3/Intro3.jsx'
import { Grams } from './week3/Grams.jsx'
import { Babble } from './week3/Babble.jsx'
import { ProbLab } from './week3/ProbLab.jsx'
import { KenLM } from './week3/KenLM.jsx'
import { LangId } from './week3/LangId.jsx'
import { Colloc } from './week3/Colloc.jsx'
import { Style } from './week3/Style.jsx'
import { PyLab3, Study3, QUIZ3_LENGTH } from './week3/Wrap3.jsx'
import { Hero4, Briefing4 } from './week4/Intro4.jsx'
import { SpellLab } from './week4/SpellLab.jsx'
import { HunspellLab, MorphLab } from './week4/MorphLab.jsx'
import { LemmaLab } from './week4/LemmaLab.jsx'
import { PosLab } from './week4/PosLab.jsx'
import { PyLab4, Study4, QUIZ4_LENGTH } from './week4/Wrap4.jsx'
import { Hero5, Briefing5 } from './week5/Intro5.jsx'
import { AmbiguityLab } from './week5/AmbiguityLab.jsx'
import { GrammarTreeLab } from './week5/GrammarTreeLab.jsx'
import { ProjectivityLab } from './week5/ProjectivityLab.jsx'
import { ParserPlayground } from './week5/ParserPlayground.jsx'
import { ChunkingNerLab } from './week5/ChunkingNerLab.jsx'
import { PyLab5, Study5, QUIZ5_LENGTH } from './week5/Wrap5.jsx'

const WEEK_KEY = 'cl-week'
const loadWeek = () => {
  try {
    const w = localStorage.getItem(WEEK_KEY)
    return w === '1' ? 1 : w === '2' ? 2 : w === '3' ? 3 : w === '4' ? 4 : 5
  } catch {
    return 5
  }
}

const NAV5 = [
  ['briefing', '🧭', 'Briefing'],
  ['ambiguity', '🎭', 'Ambiguities'],
  ['tree', '🌲', 'Trees & Arcs'],
  ['projective', '⚡', 'Projectivity'],
  ['parser', '🥞', 'Shift-Reduce'],
  ['chunk', '🥪', 'Chunking & NER'],
  ['lab', '🐍', 'Python'],
  ['study', '🎯', 'Quiz'],
  ['trophies', '🏅', 'Trophies'],
]

const NAV4 = [
  ['briefing', '🧭', 'Briefing'],
  ['spell', '⌨️', 'Spell'],
  ['hunspell', '📖', 'Hunspell'],
  ['morph', '🧬', 'Morph'],
  ['lemma', '🌱', 'Lemmas'],
  ['pos', '🌲', 'POS & Viterbi'],
  ['lab', '🐍', 'Python'],
  ['study', '🎯', 'Quiz'],
  ['trophies', '🏅', 'Trophies'],
]

const NAV3 = [
  ['briefing', '🧭', 'Briefing'],
  ['grams', '🪟', 'N-grams'],
  ['babble', '🎰', 'Babble'],
  ['prob', '🎲', 'Probabilities'],
  ['kenlm', '🏎️', 'KenLM'],
  ['langid', '🕵️', 'Language ID'],
  ['colloc', '🧲', 'Collocations'],
  ['style', '🖋️', 'Stylometry'],
  ['lab', '🐍', 'Python'],
  ['study', '🎯', 'Quiz'],
  ['trophies', '🏅', 'Trophies'],
]

const NAV2 = [
  ['briefing', '🧭', 'Briefing'],
  ['why', '🧱', 'Tokens'],
  ['regex', '🧪', 'Regex'],
  ['boom', '💥', 'Backtracking'],
  ['lexer', '🛠️', 'Lexer'],
  ['subword', '🧩', 'Subwords'],
  ['lab', '🐍', 'Python'],
  ['study', '🎯', 'Quiz'],
  ['trophies', '🏅', 'Trophies'],
]

const NAV1 = [
  ['briefing', '🧭', 'Briefing'],
  ['history', '🕰️', 'History'],
  ['ascii', '🔧', 'ASCII'],
  ['codepages', '🥘', 'Codepages'],
  ['mojibake', '🧟', 'Mojibake'],
  ['escapes', '🎭', 'Escapes'],
  ['unicode', '🌍', 'Unicode'],
  ['traps', '🪤', 'Traps'],
  ['collation', '🔤', 'Sorting'],
  ['lab', '🐍', 'Python'],
  ['study', '🎯', 'Quiz'],
  ['trophies', '🏅', 'Trophies'],
]

function TopBar({ week, onWeek }) {
  const NAV = week === 1 ? NAV1 : week === 2 ? NAV2 : week === 3 ? NAV3 : week === 4 ? NAV4 : NAV5
  const { xp } = useXP()
  const level = levelOf(xp)
  const pct = ((xp % LEVEL_STEP) / LEVEL_STEP) * 100
  const [active, setActive] = useState('')

  useEffect(() => {
    const onScroll = () => {
      let cur = ''
      for (const [id] of NAV) {
        const el = document.getElementById(id)
        if (el && el.getBoundingClientRect().top < 140) cur = id
      }
      setActive(cur)
    }
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [NAV])

  return (
    <div className="topbar">
      <a href="#top" className="brand">{week === 1 ? 'Ǡ' : week === 2 ? '✂️' : week === 3 ? '🪟' : week === 4 ? '🧬' : '🌲'} <span>{week === 1 ? 'Chars Quest' : week === 2 ? 'Token Quest' : week === 3 ? 'Gram Quest' : week === 4 ? 'Morph Quest' : 'Syntax Quest'}</span></a>
      <div className="week-switch" role="group" aria-label="Choose week">
        {[1, 2, 3, 4, 5].map((w) => (
          <button key={w} className={week === w ? 'on' : ''} aria-pressed={week === w} onClick={() => onWeek(w)}>W{w}</button>
        ))}
      </div>
      <nav>
        {NAV.map(([id, emoji, label]) => (
          <a key={id} href={`#${id}`} className={active === id ? 'on' : ''} title={label}>
            <span>{emoji}</span>
            <em>{label}</em>
          </a>
        ))}
      </nav>
      <div className="xp" title={`${LEVEL_STEP - (xp % LEVEL_STEP)} XP to next level`}>
        <div className="xp-text">
          <b>Lv {level}</b> <span>{titleOf(level)}</span> · {xp} XP
        </div>
        <div className="xp-bar"><div style={{ width: `${pct}%` }} /></div>
      </div>
    </div>
  )
}

export default function App() {
  const [week, setWeek] = useState(loadWeek)
  const switchWeek = (w) => {
    setWeek(w)
    try {
      localStorage.setItem(WEEK_KEY, String(w))
    } catch {
      /* private mode */
    }
    window.scrollTo(0, 0)
  }
  useEffect(() => {
    document.title = {
      1: 'Chars & Encodings Quest — Computational Linguistics, Week 1',
      2: 'Tokenisation & Regex Quest — Computational Linguistics, Week 2',
      3: 'N-grams & Language Models Quest — Computational Linguistics, Week 3',
      4: 'Morphology, Spell & POS Quest — Computational Linguistics, Week 4',
      5: 'Syntax & Parsing Quest — Computational Linguistics, Week 5',
    }[week]
  }, [week])

  return (
    <XPProvider>
      <TopBar week={week} onWeek={switchWeek} />
      {week === 1 ? (
        <React.Fragment key="w1">
          <Hero />
          <main>
            <Briefing />
            <Timeline />
            <AsciiLab />
            <Codepages />
            <Mojibake />
            <Escapes />
            <Utf8Explorer />
            <Traps />
            <Collation />
            <PyLab />
            <Study />
            <Trophies />
          </main>
          <footer className="footer">
            <p>Built from <b>Lecture 1: Characters and Encodings</b> &amp; <code>lab1.py</code> — Computational Linguistics, ELTE.</p>
            <p className="muted">Everything runs in your browser. Progress is saved locally. <button className="linklike" onClick={() => switchWeek(2)}>Next week: tokenisation! ✂️</button></p>
          </footer>
        </React.Fragment>
      ) : week === 2 ? (
        <React.Fragment key="w2">
          <Hero2 />
          <main>
            <Briefing2 />
            <Foundations />
            <RegexLab />
            <Backtracking />
            <LexerLab />
            <SubwordLab />
            <PyLab2 />
            <Study2 />
            <Trophies week={2} num="08" quizLength={QUIZ2_LENGTH} quizPrefix="w2q" />
          </main>
          <footer className="footer">
            <p>Built from <b>Lecture 2: Tokenisation</b> &amp; <code>lab2.py</code> — Computational Linguistics, ELTE.</p>
            <p className="muted">
              Everything runs in your browser. Progress is saved locally. <button className="linklike" onClick={() => switchWeek(1)}>← Back to Week 1</button> ·{' '}
              <button className="linklike" onClick={() => switchWeek(3)}>Next week: n-grams &amp; language models 📈</button>
            </p>
          </footer>
        </React.Fragment>
      ) : week === 3 ? (
        <React.Fragment key="w3">
          <Hero3 />
          <main>
            <Briefing3 />
            <Grams />
            <Babble />
            <ProbLab />
            <KenLM />
            <LangId />
            <Colloc />
            <Style />
            <PyLab3 />
            <Study3 />
            <Trophies week={3} num="10" quizLength={QUIZ3_LENGTH} quizPrefix="w3q" />
          </main>
          <footer className="footer">
            <p>Built from <b>Lecture 3: N-grams</b>, <code>lab3.py</code> &amp; <code>corpus.arpa</code> — Computational Linguistics, ELTE.</p>
            <p className="muted">
              Everything runs in your browser. Progress is saved locally. <button className="linklike" onClick={() => switchWeek(2)}>← Back to Week 2</button> ·{' '}
              <button className="linklike" onClick={() => switchWeek(4)}>Next week: morphology &amp; POS 🧬</button>
            </p>
          </footer>
        </React.Fragment>
      ) : week === 4 ? (
        <React.Fragment key="w4">
          <Hero4 />
          <main>
            <Briefing4 />
            <SpellLab />
            <HunspellLab />
            <MorphLab />
            <LemmaLab />
            <PosLab />
            <PyLab4 />
            <Study4 />
            <Trophies week={4} num="08" quizLength={QUIZ4_LENGTH} quizPrefix="w4q" />
          </main>
          <footer className="footer">
            <p>Built from <b>Lecture 4: Spell checking, morphology &amp; POS tagging</b> &amp; <code>lab4.py</code> — Computational Linguistics, ELTE.</p>
            <p className="muted">
              Everything runs in your browser. Progress is saved locally. <button className="linklike" onClick={() => switchWeek(3)}>← Back to Week 3</button> ·{' '}
              <button className="linklike" onClick={() => switchWeek(5)}>Next week: syntax &amp; parsing 🌲</button>
            </p>
          </footer>
        </React.Fragment>
      ) : (
        <React.Fragment key="w5">
          <Hero5 />
          <main>
            <Briefing5 />
            <AmbiguityLab />
            <GrammarTreeLab />
            <ProjectivityLab />
            <ParserPlayground />
            <ChunkingNerLab />
            <PyLab5 />
            <Study5 />
            <Trophies week={5} num="08" quizLength={QUIZ5_LENGTH} quizPrefix="w5q" />
          </main>
          <footer className="footer">
            <p>Built from <b>Lecture 5: Syntax and parsing</b> &amp; <code>lab5.py</code> — Computational Linguistics, ELTE.</p>
            <p className="muted">
              Everything runs in your browser. Progress is saved locally. <button className="linklike" onClick={() => switchWeek(4)}>← Back to Week 4</button>
            </p>
          </footer>
        </React.Fragment>
      )}
      <Toasts />
      <Confetti />
    </XPProvider>
  )
}
