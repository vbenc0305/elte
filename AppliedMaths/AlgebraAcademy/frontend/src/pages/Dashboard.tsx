import { Link } from 'react-router-dom';
import { api } from '../api';
import { ActivityCalendar } from '../components/Charts';
import { ConceptHints, DailyPlanner, TrackPanel } from '../components/Tracks';
import { EmptyState, Loadable, LinkButton, PageHeader, ProgressBar, Stat, TrackBadge } from '../components/ui';
import { useAsync, useDocumentTitle } from '../hooks';
import { duration, pct, plural } from '../lib/format';
import { TRACK_IDS } from '../types';
import type { Dashboard as DashboardData, Gamification } from '../types';

export function Dashboard() {
  useDocumentTitle('Dashboard');
  const dash = useAsync((s) => api.get<DashboardData>('/dashboard', s), []);
  const game = useAsync((s) => api.get<Gamification>('/gamification', s), []);

  return (
    <>
      <Loadable state={dash} label="Loading your dashboard">
        {(d) => (
          <>
            <PageHeader
              title={`Welcome back, ${d.username}`}
              subtitle="Two tracks, one calm daily plan: rebuild the foundation and keep up with the semester. Each is measured on its own."
            />
            {!d.has_content ? (
              <EmptyState title="No lecture material yet" action={<LinkButton to="/library">Open the Material Library</LinkButton>}>
                Upload a lecture PDF, DOCX, TXT or Markdown file, or paste your notes, and choose whether it belongs to the Foundation Track (Weeks 1–6) or the
                Current Semester Track (Week 7 onwards). Algebra Academy turns each lecture into a chapter with theory, practice and a Mini ZH. You can also load
                the clearly-labelled sample lectures to try the app.
              </EmptyState>
            ) : (
              <>
                <section className="hero card" aria-labelledby="continue-h">
                  <div className="hero-main">
                    <span className="eyebrow">Continue learning</span>
                    <h2 id="continue-h">{d.continue.label}</h2>
                    <p className="muted">{d.continue.detail}</p>
                    <div className="row">
                      <LinkButton to={d.continue.path}>Continue Learning</LinkButton>
                      {d.recommended.path !== d.continue.path && (
                        <Link className="btn btn-secondary" to={d.recommended.path}>
                          {d.recommended.label}
                        </Link>
                      )}
                    </div>
                    {d.recommended.path !== d.continue.path && <p className="muted small">Recommended today: {d.recommended.detail}</p>}
                  </div>
                </section>

                <div className="grid grid-4">
                  <div className="card">
                    <Stat label="Current streak" value={plural(d.streak.current, 'day')} hint={d.streak.active_today ? 'Today counted' : 'Learn today to keep it'} />
                  </div>
                  <div className="card">
                    <Stat label="Level" value={d.level.level} hint={`${d.level.xp} XP in total`} />
                    <ProgressBar value={d.level.progress} label="Progress to next level" />
                    <span className="muted small">{d.level.xp_for_next - d.level.xp_into_level} XP to level {d.level.level + 1}</span>
                  </div>
                  <div className="card">
                    <Stat
                      label="Today's plan"
                      value={`${d.planner.done} / ${d.planner.total}`}
                      hint={d.planner.total ? `about ${d.planner.planned_minutes} min planned` : 'nothing waiting'}
                    />
                  </div>
                  <div className="card">
                    <Stat label="Reviews waiting" value={d.pending_reviews.due} hint={d.pending_reviews.overdue > 0 ? `${d.pending_reviews.overdue} overdue` : `${d.pending_reviews.enrolled} concepts in rotation`} />
                  </div>
                </div>

                <ConceptHints alerts={d.planner.alerts} headStarts={d.planner.head_starts} />

                <DailyPlanner plan={d.planner} />

                <div className="grid grid-2">
                  {TRACK_IDS.map((t) => (
                    <TrackPanel key={t} ov={d.tracks[t]} plan={d.planner} />
                  ))}
                </div>

                <section className="card" aria-labelledby="combined-h">
                  <details>
                    <summary id="combined-h">Combined overview (optional)</summary>
                    <p className="muted small">{d.combined.note}</p>
                    <div className="track-compare">
                      {TRACK_IDS.map((t) => {
                        const c = d.combined.tracks[t];
                        return (
                          <div key={t} className={`track-${t}`}>
                            <TrackBadge track={t} />
                            <p>
                              <strong>{c.percent}%</strong> of chapters ({c.chapters_completed}/{c.chapters_total})
                            </p>
                            <p className="muted small">
                              {c.xp} XP · {duration(c.study_seconds)} studied · Mini ZH average {pct(c.mini_zh_average)}
                            </p>
                          </div>
                        );
                      })}
                    </div>
                    <p className="muted small">
                      Total {d.combined.total_xp} XP · {duration(d.combined.study_seconds)} studied
                      {d.combined.shared_concepts.length > 0 && ` · concepts in both tracks: ${d.combined.shared_concepts.join(', ')}`}
                    </p>
                  </details>
                </section>

                <div className="grid grid-2">
                  <section className="card" aria-labelledby="rev-h">
                    <span className="eyebrow">Spaced repetition</span>
                    <h2 id="rev-h">Daily review</h2>
                    {d.daily_plan.tasks.length === 0 ? (
                      <p className="muted">Nothing is scheduled yet. Pass a chapter's Mini ZH to start your review rotation.</p>
                    ) : (
                      <ul className="tasks">
                        {d.daily_plan.tasks.map((t) => (
                          <li key={t.key} className={t.done >= t.total ? 'done' : ''}>
                            <span className="task-box" aria-hidden="true">
                              {t.done >= t.total ? '✓' : ''}
                            </span>
                            <span>{t.label}</span>
                            <span className="muted small">
                              {t.done}/{t.total}
                            </span>
                          </li>
                        ))}
                      </ul>
                    )}
                    <div className="row">
                      <LinkButton to="/review" variant={d.daily_plan.completed ? 'secondary' : 'primary'}>
                        {d.daily_plan.completed ? 'Review complete' : 'Start daily review'}
                      </LinkButton>
                    </div>
                  </section>
                  <section className="card" aria-labelledby="ach-h">
                    <span className="eyebrow">Achievements</span>
                    <h2 id="ach-h">Recently unlocked</h2>
                    {d.recent_achievements.length === 0 ? (
                      <p className="muted">Complete your first lesson to unlock “First Steps”.</p>
                    ) : (
                      <ul className="achievements">
                        {d.recent_achievements.map((a) => (
                          <li key={a.code}>
                            <strong>{a.name}</strong>
                            <span className="muted small">{a.description}</span>
                          </li>
                        ))}
                      </ul>
                    )}
                    <Link to="/stats">All achievements and statistics</Link>
                  </section>
                </div>

                <section className="card" aria-labelledby="cal-h">
                  <span className="eyebrow">Consistency</span>
                  <h2 id="cal-h">Activity</h2>
                  <Loadable state={game}>{(g) => <ActivityCalendar active={new Set(g.streak.days)} />}</Loadable>
                  <p className="muted small">Longest streak: {plural(d.streak.longest, 'day')}. Only real learning activity counts.</p>
                </section>
              </>
            )}
          </>
        )}
      </Loadable>
    </>
  );
}
