import { useEffect, useRef, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { api, errorMessage } from '../api';
import { SummaryView, TheoryView, WeaknessView } from '../components/LessonContent';
import { QuestionRunner } from '../components/QuestionRunner';
import { RichText } from '../components/RichText';
import { Badge, Loadable, Notice, ProgressBar } from '../components/ui';
import { useAsync, useDocumentTitle } from '../hooks';
import { exerciseBackend } from '../lib/backends';
import { LESSON_TYPE_LABEL } from '../lib/format';
import { useToasts } from '../state';
import type { GameEvents, Lesson } from '../types';

export function LessonPage() {
  const { id } = useParams();
  const lesson = useAsync((s) => api.get<Lesson>(`/lessons/${id}`, s), [id]);
  const [version, setVersion] = useState(0); // bumped after "Regenerate exercises" so the lesson view starts from a clean state
  useDocumentTitle(lesson.data?.title ?? 'Lesson');

  return (
    <Loadable state={lesson} label="Loading the lesson">
      {(l) => (
        <LessonView
          key={`${l.id}-${version}`}
          lesson={l}
          onCompleted={() => lesson.setData({ ...l, completed: true })}
          onRegenerated={(fresh) => {
            lesson.setData(fresh);
            setVersion((v) => v + 1);
          }}
        />
      )}
    </Loadable>
  );
}

function LessonView({ lesson: l, onCompleted, onRegenerated }: { lesson: Lesson; onCompleted: () => void; onRegenerated: (fresh: Lesson) => void }) {
  const { announce, push } = useToasts();
  const nav = useNavigate();
  const [solved, setSolved] = useState<Set<number>>(() => new Set(l.exercises.filter((e) => e.progress?.solved).map((e) => e.id!)));
  const [completed, setCompleted] = useState(l.completed);
  const [busy, setBusy] = useState(false);
  const [regenerating, setRegenerating] = useState(false);
  const opened = useRef(Date.now());
  const top = useRef<HTMLHeadingElement>(null);

  useEffect(() => {
    top.current?.focus({ preventScroll: false });
  }, []);

  const handleEvents = (e?: GameEvents) => {
    if (!e) return;
    announce(e);
    if (e.lesson_completed) {
      setCompleted(true);
      onCompleted();
    }
  };

  const markRead = async () => {
    setBusy(true);
    try {
      const r = await api.post<{ events: GameEvents }>(`/lessons/${l.id}/complete`, { seconds: Math.min(3600, Math.round((Date.now() - opened.current) / 1000)) });
      announce(r.events);
      setCompleted(true);
      onCompleted();
    } catch (e) {
      push({ kind: 'error', title: 'Could not complete the lesson', detail: errorMessage(e) });
    } finally {
      setBusy(false);
    }
  };

  const regenerate = async () => {
    if (!window.confirm('Replace these exercises with a new set? Your attempts so far stay in your statistics.')) return;
    setRegenerating(true);
    try {
      const fresh = await api.post<Lesson>(`/lessons/${l.id}/regenerate`);
      onRegenerated(fresh);
      push({ kind: 'info', title: 'New exercises generated' });
    } catch (e) {
      push({ kind: 'error', title: 'Could not regenerate the exercises', detail: errorMessage(e) });
    } finally {
      setRegenerating(false);
    }
  };

  const isReading = l.completes_by === 'reading';
  const total = l.exercises.length;
  const solvedCount = solved.size;

  const next = l.next_id ? `/lessons/${l.next_id}` : `/chapters/${l.chapter_id}`;

  return (
    <article className="lesson">
      <nav aria-label="Breadcrumb" className="crumbs">
        <Link to="/path">Learning Path</Link> / <Link to={`/chapters/${l.chapter_id}`}>{l.chapter_title}</Link>
      </nav>
      <header className="lesson-head">
        <div className="lesson-badges">
          <Badge tone={l.lesson_type === 'remedial' ? 'bad' : 'accent'}>{LESSON_TYPE_LABEL[l.lesson_type]}</Badge>
          <span className="muted small">
            Lesson {l.position} of {l.total} · ~{l.estimated_duration} min
          </span>
          {completed && <Badge tone="good">Completed</Badge>}
        </div>
        <h1 ref={top} tabIndex={-1}>
          {l.title}
        </h1>
        <ProgressBar value={l.position / l.total} label="Position in the chapter" height={6} />
      </header>

      {l.lesson_type === 'theory' && <TheoryView content={l.content} />}
      {l.lesson_type === 'summary' && <SummaryView content={l.content} />}
      {l.lesson_type === 'remedial' && (
        <div className="lesson-body">
          {l.content.intro && <p className="lead">{l.content.intro}</p>}
          <WeaknessView content={l.content} />
          {l.content.sections && <TheoryView content={{ sections: l.content.sections }} />}
        </div>
      )}
      {(l.lesson_type === 'guided' || l.lesson_type === 'practice') && l.content.intro && (
        <div className="lesson-body">
          <RichText text={l.content.intro} className="lead" />
        </div>
      )}

      {total > 0 && (
        <section className="exercises" aria-labelledby="ex-h">
          <div className="exercises-head">
            <h2 id="ex-h">{l.lesson_type === 'remedial' ? 'Targeted practice' : 'Exercises'}</h2>
            <span className="row">
              <span className="muted">
                {solvedCount} of {total} solved
              </span>
              {l.lesson_type === 'practice' && (
                <button className="btn btn-secondary" onClick={() => void regenerate()} disabled={regenerating}>
                  {regenerating ? 'Generating…' : 'Regenerate exercises'}
                </button>
              )}
            </span>
          </div>
          <ProgressBar value={solvedCount / total} label="Exercises solved" tone="good" height={6} />
          {l.exercises.map((q, i) => (
            <QuestionRunner
              key={q.id}
              q={q}
              label={`Exercise ${i + 1}`}
              solved={q.progress?.solved}
              backend={exerciseBackend(q.id!)}
              onOutcome={(correct, events) => {
                if (correct) setSolved((s) => new Set(s).add(q.id!));
                handleEvents(events);
              }}
            />
          ))}
        </section>
      )}

      <footer className="lesson-foot">
        {l.prev_id ? (
          <Link className="btn btn-secondary" to={`/lessons/${l.prev_id}`}>
            ← Previous lesson
          </Link>
        ) : (
          <span />
        )}
        <div className="row">
          {isReading && !completed && (
            <button className="btn btn-primary" onClick={() => void markRead()} disabled={busy}>
              {busy ? 'Saving…' : l.lesson_type === 'summary' ? 'I have reviewed the summary' : 'Mark as read and complete'}
            </button>
          )}
          {!isReading && !completed && (
            <span className="muted small">Solve every exercise to complete this lesson.</span>
          )}
          {completed && (
            <button className="btn btn-primary" onClick={() => nav(next)}>
              {l.next_id ? 'Next lesson →' : 'Back to the chapter'}
            </button>
          )}
          {!completed && l.next_id && isReading && (
            <Link className="btn btn-ghost" to={next}>
              Skip for now
            </Link>
          )}
        </div>
      </footer>
      {completed && !l.next_id && l.lesson_type === 'summary' && (
        <Notice tone="good" title="Chapter material finished">
          When all lessons are done, the Mini ZH becomes available on the chapter page.
        </Notice>
      )}
    </article>
  );
}
