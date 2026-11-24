import { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { api } from '../api';
import { ActivityCalendar, BarChart, MasteryBar, ScoreChart } from '../components/Charts';
import { EmptyState, Loadable, MasteryBadge, PageHeader, ProgressBar, ProgressRing, Stat, TrackBadge } from '../components/ui';
import { useAsync, useDocumentTitle } from '../hooks';
import { duration, minutesLabel, pct, plural, shortDate, TRACK_LABEL, weekday, weekLabel } from '../lib/format';
import { TRACK_IDS } from '../types';
import type { Gamification, Stats, TrackId, TrackStatistics, TrackStatsResponse } from '../types';

type View = TrackId | 'combined';
const WEEK_STATUS: Record<string, string> = { completed: 'Completed', in_progress: 'In progress', up_next: 'Up next', not_started: 'Not started' };

const XP_LABELS: Record<string, string> = {
  theory_lesson: 'Theory lesson',
  guided_exercise: 'Guided exercise',
  practice_lesson: 'Practice lesson',
  zh_pass: 'Pass a Mini ZH',
  remedial_all: 'All five remedial lessons',
  daily_review: 'Daily review',
  zh_perfect_bonus: 'Perfect Mini ZH bonus',
};

export function StatsPage() {
  useDocumentTitle('Statistics');
  const [params, setParams] = useSearchParams();
  const tracks = useAsync((s) => api.get<TrackStatsResponse>('/stats/tracks', s), []);
  const requested = params.get('track');
  const view: View = requested === 'foundation' || requested === 'current' || requested === 'combined' ? requested : 'current';
  const labels: Record<View, string> = { ...TRACK_LABEL, combined: 'Combined overview' };

  return (
    <>
      <PageHeader title="Statistics" subtitle="Each learning track has its own statistics. The combined overview is optional and never averages the two." />
      <div className="track-tabs" role="tablist" aria-label="Statistics view">
        {([...TRACK_IDS, 'combined'] as View[]).map((v) => (
          <button
            key={v}
            role="tab"
            aria-selected={view === v}
            className={`track-tab ${v === 'combined' ? 'track-combined' : `track-${v}`} ${view === v ? 'active' : ''}`}
            onClick={() => setParams({ track: v }, { replace: true })}
          >
            {labels[v]}
          </button>
        ))}
      </div>
      {view === 'combined' ? (
        <OverallStats side={tracks.data} />
      ) : (
        <Loadable state={tracks} label="Crunching your numbers">
          {(r) => <TrackStats s={r.tracks[view]} />}
        </Loadable>
      )}
    </>
  );
}

function TrackStats({ s }: { s: TrackStatistics }) {
  const isCurrent = s.track === 'current';
  const latest = s.latest_week;
  const attemptedTopics = s.topics.filter((x) => x.attempts > 0);
  const byChapter = new Map<string, typeof s.topics>();
  s.topics.forEach((x) => byChapter.set(x.chapter_title, [...(byChapter.get(x.chapter_title) ?? []), x]));
  if (!s.has_content) {
    return (
      <EmptyState title={`No ${TRACK_LABEL[s.track]} material yet`}>
        {s.message} <Link to="/library">Open the Material Library</Link>
      </EmptyState>
    );
  }
  return (
    <div className={`stack track-${s.track}`}>
      <section className="card track-message-card" aria-labelledby={`${s.track}-stats-h`}>
        <TrackBadge track={s.track} />
        <h2 id={`${s.track}-stats-h`}>{isCurrent ? 'Current academic progress' : 'Catch-up completion'}</h2>
        <p>{s.message}</p>
      </section>

      <div className="grid grid-4">
        <div className="card">
          <Stat label={isCurrent ? 'Academic progress' : 'Catch-up completion'} value={`${s.progress.percent}%`} hint={`${s.progress.chapters_completed} of ${s.progress.chapters_total} chapters`} />
        </div>
        <div className="card">
          <Stat label="Weeks completed" value={`${s.weeks_completed} / ${s.weeks_total}`} hint={s.range} />
        </div>
        <div className="card">
          <Stat label={isCurrent ? 'Upcoming workload' : 'Remaining workload'} value={s.remaining_minutes ? minutesLabel(s.remaining_minutes) : '–'} hint={`${plural(s.remaining_lessons, 'lesson')} left, plus Mini ZH`} />
        </div>
        <div className="card">
          <Stat label="Mini ZH average" value={pct(s.mini_zh.average_score)} hint={plural(s.mini_zh.attempts, 'attempt')} />
        </div>
        <div className="card">
          <Stat label="Exercises attempted" value={s.exercises_attempted} hint={`Accuracy ${pct(s.accuracy)}`} />
        </div>
        <div className="card">
          <Stat label="Study time" value={duration(s.study_seconds)} hint="In this track only" />
        </div>
        <div className="card">
          <Stat label="XP earned" value={s.xp} hint="In this track only" />
        </div>
        {isCurrent && latest ? (
          <div className="card">
            <Stat label={`${latest.label} completion`} value={`${latest.percent}%`} hint={`${latest.completed_chapters} of ${latest.chapter_count} chapters`} />
          </div>
        ) : (
          <div className="card">
            <Stat label="Pending Mini ZH" value={s.mini_zh.pending} hint="Chapters not yet passed" />
          </div>
        )}
      </div>

      <section className="card" aria-labelledby={`${s.track}-weeks-h`}>
        <h2 id={`${s.track}-weeks-h`}>Week-by-week mastery</h2>
        <div className="table-wrap">
          <table>
            <caption className="sr-only">Mastery per week in the {s.label}</caption>
            <thead>
              <tr>
                <th>Week</th>
                <th>Status</th>
                <th className="num">Chapters</th>
                <th className="num">Lessons</th>
                <th>Mastery</th>
              </tr>
            </thead>
            <tbody>
              {s.weeks.map((w) => (
                <tr key={w.week_number ?? 'none'} className={w.weak_topics > 0 ? 'row-weak' : ''}>
                  <td>
                    {w.label}
                    {w.title && <span className="muted small"> · {w.title}</span>}
                  </td>
                  <td>{WEEK_STATUS[w.status]}</td>
                  <td className="num">
                    {w.completed_chapters}/{w.chapter_count}
                  </td>
                  <td className="num">{w.lesson_percent}%</td>
                  <td className="mastery-cell">
                    {w.mastery === null ? (
                      <span className="muted small">No practice yet</span>
                    ) : (
                      <>
                        <MasteryBar value={w.mastery} label={`${w.label} mastery`} /> <MasteryBadge label={w.mastery_label} />
                      </>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <div className="grid grid-2">
        <section className="card" aria-labelledby={`${s.track}-concepts-h`}>
          <h2 id={`${s.track}-concepts-h`}>{isCurrent ? 'Concepts to watch' : 'Weakest foundational concepts'}</h2>
          {s.weak_concepts.length === 0 ? (
            <p className="muted">Practise a few exercises and your concept mastery appears here.</p>
          ) : (
            <ul className="plain small">
              {s.weak_concepts.map((c) => (
                <li key={c.id}>
                  <Link to={`/concepts/${c.id}`}>{c.label}</Link> <MasteryBadge label={c.mastery_label} />
                  <span className="muted"> {c.weeks.map((w) => weekLabel(w)).join(', ')}{c.shared ? ' · also in the other track' : ''}</span>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="card" aria-labelledby={`${s.track}-zh-h`}>
          <h2 id={`${s.track}-zh-h`}>Mini ZH performance</h2>
          {s.mini_zh.history.length === 0 ? (
            <p className="muted">No Mini ZH taken in this track yet.</p>
          ) : (
            <>
              <ScoreChart points={s.mini_zh.history.map((a) => ({ label: `${a.chapter_title} #${a.attempt_number}`, value: a.score }))} threshold={0.8} ariaLabel={`${s.label} Mini ZH scores`} />
              <ul className="plain small">
                {s.mini_zh.history.map((a) => (
                  <li key={a.id}>
                    <Link to={`/assessments/${a.id}`}>
                      {a.chapter_title} #{a.attempt_number}
                    </Link>{' '}
                    · {pct(a.score)} · {shortDate(a.submitted_at)}
                  </li>
                ))}
              </ul>
              <p className="muted small">Best {pct(s.mini_zh.best_score)} · last {pct(s.mini_zh.last_score)}</p>
            </>
          )}
        </section>
      </div>

      {isCurrent && s.upcoming_lessons.length > 0 && (
        <section className="card" aria-labelledby="upcoming-h">
          <h2 id="upcoming-h">Upcoming learning workload</h2>
          <ul className="plain small">
            {s.upcoming_lessons.map((l) => (
              <li key={l.lesson_id}>
                {l.locked ? l.title : <Link to={`/lessons/${l.lesson_id}`}>{l.title}</Link>}
                <span className="muted">
                  {' '}
                  · {weekLabel(l.week_number)} · {l.chapter_title} · {l.minutes} min
                </span>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section className="card" aria-labelledby={`${s.track}-chap-h`}>
        <h2 id={`${s.track}-chap-h`}>Chapter completion</h2>
        {s.chapters.map((c) => (
          <div key={c.id} className="chap-row">
            <Link to={`/chapters/${c.id}`}>
              {c.week_number ? `${weekLabel(c.week_number)} · ` : ''}
              {c.title}
            </Link>
            <ProgressBar value={c.percent / 100} label={c.title} tone={c.status === 'completed' ? 'good' : 'accent'} height={8} />
            <span className="muted small">
              {c.percent}%{c.best_score !== null ? ` · best ZH ${pct(c.best_score)}` : ''}
            </span>
          </div>
        ))}
      </section>

      <section className="card" aria-labelledby={`${s.track}-mast-h`}>
        <h2 id={`${s.track}-mast-h`}>Topic-level mastery</h2>
        {attemptedTopics.length === 0 ? (
          <EmptyState title="No topic data yet">Answer a few exercises and mastery appears here, per topic.</EmptyState>
        ) : (
          [...byChapter.entries()].map(([chapter, topics]) => (
            <div key={chapter} className="table-wrap">
              <table>
                <caption>{chapter}</caption>
                <thead>
                  <tr>
                    <th>Topic</th>
                    <th className="num">Answered</th>
                    <th className="num">Accuracy</th>
                    <th>Mastery</th>
                  </tr>
                </thead>
                <tbody>
                  {topics.map((x) => (
                    <tr key={x.topic_id} className={x.is_weak ? 'row-weak' : ''}>
                      <td>{x.title}</td>
                      <td className="num">{x.attempts}</td>
                      <td className="num">{x.attempts ? pct(x.accuracy) : '–'}</td>
                      <td className="mastery-cell">
                        <MasteryBar value={x.mastery} label={x.title} /> <MasteryBadge label={x.label} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ))
        )}
      </section>
    </div>
  );
}

function OverallStats({ side }: { side: TrackStatsResponse | null }) {
  const stats = useAsync((s) => api.get<Stats>('/stats', s), []);
  const game = useAsync((s) => api.get<Gamification>('/gamification', s), []);
  const [metric, setMetric] = useState<'minutes' | 'xp' | 'exercises'>('minutes');

  return (
    <>
      {side && (
        <section className="card" aria-labelledby="side-h">
          <h2 id="side-h">The two tracks side by side</h2>
          <p className="muted small">{side.combined.note}</p>
          <div className="track-compare">
            {TRACK_IDS.map((t) => {
              const c = side.combined.tracks[t];
              return (
                <div key={t} className={`track-${t}`}>
                  <TrackBadge track={t} />
                  <p>
                    <strong>{c.percent}%</strong> of chapters done ({c.chapters_completed}/{c.chapters_total})
                  </p>
                  <p className="muted small">
                    {c.xp} XP · {duration(c.study_seconds)} studied · about {minutesLabel(c.remaining_minutes)} left · Mini ZH average {pct(c.mini_zh_average)}
                  </p>
                </div>
              );
            })}
          </div>
          {side.combined.shared_concepts.length > 0 && (
            <p className="muted small">
              Concepts that appear in both tracks: {side.combined.shared_concepts.join(', ')}. <Link to="/concepts">See how they connect</Link>.
            </p>
          )}
        </section>
      )}
      <Loadable state={stats} label="Crunching your numbers">
        {(s) => {
          const t = s.totals;
          const active = new Set(game.data?.streak.days ?? s.streak.days);
          const attempted = s.topics.filter((x) => x.attempts > 0);
          const byChapter = new Map<string, typeof s.topics>();
          s.topics.forEach((x) => byChapter.set(x.chapter_title ?? '', [...(byChapter.get(x.chapter_title ?? '') ?? []), x]));
          return (
            <>
              {s.insights.length > 0 && (
                <section className="card insights" aria-labelledby="ins-h">
                  <h2 id="ins-h">Insights</h2>
                  <ul>
                    {s.insights.map((i, k) => (
                      <li key={k}>{i}</li>
                    ))}
                  </ul>
                </section>
              )}

              <div className="grid grid-4">
                <div className="card"><Stat label="Study time" value={duration(t.study_seconds)} hint="Recorded in lessons, exercises and exams" /></div>
                <div className="card"><Stat label="Lessons completed" value={t.lessons_completed} /></div>
                <div className="card"><Stat label="Exercises attempted" value={t.exercises_attempted} hint={`Accuracy ${pct(t.accuracy)}`} /></div>
                <div className="card"><Stat label="Mini ZH average" value={pct(t.average_zh_score)} hint={`${plural(t.zh_attempts, 'attempt')}`} /></div>
                <div className="card"><Stat label="Chapters completed" value={`${t.chapters_completed} / ${t.chapters_total}`} /></div>
                <div className="card"><Stat label="Review completion" value={pct(t.review_completion_rate)} hint={`${t.reviews_answered} of ${t.reviews_assigned} assigned`} /></div>
                <div className="card"><Stat label="Streak" value={plural(s.streak.current, 'day')} hint={`Longest ${s.streak.longest}`} /></div>
                <div className="card"><Stat label="Level" value={s.level.level} hint={`${s.level.xp} XP`} /></div>
              </div>

              <div className="grid grid-2">
                <section className="card" aria-labelledby="act-h">
                  <div className="path-head">
                    <h2 id="act-h">Daily activity (30 days)</h2>
                    <select aria-label="Metric" value={metric} onChange={(e) => setMetric(e.target.value as typeof metric)}>
                      <option value="minutes">Minutes</option>
                      <option value="xp">XP</option>
                      <option value="exercises">Exercises</option>
                    </select>
                  </div>
                  <BarChart data={s.daily.map((d) => ({ label: weekday(d.date).slice(0, 2), value: d[metric], title: `${d.date}: ${d[metric]} ${metric}` }))} ariaLabel={`Daily ${metric} over the last 30 days`} />
                  <ActivityCalendar active={active} />
                </section>

                <section className="card" aria-labelledby="zh-h">
                  <h2 id="zh-h">Mini ZH history</h2>
                  {s.assessments.length === 0 ? (
                    <p className="muted">No Mini ZH taken yet.</p>
                  ) : (
                    <>
                      <ScoreChart points={s.assessments.map((a) => ({ label: `${a.chapter_title} #${a.attempt_number}`, value: a.score }))} threshold={0.8} ariaLabel="Mini ZH scores over time" />
                      <ul className="plain small">
                        {s.assessments.map((a) => (
                          <li key={a.id}>
                            <Link to={`/assessments/${a.id}`}>
                              {a.chapter_title} #{a.attempt_number}
                            </Link>{' '}
                            · {pct(a.score)} · {shortDate(a.submitted_at)}
                            {a.improvement !== null && <span className={a.improvement >= 0 ? 'text-good' : 'text-bad'}> ({a.improvement >= 0 ? '+' : ''}{Math.round(a.improvement * 100)})</span>}
                          </li>
                        ))}
                      </ul>
                    </>
                  )}
                </section>
              </div>

              <section className="card" aria-labelledby="chap-h">
                <h2 id="chap-h">Chapter completion</h2>
                {s.chapters.map((c) => (
                  <div key={c.id} className="chap-row">
                    <span>
                      <Link to={`/chapters/${c.id}`}>{c.title}</Link> {c.track && <TrackBadge track={c.track} week={c.week_number} short />}
                    </span>
                    <ProgressBar value={c.percent / 100} label={c.title} tone={c.status === 'completed' ? 'good' : 'accent'} height={8} />
                    <span className="muted small">{c.percent}%{c.best_score !== null ? ` · best ZH ${pct(c.best_score)}` : ''}</span>
                  </div>
                ))}
              </section>

              <section className="card" aria-labelledby="mast-h">
                <h2 id="mast-h">Topic-level mastery</h2>
                {attempted.length === 0 ? (
                  <EmptyState title="No topic data yet">Answer a few exercises and mastery appears here, per concept.</EmptyState>
                ) : (
                  [...byChapter.entries()].map(([chapter, topics]) => (
                    <div key={chapter} className="table-wrap">
                      <table>
                        <caption>{chapter}</caption>
                        <thead>
                          <tr>
                            <th>Topic</th>
                            <th className="num">Answered</th>
                            <th className="num">Accuracy</th>
                            <th>Mastery</th>
                          </tr>
                        </thead>
                        <tbody>
                          {topics.map((x) => (
                            <tr key={x.topic_id} className={x.is_weak ? 'row-weak' : ''}>
                              <td>{x.title}</td>
                              <td className="num">{x.attempts}</td>
                              <td className="num">{x.attempts ? pct(x.accuracy) : '–'}</td>
                              <td className="mastery-cell">
                                <MasteryBar value={x.mastery} label={x.title} /> <MasteryBadge label={x.label} />
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  ))
                )}
                <p className="muted small">Mastery blends accuracy, difficulty, recency and how much evidence exists, so a single slip never marks a topic as weak.</p>
              </section>

              <section className="card" aria-labelledby="ach-h">
                <h2 id="ach-h">Achievements</h2>
                <Loadable state={game}>
                  {(g) => (
                    <>
                      <div className="level-row">
                        <ProgressRing value={g.level.progress} size={84} stroke={8} label="Level progress">
                          <strong>{g.level.level}</strong>
                        </ProgressRing>
                        <div>
                          <strong>
                            Level {g.level.level} · {g.level.xp} XP
                          </strong>
                          <p className="muted small">{g.level.xp_for_next - g.level.xp_into_level} XP to the next level</p>
                        </div>
                      </div>
                      <ul className="achievement-grid">
                        {g.achievements.map((a) => (
                          <li key={a.code} className={a.unlocked_at ? 'unlocked' : 'locked'}>
                            <strong>{a.name}</strong>
                            <span className="small">{a.description}</span>
                            <span className="muted small">{a.unlocked_at ? `Unlocked ${shortDate(a.unlocked_at)}` : `Locked · +${a.xp_reward} XP`}</span>
                          </li>
                        ))}
                      </ul>
                      <details>
                        <summary>How XP is earned</summary>
                        <ul className="plain">
                          {Object.entries(g.xp_rules).map(([k, v]) => (
                            <li key={k}>
                              {XP_LABELS[k] ?? k}: {v} XP
                            </li>
                          ))}
                        </ul>
                        <p className="muted small">Each reward is granted once per lesson, chapter or day, so repeating trivial actions does not farm XP.</p>
                      </details>
                    </>
                  )}
                </Loadable>
              </section>
            </>
          );
        }}
      </Loadable>
    </>
  );
}
