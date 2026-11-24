import { Link } from 'react-router-dom';
import { Badge, LinkButton, MasteryBadge, Notice, ProgressBar, ProgressRing, TrackBadge } from './ui';
import { minutesLabel, pct, plural, weekLabel } from '../lib/format';
import { TRACK_IDS } from '../types';
import type { ConceptAlert, HeadStart, PendingAssessment, PlannerPlan, PlannerTask, TrackId, TrackOverview, TrackWeek } from '../types';

const WEEK_STATUS_LABEL: Record<TrackWeek['status'], string> = {
  completed: 'Completed',
  in_progress: 'In progress',
  up_next: 'Up next',
  not_started: 'Not started',
};

const ASSESSMENT_STATE_LABEL: Record<PendingAssessment['state'], string> = {
  in_progress: 'Resume',
  remedial: 'Remedial lessons first',
  ready: 'Ready to take',
  not_ready: 'Finish the lessons first',
};

const PRIORITY_TONE: Record<number, 'warn' | 'accent' | 'ok' | 'muted'> = { 1: 'warn', 2: 'accent', 3: 'ok', 4: 'muted', 5: 'muted' };

export function WeekChips({ weeks, track }: { weeks: TrackWeek[]; track: TrackId }) {
  if (!weeks.length) return null;
  return (
    <ul className="week-chips" aria-label="Weeks">
      {weeks.map((w) => (
        <li key={w.week_number ?? 'none'}>
          <Link
            to={`/path?track=${track}`}
            className={`week-chip week-${w.status}`}
            title={`${w.label}: ${WEEK_STATUS_LABEL[w.status]} · ${w.completed_chapters}/${w.chapter_count} chapters`}
          >
            <span>{w.week_number ? `W${w.week_number}` : '–'}</span>
            <span className="sr-only">{`${w.label}, ${WEEK_STATUS_LABEL[w.status]}`}</span>
          </Link>
        </li>
      ))}
    </ul>
  );
}

/** One learning track on the dashboard. Shows only this track's own numbers – never a merged percentage. */
export function TrackPanel({ ov, plan }: { ov: TrackOverview; plan: PlannerPlan }) {
  const track = ov.track;
  const isCurrent = track === 'current';
  const nextTask = plan.tracks[track].tasks.find((t) => !t.done);
  const pending = ov.pending_assessments.filter((a) => a.state !== 'not_ready');
  return (
    <section className={`card track-panel track-${track}`} aria-labelledby={`${track}-h`}>
      <header className="track-head">
        <div>
          <span className="eyebrow">{ov.range}</span>
          <h2 id={`${track}-h`}>{ov.label}</h2>
          <p className="muted small">{ov.purpose}</p>
        </div>
        <ProgressRing value={ov.progress.percent / 100} size={96} label={`${ov.label} progress`}>
          <strong>{ov.progress.percent}%</strong>
        </ProgressRing>
      </header>

      {!ov.has_content ? (
        <>
          <p className="muted">{ov.message}</p>
          <LinkButton to="/library" variant="secondary">
            Import material
          </LinkButton>
        </>
      ) : (
        <>
          <p className="track-message">{ov.message}</p>
          <dl className="track-facts">
            <div>
              <dt>Chapters</dt>
              <dd>
                {ov.progress.chapters_completed} / {ov.progress.chapters_total}
              </dd>
            </div>
            <div>
              <dt>Weeks done</dt>
              <dd>
                {ov.weeks_completed} / {ov.weeks_total}
              </dd>
            </div>
            <div>
              <dt>Still to do</dt>
              <dd>{ov.remaining_minutes ? minutesLabel(ov.remaining_minutes) : '–'}</dd>
            </div>
          </dl>
          <WeekChips weeks={ov.weeks} track={track} />

          {isCurrent && (
            <div className="track-block">
              <h3>This semester</h3>
              <p className="small">
                {ov.current_week ? (
                  <>
                    Current university week: <strong>{weekLabel(ov.current_week)}</strong>
                    {ov.latest_week_completion !== null && ov.latest_week_completion !== undefined && ` · ${ov.latest_week_completion}% of it complete`}
                  </>
                ) : (
                  'Assign your lecture to a week to track the current university week.'
                )}
              </p>
              {ov.latest_material && ov.latest_material.length > 0 && (
                <p className="muted small">
                  Latest material:{' '}
                  {ov.latest_material.map((d, i) => (
                    <span key={d.id}>
                      {i > 0 && ', '}
                      <Link to={`/library/${d.id}`}>{d.filename}</Link>
                      {d.week_number ? ` (${weekLabel(d.week_number)})` : ''}
                    </span>
                  ))}
                </p>
              )}
            </div>
          )}

          {ov.current_chapter && (
            <div className="track-block">
              <h3>{isCurrent ? 'Current chapter' : 'Next chapter'}</h3>
              <p className="small">
                {ov.current_chapter.week_number ? `${weekLabel(ov.current_chapter.week_number)} · ` : ''}
                <Link to={`/chapters/${ov.current_chapter.id}`}>{ov.current_chapter.title}</Link>
              </p>
              <ProgressBar value={ov.current_chapter.percent / 100} label={`${ov.label} chapter progress`} />
              <p className="muted small">
                {ov.current_chapter.lessons_done} of {ov.current_chapter.lessons_total} lessons
                {ov.current_chapter.zh.last_score !== null && ` · last Mini ZH ${pct(ov.current_chapter.zh.last_score)}`}
              </p>
            </div>
          )}

          <div className="track-block track-next">
            <h3>{isCurrent ? 'Daily recommendation' : 'Recommended next'}</h3>
            <p className="small muted">{isCurrent && nextTask ? nextTask.detail || nextTask.title : ov.recommended.detail}</p>
            <LinkButton to={isCurrent && nextTask ? nextTask.path : ov.recommended.path}>{isCurrent && nextTask ? nextTask.title : ov.recommended.label}</LinkButton>
          </div>

          {ov.upcoming_lessons.length > 0 && isCurrent && (
            <div className="track-block">
              <h3>Upcoming lessons</h3>
              <ul className="plain-list small">
                {ov.upcoming_lessons.slice(0, 3).map((l) => (
                  <li key={l.lesson_id}>
                    {l.locked ? l.title : <Link to={`/lessons/${l.lesson_id}`}>{l.title}</Link>}
                    <span className="muted"> · {weekLabel(l.week_number)} · {l.minutes} min</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {!isCurrent && ov.weakest_topics.length > 0 && (
            <div className="track-block">
              <h3>Weakest topics</h3>
              <ul className="plain-list small">
                {ov.weakest_topics.slice(0, 3).map((t) => (
                  <li key={t.topic_id}>
                    <Link to={`/practice?topic=${t.topic_id}`}>{t.title}</Link>
                    <span className="muted"> · {weekLabel(t.week_number)} </span>
                    <MasteryBadge label={t.label} />
                  </li>
                ))}
              </ul>
            </div>
          )}

          <div className="track-block">
            <h3>Mini ZH</h3>
            {pending.length === 0 ? (
              <p className="muted small">Nothing pending right now.</p>
            ) : (
              <ul className="plain-list small">
                {pending.slice(0, 3).map((a) => (
                  <li key={a.chapter_id}>
                    <Link to={a.path}>
                      {a.week_number ? `${weekLabel(a.week_number)} · ` : ''}
                      {a.chapter_title}
                    </Link>
                    <span className="muted"> · {ASSESSMENT_STATE_LABEL[a.state]}</span>
                  </li>
                ))}
              </ul>
            )}
            {ov.mini_zh.average_score !== null && (
              <p className="muted small">
                Average {pct(ov.mini_zh.average_score)} over {plural(ov.mini_zh.attempts, 'attempt')}
              </p>
            )}
            {ov.remedial_queue.length > 0 && <p className="muted small">{plural(ov.remedial_queue.length, 'remedial lesson')} waiting – a short, focused way to close gaps.</p>}
          </div>

          <p className="row">
            <LinkButton to={`/path?track=${track}`} variant="secondary">
              Open {ov.label}
            </LinkButton>
            <LinkButton to={`/stats?track=${track}`} variant="ghost">
              Statistics
            </LinkButton>
          </p>
        </>
      )}
    </section>
  );
}

function TaskItem({ task }: { task: PlannerTask }) {
  return (
    <li className={`plan-task ${task.done ? 'done' : ''}`}>
      <span className="task-box" aria-hidden="true">
        {task.done ? '✓' : ''}
      </span>
      <div>
        <Link to={task.path} className="plan-task-title">
          {task.title}
        </Link>
        <span className="muted small plan-task-detail">{task.detail}</span>
        <span className="plan-task-meta">
          <Badge tone={PRIORITY_TONE[task.priority] ?? 'muted'}>{task.priority_label}</Badge>
          {task.cross_track && <Badge tone="accent">Supports the Current Semester</Badge>}
        </span>
      </div>
      <span className="muted small nowrap">{task.minutes} min</span>
    </li>
  );
}

/** The unified daily planner: one plan, two tracks, split by the student's configured time allocation. */
export function DailyPlanner({ plan }: { plan: PlannerPlan }) {
  const a = plan.allocation;
  return (
    <section className="card planner" aria-labelledby="planner-h">
      <header className="planner-head">
        <div>
          <span className="eyebrow">Today</span>
          <h2 id="planner-h">Daily learning plan</h2>
          <p className="muted">{plan.message}</p>
        </div>
        <div className="planner-split" role="img" aria-label={`${a.current_share}% of ${a.daily_minutes} minutes for the Current Semester Track, ${a.foundation_share}% for the Foundation Track`}>
          <div className="split-bar" aria-hidden="true">
            <span className="track-foundation-fill" style={{ width: `${a.foundation_share}%` }} />
            <span className="track-current-fill" style={{ width: `${a.current_share}%` }} />
          </div>
          <span className="small muted">
            {minutesLabel(a.daily_minutes)} a day · {a.foundation_share}% Foundation / {a.current_share}% Current ·{' '}
            <Link to="/settings">change</Link>
          </span>
        </div>
      </header>
      <div className="grid grid-2">
        {TRACK_IDS.map((t) => {
          const pt = plan.tracks[t];
          return (
            <div key={t} className={`plan-col track-${t}`}>
              <div className="plan-col-head">
                <TrackBadge track={t} />
                <span className="muted small">
                  {pt.done}/{pt.total} done · about {minutesLabel(pt.planned_minutes)} of {minutesLabel(pt.budget_minutes)}
                </span>
              </div>
              {pt.tasks.length === 0 ? (
                <p className="muted small">
                  {pt.has_material ? 'Nothing needed here today – this track is in good shape.' : 'No material imported for this track yet.'}
                </p>
              ) : (
                <ul className="plan-tasks">
                  {pt.tasks.map((task) => (
                    <TaskItem key={task.id} task={task} />
                  ))}
                </ul>
              )}
              {pt.more_available > 0 && <p className="muted small">{plural(pt.more_available, 'more task')} will appear as you finish these. No need to rush.</p>}
            </div>
          );
        })}
      </div>
      <p className="muted small">
        Order of priority: 1 overdue reviews · 2 current semester material · 3 foundation weak spots · 4 Mini ZH · 5 general reinforcement.
      </p>
    </section>
  );
}

/** Dependency alerts and head starts from the shared concept layer. They recommend; they never complete a chapter. */
export function ConceptHints({ alerts, headStarts }: { alerts: ConceptAlert[]; headStarts: HeadStart[] }) {
  if (!alerts.length && !headStarts.length) return null;
  return (
    <section className="stack" aria-label="Connections between the tracks">
      {alerts.map((al) => (
        <Notice key={al.concept_id} tone="warn" title={`A short revision of “${al.label}” will help`}>
          <p>{al.message}</p>
          <div className="row">
            {al.revision && (
              <LinkButton to={`/lessons/${al.revision.lesson_id}`} variant="secondary">
                Revision lesson ({al.revision.minutes} min)
              </LinkButton>
            )}
            <LinkButton to={al.practice_path} variant="ghost">
              Practise
            </LinkButton>
            <LinkButton to={al.concept_path} variant="ghost">
              About this concept
            </LinkButton>
          </div>
          <p className="muted small">This is a suggestion. It never completes or unlocks a chapter – each track keeps its own requirements.</p>
        </Notice>
      ))}
      {headStarts.map((h) => (
        <Notice key={h.concept_id} tone="good" title={`Head start: ${h.label}`}>
          You already worked on this in {h.foundation_weeks.map((w) => weekLabel(w)).join(', ') || 'the Foundation Track'}
          {h.mastery !== null ? ` (${pct(h.mastery)} mastery)` : ''}, so{' '}
          <Link to={`/chapters/${h.chapter_id}`}>
            {weekLabel(h.week_number)} · {h.chapter_title}
          </Link>{' '}
          should feel familiar. You still complete that chapter in the Current Semester Track.
        </Notice>
      ))}
    </section>
  );
}
