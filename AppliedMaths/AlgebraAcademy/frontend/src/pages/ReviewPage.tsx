import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api';
import { QuestionRunner } from '../components/QuestionRunner';
import { Badge, EmptyState, Loadable, LinkButton, MasteryBadge, PageHeader, ProgressBar, TrackBadge } from '../components/ui';
import { useAsync, useDocumentTitle } from '../hooks';
import { reviewBackend } from '../lib/backends';
import { plural } from '../lib/format';
import { useToasts } from '../state';
import type { ReviewAnswerResponse, ReviewPlan } from '../types';

export function ReviewPage() {
  useDocumentTitle('Daily Review');
  const plan = useAsync((s) => api.get<ReviewPlan>('/review/today', s), []);
  return (
    <>
      <PageHeader title="Daily Review" subtitle="Retrieving ideas just before you would forget them is the most efficient way to remember them." />
      <Loadable state={plan} label="Preparing today's review">
        {(p) => <ReviewSession plan={p} reload={plan.reload} />}
      </Loadable>
    </>
  );
}

function ReviewSession({ plan, reload }: { plan: ReviewPlan; reload: () => void }) {
  const { announce } = useToasts();
  const firstPending = plan.items.findIndex((i) => i.status === 'pending');
  const [idx, setIdx] = useState(firstPending === -1 ? 0 : firstPending);
  const [answers, setAnswers] = useState<Record<number, ReviewAnswerResponse>>({});
  const [finished, setFinished] = useState(plan.completed);
  const answered = plan.items.filter((i) => i.status === 'answered' || answers[i.id]).length;
  const item = plan.items[idx];
  const backend = useMemo(
    () => (item ? reviewBackend(item.id, item.question.id ?? 0, (r) => setAnswers((a) => ({ ...a, [item.id]: r }))) : null),
    [item],
  );

  const tasks = (
    <section className="card" aria-labelledby="tasks-h">
      <span className="eyebrow">Today's learning plan</span>
      <h2 id="tasks-h">{plan.total > 0 ? `${answered} of ${plan.total} questions answered` : 'No review questions today'}</h2>
      {plan.total > 0 && <ProgressBar value={answered / plan.total} label="Review progress" tone="good" />}
      {plan.tasks.length > 0 && (
        <ul className="tasks">
          {plan.tasks.map((t) => (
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
      <p className="muted small">
        Due now: {plan.due.due} ({plan.due.overdue} overdue) · {plan.due.enrolled} concepts in rotation · finishing the session earns +{plan.xp_reward} XP
      </p>
      {plan.new_lesson && (
        <p>
          New lesson today:{' '}
          <Link to={`/lessons/${plan.new_lesson.lesson_id}`}>{plan.new_lesson.title}</Link> {plan.new_lesson.done && <Badge tone="good">done</Badge>}
        </p>
      )}
    </section>
  );

  if (plan.total === 0) {
    return (
      <>
        {tasks}
        <EmptyState title="Nothing to review yet" action={<LinkButton to="/path">Go to the Learning Path</LinkButton>}>
          {plan.empty_reason ?? 'Concepts enter the review rotation when you pass a chapter Mini ZH or miss questions.'}
        </EmptyState>
      </>
    );
  }

  if (finished || answered === plan.total) {
    const correct = plan.items.filter((i) => answers[i.id]?.result.correct || i.is_correct).length;
    return (
      <>
        <section className="card hero">
          <div className="hero-main">
            <span className="eyebrow">Session complete</span>
            <h2>Review done for today</h2>
            <p>
              {correct} of {plan.total} answered correctly. Concepts you missed return within a day or two; the ones you nailed come back later.
            </p>
            <div className="row">
              <LinkButton to="/">Back to the dashboard</LinkButton>
              <LinkButton to="/practice" variant="secondary">
                Practise more
              </LinkButton>
            </div>
          </div>
        </section>
        <section className="card">
          <h3>Next scheduled reviews</h3>
          <ul className="plain">
            {plan.items.map((i) => {
              const a = answers[i.id];
              return (
                <li key={i.id}>
                  {i.topic_title}: {(a?.result.correct ?? i.is_correct) ? 'correct' : 'to be reviewed again soon'}
                  {a && <span className="muted small"> · next on {a.schedule.next_review_date} (in {plural(a.schedule.interval_days, 'day')})</span>}
                </li>
              );
            })}
          </ul>
        </section>
        {tasks}
      </>
    );
  }

  const info = item ? answers[item.id] : undefined;
  const alreadyAnswered = item?.status === 'answered';

  return (
    <div className="grid grid-2-1">
      <section className="card" aria-labelledby="rq-h">
        <div className="question-meta">
          <span className="eyebrow">
            Question {idx + 1} of {plan.total}
          </span>
          <Badge tone={item.reason === 'overdue' ? 'bad' : item.reason === 'due' ? 'accent' : 'muted'}>{item.reason_label}</Badge>
          {item.conceptual && <Badge tone="ok">conceptual</Badge>}
        </div>
        <h2 id="rq-h">
          {item.topic_title} <span className="muted small">· {item.chapter_title}</span> {item.track && <TrackBadge track={item.track} week={item.week_number} short />}
        </h2>
        {alreadyAnswered ? (
          <p className="muted">You already answered this question today ({item.is_correct ? 'correct' : 'incorrect'}).</p>
        ) : (
          backend && (
            <QuestionRunner
              key={item.id}
              q={item.question}
              backend={backend}
              singleAttempt
              onOutcome={(_c, events) => {
                announce(events);
              }}
            />
          )
        )}
        {info && (
          <div className="schedule-info" aria-live="polite">
            <p>
              Next review of <strong>{item.topic_title}</strong>: {info.schedule.next_review_date} (in {plural(info.schedule.interval_days, 'day')}). Mastery now{' '}
              <MasteryBadge label={info.mastery.label} />.
            </p>
          </div>
        )}
        <div className="question-actions">
          {idx > 0 && (
            <button className="btn btn-ghost" onClick={() => setIdx(idx - 1)}>
              ← Previous
            </button>
          )}
          {(info || alreadyAnswered) && idx < plan.items.length - 1 && (
            <button className="btn btn-primary" onClick={() => setIdx(idx + 1)}>
              Next question →
            </button>
          )}
          {(info || alreadyAnswered) && idx === plan.items.length - 1 && (
            <button
              className="btn btn-primary"
              onClick={() => {
                setFinished(true);
                reload();
              }}
            >
              Finish review
            </button>
          )}
        </div>
      </section>
      {tasks}
    </div>
  );
}
