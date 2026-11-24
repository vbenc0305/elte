import { FormEvent, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { api, errorMessage } from '../api';
import { QuestionRunner } from '../components/QuestionRunner';
import { EmptyState, Loadable, LinkButton, MasteryBadge, Notice, PageHeader, TrackBadge } from '../components/ui';
import { useAsync, useDocumentTitle } from '../hooks';
import { exerciseBackend } from '../lib/backends';
import { useToasts } from '../state';
import type { Difficulty, PracticeOptions, QuestionView } from '../types';

type Mode = 'mixed' | 'weak' | 'chapter' | 'topic';

export function PracticePage() {
  useDocumentTitle('Practice');
  const options = useAsync((s) => api.get<PracticeOptions>('/practice/options', s), []);
  const { announce } = useToasts();
  // links from the daily planner and dependency alerts preselect a topic or chapter: /practice?topic=3, /practice?chapter=5
  const [params] = useSearchParams();
  const fromTopic = Number(params.get('topic')) || '';
  const fromChapter = Number(params.get('chapter')) || '';
  const [mode, setMode] = useState<Mode>(fromTopic ? 'topic' : fromChapter ? 'chapter' : 'mixed');
  const [chapterId, setChapterId] = useState<number | ''>(fromTopic ? '' : fromChapter);
  const [topicId, setTopicId] = useState<number | ''>(fromTopic);
  const [difficulty, setDifficulty] = useState<Difficulty>('intermediate');
  const [count, setCount] = useState(6);
  const [set, setSet] = useState<QuestionView[] | null>(null);
  const [round, setRound] = useState(0);
  const [results, setResults] = useState<Record<number, boolean>>({});
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const generate = async (e?: FormEvent, forceMode?: Mode) => {
    e?.preventDefault();
    const m = forceMode ?? mode;
    setBusy(true);
    setError(null);
    try {
      const body: Record<string, unknown> = { mode: m, difficulty, count };
      if (m === 'chapter') body.chapter_id = chapterId || undefined;
      if (m === 'topic') body.topic_id = topicId || undefined;
      const r = await api.post<{ exercises: QuestionView[] }>('/practice/sets', body);
      setSet(r.exercises);
      setResults({});
      setRound((x) => x + 1);
    } catch (err) {
      setError(errorMessage(err));
      setSet(null);
    } finally {
      setBusy(false);
    }
  };

  return (
    <>
      <PageHeader title="Practice" subtitle="Fresh exercises on demand. Your first attempt at each one feeds the mastery model; retries are for learning." />
      <Loadable state={options}>
        {(o) => {
          if (o.chapters.length === 0)
            return (
              <EmptyState title="No unlocked chapters yet" action={<LinkButton to="/library">Import lecture material</LinkButton>}>
                Practice sets are built from the topics of your unlocked chapters.
              </EmptyState>
            );
          const topics = o.chapters.find((c) => c.id === chapterId)?.topics ?? o.chapters.flatMap((c) => c.topics);
          return (
            <>
              {o.weak_topics.length > 0 && (
                <section className="card weak-card" aria-labelledby="weak-h">
                  <span className="eyebrow">Recommended</span>
                  <h2 id="weak-h">Your weakest concepts</h2>
                  <ul className="plain">
                    {o.weak_topics.map((t) => (
                      <li key={t.topic_id} className="weak-row">
                        <span>
                          <strong>{t.title}</strong> <span className="muted small">{t.chapter_title}</span> <TrackBadge track={t.track} week={t.week_number} short />
                        </span>
                        <MasteryBadge label={t.label} />
                      </li>
                    ))}
                  </ul>
                  <button
                    className="btn btn-primary"
                    onClick={() => {
                      setMode('weak');
                      void generate(undefined, 'weak');
                    }}
                    disabled={busy}
                  >
                    Practise weak topics
                  </button>
                </section>
              )}

              <form className="card" onSubmit={(e) => void generate(e)} aria-label="Practice set options">
                <h2>Build a practice set</h2>
                <div className="form-grid">
                  <div className="field">
                    <label htmlFor="mode">Focus</label>
                    <select id="mode" value={mode} onChange={(e) => setMode(e.target.value as Mode)}>
                      <option value="mixed">Mixed (all unlocked chapters)</option>
                      <option value="weak" disabled={o.weak_topics.length === 0}>
                        My weak topics
                      </option>
                      <option value="chapter">One chapter</option>
                      <option value="topic">One topic</option>
                    </select>
                  </div>
                  {(mode === 'chapter' || mode === 'topic') && (
                    <div className="field">
                      <label htmlFor="chapter">Chapter</label>
                      <select id="chapter" value={chapterId} onChange={(e) => { setChapterId(e.target.value ? Number(e.target.value) : ''); setTopicId(''); }} required={mode === 'chapter'}>
                        <option value="">{mode === 'topic' ? 'All chapters' : 'Choose…'}</option>
                        {o.chapters.map((c) => (
                          <option key={c.id} value={c.id}>
                            {c.track === 'foundation' ? 'Foundation' : 'Current'}
                            {c.week_number ? ` · Week ${c.week_number}` : ''} · {c.title}
                          </option>
                        ))}
                      </select>
                    </div>
                  )}
                  {mode === 'topic' && (
                    <div className="field">
                      <label htmlFor="topic">Topic</label>
                      <select id="topic" value={topicId} onChange={(e) => setTopicId(e.target.value ? Number(e.target.value) : '')} required>
                        <option value="">Choose…</option>
                        {topics.map((t) => (
                          <option key={t.id} value={t.id}>
                            {t.title}
                          </option>
                        ))}
                      </select>
                    </div>
                  )}
                  <div className="field">
                    <label htmlFor="difficulty">Difficulty</label>
                    <select id="difficulty" value={difficulty} onChange={(e) => setDifficulty(e.target.value as Difficulty)}>
                      <option value="beginner">Beginner</option>
                      <option value="intermediate">Intermediate</option>
                      <option value="advanced">Advanced</option>
                    </select>
                  </div>
                  <div className="field">
                    <label htmlFor="count">Exercises</label>
                    <input id="count" type="number" min={1} max={12} value={count} onChange={(e) => setCount(Math.max(1, Math.min(12, Number(e.target.value) || 1)))} />
                  </div>
                </div>
                <button className="btn btn-primary" disabled={busy}>
                  {busy ? 'Generating…' : set ? 'Generate a new set' : 'Generate practice set'}
                </button>
              </form>
              {error && <Notice tone="bad">{error}</Notice>}
            </>
          );
        }}
      </Loadable>

      {set && (
        <section className="exercises" aria-labelledby="set-h">
          <div className="exercises-head">
            <h2 id="set-h">Your practice set</h2>
            <span className="muted">
              {Object.values(results).filter(Boolean).length} of {set.length} solved
            </span>
          </div>
          {set.map((q, i) => (
            <QuestionRunner
              key={`${round}-${q.id}`}
              q={q}
              label={`Exercise ${i + 1}`}
              backend={exerciseBackend(q.id!)}
              onOutcome={(correct, events) => {
                if (correct) setResults((r) => ({ ...r, [q.id!]: true }));
                announce(events);
              }}
            />
          ))}
          <p className="muted">
            Done? <Link to="/stats">See how your topic mastery changed</Link>.
          </p>
        </section>
      )}
    </>
  );
}
