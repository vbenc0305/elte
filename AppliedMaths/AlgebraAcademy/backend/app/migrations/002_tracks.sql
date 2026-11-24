-- Dual learning path system, migration 002.
-- A chapter belongs to exactly one track ('foundation' = catch-up on weeks 1..N, 'current' = ongoing semester) and,
-- optionally, to a university week. All progress tables (lesson_progress, assessments, exercise_attempts,
-- review_schedules, ...) are keyed by chapter/topic ids, so progress is independent per track by construction.
-- Existing content becomes Foundation material without a week (it can be assigned to a week from the Material Library).

CREATE TABLE weeks (
    id          INTEGER PRIMARY KEY,
    subject_id  INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    track       TEXT NOT NULL CHECK (track IN ('foundation', 'current')),
    week_number INTEGER NOT NULL CHECK (week_number BETWEEN 1 AND 60),
    title       TEXT NOT NULL DEFAULT '',
    created_at  TEXT NOT NULL,
    UNIQUE (subject_id, week_number)
);
CREATE INDEX idx_weeks_subject ON weeks(subject_id, track, week_number);

ALTER TABLE documents ADD COLUMN track   TEXT NOT NULL DEFAULT 'foundation';
ALTER TABLE documents ADD COLUMN week_id INTEGER REFERENCES weeks(id) ON DELETE SET NULL;
ALTER TABLE chapters  ADD COLUMN track   TEXT NOT NULL DEFAULT 'foundation';
ALTER TABLE chapters  ADD COLUMN week_id INTEGER REFERENCES weeks(id) ON DELETE SET NULL;
CREATE INDEX idx_chapters_track ON chapters(subject_id, track, order_index);

-- XP / activity records carry the track they were earned in (NULL = shared, e.g. achievements).
ALTER TABLE learning_activities ADD COLUMN track TEXT;
UPDATE learning_activities SET track = 'foundation' WHERE activity_type NOT IN ('achievement', 'daily_review');
CREATE INDEX idx_activities_track ON learning_activities(user_id, track);
