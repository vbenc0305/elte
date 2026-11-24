# Architecture

## Decisions

The repository was empty, so the stack was chosen freely:

* **FastAPI + SQLite + SymPy** – SymPy gives exact symbolic equivalence; SQLite keeps a single-user install trivial;
  every request gets one connection, committed only when the response status is < 400.
* **React + TypeScript + Vite** – strict typing, small dependency set (react, react-router, katex).
* **Errors** are centralized: every failure is `{"error": {code, message, details}}`.
* **Migrations**: `backend/app/migrations/NNN_*.sql`, applied in order and recorded by file name in `schema_migrations`, each in its own transaction, on startup.

## Layout

```
backend/app
  routers/    auth, content, assess, insights, materials, learning_tracks   (HTTP only, validation)
  services/   all domain logic
    ingestion, importer, content_builder, source_exercises   lecture -> chapters/topics/lessons/exercises
    concept_bank, generators, exercise_store                 verified exercise generation
    mathcheck, questions                                     answer evaluation (SymPy)
    exercises, assessments, remedial                         practice, Mini ZH, remedial lessons
    srs, review, mastery, analytics, gamification            adaptive learning + statistics
    tracks, track_stats, planner, concepts                   dual learning paths, daily planner, shared concepts
    ai                                                       provider abstraction + RAG
frontend/src
  lib/ components/ pages/                                    pure logic, reusable UI, routed pages
```

## Data model (normalised)

users, sessions, subjects, weeks, documents, document_pages, chapters, topics, source_blocks, concept_links, lessons,
exercises, lesson_progress, assessments, exercise_attempts, review_schedules, review_items, review_sessions,
achievements, user_achievements, learning_activities. All user-owned rows carry `user_id`; every query is scoped to
the authenticated user. Foreign keys, CHECK constraints and indexes (including unique reward keys) are in
`001_init.sql`; `002_tracks.sql` adds `weeks` and the `track` / `week_id` columns.

Source blocks keep document id, page number and text, so every lesson section and exercise can link back to the
original (`SourceChip` → `SourceDrawer`).

## Content fidelity

Lessons are assembled from the uploaded text. Each section has a kind: `source` (taken from the lecture),
`supplement` (clearly labelled additional explanation), `worked_example`, `mistakes`, `connections` or `notice`
(ambiguity / missing material). Nothing is presented as a lecturer's statement unless it came from the source.
The seed lectures are marked as samples.

## Mathematical validation (`mathcheck`, `questions`)

Parsing is tolerant of student notation (`^`, implicit multiplication, fractions, decimals). Equivalence is decided
exactly: `simplify(a-b) == 0` for expressions/polynomials, `Rational` arithmetic for numbers (decimals converted
exactly), entry-wise comparison of dimension-checked matrices/vectors, set comparison for number lists
(eigenvalues), configurable tolerance for numeric answers where specified. Unparseable input raises
`unreadable_math`; an answer that is syntactically valid but in an unexpected form raises `needs_clarification`.
Proofs are rubric-based self-assessment.

## Mini ZH

10 questions, 3 beginner / 4 intermediate / 3 advanced, topics round-robin. A retake excludes the fingerprints of all
previous attempts of that chapter. Attempts are resumable (autosave). Score >= 80 % → chapter completed, +50 XP
(+25 for 100 %), topics enrolled in SRS, next chapter unlocked. Otherwise: weak topics analysed from wrong answers,
exactly five remedial lessons generated (each tied to one weak concept), a new attempt unlocks after all five are
done (+30 XP once).

## Spaced repetition (`srs`)

SM-2-inspired, one schedule per (user, topic). Quality 1–5 derived from correctness, hints and revealed solution.
Ladder 1 / 3 / 7 / 14 / 30 days, then `interval × ease × quality multiplier`, capped at 180 days. Ease ≥ 1.3;
failures reset to a 1-day interval (short-term queue). Interval is further shaped by topic mastery and historical
retention, and overdue-but-correct answers earn half of the overdue days.

Daily review selection priority: overdue → frequently missed concepts → previously incorrect exercises → due soon →
random reinforcement. A "Today's plan" combines overdue reviews, previous-chapter exercises, the next lesson and a
conceptual question. Schedules are persisted per user; nothing resets on restart.

## Mastery and weakness detection (`mastery`)

Per topic: recency-weighted (decay 0.88 over the last 30 attempts), difficulty-weighted accuracy, shrunk to a prior
(1.5 pseudo-observations at 0.5) so a single answer cannot make a topic Critical or Strong. Labels: Strong ≥ 90 %,
Good ≥ 70 %, Weak ≥ 50 %, Critical below. A topic needs ≥ 3 attempts to be flagged as weak. Chapters are never
declared weak as a whole.

## Gamification

XP only through `record(..., reward_key)` with a unique index → idempotent, no farming: theory lesson 10, guided
exercise 5, practice lesson 15, Mini ZH pass 50 (+25 perfect), five remedial lessons 30, daily review 20.
Level L needs `25·(L−1)(L+2)` cumulative XP. Streak days require meaningful activity. Achievements: First Steps,
Mathematician, Perfectionist, Consistency, Knowledge Seeker, Comeback, Master of Algebra.

## Dual learning tracks

Two independent paths share one learning engine (lessons, exercises, Mini ZH, SRS, mastery, gamification):

* **Foundation Track** – catch-up on Weeks 1–6. **Current Semester Track** – Week 7 onwards.
* `weeks` rows (`subject_id`, `track`, `week_number`, `title`) are created on demand when a document is imported or
  reassigned; nothing hard-codes how many weeks exist. A week belongs to exactly one track; several documents can share
  a week. `foundation_until_week` (setting, default 6) only drives import suggestions (`GET /api/weeks/suggest`), never
  moves existing material. Empty weeks are pruned; progress is keyed by chapter, so reassigning a document
  (`PATCH /api/materials/{id}/assignment`) keeps it. Importing never overwrites weeks or progress.
* **Independence.** Chapter order is `(week_number, order_index)` *within a track*. A chapter unlocks when every earlier
  chapter of the **same track** is completed (a chapter the student already touched is never re-locked). Mini ZH,
  history, XP (`learning_activities.track`, inferred from the chapter), study time, topic mastery and remedial queues are
  all filtered by track, so completing a chapter in one track never changes the other. There is no merged completion
  percentage anywhere; the combined overview lists the two side by side.
* **Concept mastery layer (`concepts`).** A catalogue of concepts with prerequisites (vector spaces → … → eigenvalues,
  diagonalisation). Topics are mapped to concepts by `skill_tags` and title patterns, so "Eigenvalues" in Week 4 and
  Week 7 are linked. `dependency_alerts` looks at upcoming (not yet completed) chapters, finds the prerequisite
  concepts they rely on and reports weak foundation evidence (e.g. homogeneous systems from Week 3 before a Week 7
  eigenvector chapter) together with a short revision lesson. Strong foundation mastery yields a *head start*. Both are
  recommendations only: chapter completion, unlocking and Mini ZH eligibility never read concept mastery.
* **Daily planner (`planner`).** One plan for both tracks. Task priority: 1 overdue reviews, 2 current semester
  material (and prerequisite revision), 3 foundation weaknesses, 4 Mini ZH, 5 reinforcement. `daily_minutes` (default
  60) is split by `current_share` (default 60 / 40). Overdue reviews, tasks already done today and the first task of
  each track are always kept; unused minutes of a track with no remaining work flow to the other. The plan is derived
  from stored progress and never changes it.
* **Statistics (`track_stats`).** `track_overview` feeds the dashboard panels and `track_statistics` the per-track
  statistics (weeks, week-by-week mastery, weakest concepts, pending Mini ZH, remaining workload, Mini ZH history).

Endpoints: `GET /api/tracks`, `/api/tracks/{track}`, `/api/weeks`, `/api/weeks/suggest?track=`, `/api/planner/today`,
`/api/stats/tracks`, `/api/concepts`, `/api/concepts/alerts`, `/api/concepts/{id}`. `/api/path`, `/api/mastery`,
`/api/assessments`, `/api/assessments/history` and `/api/practice/options` accept `?track=`. The legacy `progress`
block of `/api/dashboard` was removed because it merged both tracks; the dashboard returns `tracks`, `planner` and
`combined` instead.

## AI abstraction (`services/ai`)

A provider interface with a `none` provider (retrieval only) and an OpenAI-compatible provider configured only via
environment variables. The RAG path retrieves ranked source blocks, passes them as context, requires citations and
returns `grounded` plus `warnings` when the answer isn't supported. Keys are never logged or sent to the client.

## Security

PBKDF2/scrypt-style salted hashes, httpOnly SameSite=Lax cookie, session expiry, parameterised SQL only, upload size
and type checks, KaTeX/Markdown rendering escapes HTML after extracting maths, per-user authorization on every
resource (covered by auth isolation tests).

## Frontend notes

`QuestionInput` renders all ten question types; `QuestionRunner`/`GuidedRunner` share a `QuestionBackend` so
practice, guided steps, Mini ZH and daily review use the same input/feedback components. Loading, empty and error
states come from `Loadable`, `EmptyState` and `ErrorState`. Dark/light theme is stored in user preferences.
ferences.
