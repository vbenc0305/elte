-- Algebra Academy schema, migration 001.
-- All learning content is owned by a user (subjects.user_id), all progress is keyed by user_id.

CREATE TABLE users (
    id            INTEGER PRIMARY KEY,
    username      TEXT NOT NULL UNIQUE COLLATE NOCASE CHECK (length(username) BETWEEN 3 AND 40),
    email         TEXT NOT NULL UNIQUE COLLATE NOCASE CHECK (instr(email, '@') > 1),
    password_hash TEXT NOT NULL,
    created_at    TEXT NOT NULL,
    preferences   TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE sessions (
    token_hash TEXT PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL
);
CREATE INDEX idx_sessions_user ON sessions(user_id);

CREATE TABLE subjects (
    id          INTEGER PRIMARY KEY,
    user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name        TEXT NOT NULL CHECK (length(name) BETWEEN 1 AND 120),
    description TEXT NOT NULL DEFAULT '',
    created_at  TEXT NOT NULL,
    UNIQUE (user_id, name)
);

CREATE TABLE documents (
    id          INTEGER PRIMARY KEY,
    user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    subject_id  INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    filename    TEXT NOT NULL,
    mime        TEXT NOT NULL DEFAULT '',
    sha256      TEXT NOT NULL,
    page_count  INTEGER NOT NULL DEFAULT 0,
    is_sample   INTEGER NOT NULL DEFAULT 0 CHECK (is_sample IN (0, 1)),
    status      TEXT NOT NULL DEFAULT 'imported' CHECK (status IN ('imported', 'failed')),
    split_mode  TEXT NOT NULL DEFAULT 'document',
    warnings    TEXT NOT NULL DEFAULT '[]',
    uploaded_at TEXT NOT NULL,
    UNIQUE (user_id, sha256)
);
CREATE INDEX idx_documents_subject ON documents(subject_id);

CREATE TABLE document_pages (
    id          INTEGER PRIMARY KEY,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    page_number INTEGER NOT NULL,
    text        TEXT NOT NULL,
    UNIQUE (document_id, page_number)
);

CREATE TABLE chapters (
    id              INTEGER PRIMARY KEY,
    subject_id      INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    document_id     INTEGER REFERENCES documents(id) ON DELETE SET NULL,
    title           TEXT NOT NULL CHECK (length(title) BETWEEN 1 AND 200),
    description     TEXT NOT NULL DEFAULT '',
    order_index     INTEGER NOT NULL,
    status          TEXT NOT NULL DEFAULT 'locked'
                    CHECK (status IN ('locked', 'available', 'in_progress', 'completed')),
    completion_date TEXT,
    created_at      TEXT NOT NULL
);
CREATE INDEX idx_chapters_subject ON chapters(subject_id, order_index);

CREATE TABLE topics (
    id                  INTEGER PRIMARY KEY,
    chapter_id          INTEGER NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
    title               TEXT NOT NULL CHECK (length(title) BETWEEN 1 AND 200),
    description         TEXT NOT NULL DEFAULT '',
    learning_objectives TEXT NOT NULL DEFAULT '[]',
    skill_tags          TEXT NOT NULL DEFAULT '[]',
    order_index         INTEGER NOT NULL
);
CREATE INDEX idx_topics_chapter ON topics(chapter_id, order_index);

CREATE TABLE source_blocks (
    id          INTEGER PRIMARY KEY,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    chapter_id  INTEGER REFERENCES chapters(id) ON DELETE CASCADE,
    topic_id    INTEGER REFERENCES topics(id) ON DELETE CASCADE,
    page_number INTEGER,
    section     TEXT NOT NULL DEFAULT '',
    block_type  TEXT NOT NULL CHECK (block_type IN
                ('definition', 'theorem', 'proposition', 'lemma', 'corollary',
                 'example', 'proof', 'remark', 'text')),
    title       TEXT NOT NULL DEFAULT '',
    number      TEXT NOT NULL DEFAULT '',
    term        TEXT NOT NULL DEFAULT '',
    body        TEXT NOT NULL,
    order_index INTEGER NOT NULL,
    flagged     INTEGER NOT NULL DEFAULT 0 CHECK (flagged IN (0, 1)),
    flag_reason TEXT NOT NULL DEFAULT ''
);
CREATE INDEX idx_blocks_topic ON source_blocks(topic_id, order_index);
CREATE INDEX idx_blocks_document ON source_blocks(document_id);

CREATE TABLE concept_links (
    topic_id         INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    related_topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    term             TEXT NOT NULL,
    PRIMARY KEY (topic_id, related_topic_id, term)
);

CREATE TABLE lessons (
    id                 INTEGER PRIMARY KEY,
    chapter_id         INTEGER NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
    topic_id           INTEGER REFERENCES topics(id) ON DELETE CASCADE,
    title              TEXT NOT NULL,
    content            TEXT NOT NULL DEFAULT '{}',
    lesson_type        TEXT NOT NULL CHECK (lesson_type IN ('theory', 'guided', 'practice', 'summary', 'remedial')),
    difficulty         TEXT NOT NULL DEFAULT 'beginner' CHECK (difficulty IN ('beginner', 'intermediate', 'advanced')),
    estimated_duration INTEGER NOT NULL DEFAULT 10,
    order_index        INTEGER NOT NULL,
    assessment_id      INTEGER,
    created_at         TEXT NOT NULL
);
CREATE INDEX idx_lessons_chapter ON lessons(chapter_id, order_index);
CREATE INDEX idx_lessons_assessment ON lessons(assessment_id);

CREATE TABLE exercises (
    id               INTEGER PRIMARY KEY,
    lesson_id        INTEGER REFERENCES lessons(id) ON DELETE CASCADE,
    topic_id         INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    owner_id         INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    question         TEXT NOT NULL,
    exercise_type    TEXT NOT NULL,
    difficulty       TEXT NOT NULL CHECK (difficulty IN ('beginner', 'intermediate', 'advanced')),
    options          TEXT NOT NULL DEFAULT '[]',
    correct_answer   TEXT NOT NULL,
    explanation      TEXT NOT NULL DEFAULT '',
    hints            TEXT NOT NULL DEFAULT '[]',
    steps            TEXT NOT NULL DEFAULT '[]',
    meta             TEXT NOT NULL DEFAULT '{}',
    source_reference TEXT,
    skill            TEXT NOT NULL DEFAULT '',
    origin           TEXT NOT NULL DEFAULT 'generated' CHECK (origin IN ('generated', 'source', 'ai')),
    fingerprint      TEXT NOT NULL DEFAULT '',
    order_index      INTEGER NOT NULL DEFAULT 0,
    created_at       TEXT NOT NULL
);
CREATE INDEX idx_exercises_lesson ON exercises(lesson_id, order_index);
CREATE INDEX idx_exercises_topic ON exercises(topic_id);

CREATE TABLE lesson_progress (
    user_id            INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    lesson_id          INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
    completed_at       TEXT NOT NULL,
    time_spent_seconds INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, lesson_id)
);

CREATE TABLE assessments (
    id             INTEGER PRIMARY KEY,
    user_id        INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    chapter_id     INTEGER NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
    attempt_number INTEGER NOT NULL CHECK (attempt_number >= 1),
    status         TEXT NOT NULL DEFAULT 'in_progress' CHECK (status IN ('in_progress', 'submitted')),
    score          REAL CHECK (score IS NULL OR (score >= 0 AND score <= 1)),
    passed         INTEGER CHECK (passed IS NULL OR passed IN (0, 1)),
    seed           INTEGER NOT NULL,
    questions      TEXT NOT NULL,
    answers        TEXT NOT NULL DEFAULT '{}',
    results        TEXT NOT NULL DEFAULT '[]',
    weak_topics    TEXT NOT NULL DEFAULT '[]',
    created_at     TEXT NOT NULL,
    submitted_at   TEXT,
    UNIQUE (user_id, chapter_id, attempt_number)
);
CREATE INDEX idx_assessments_chapter ON assessments(user_id, chapter_id);

CREATE TABLE exercise_attempts (
    id               INTEGER PRIMARY KEY,
    user_id          INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    exercise_id      INTEGER REFERENCES exercises(id) ON DELETE SET NULL,
    topic_id         INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    context          TEXT NOT NULL CHECK (context IN ('lesson', 'review', 'assessment', 'practice')),
    context_id       INTEGER,
    submitted_answer TEXT NOT NULL DEFAULT '{}',
    is_correct       INTEGER NOT NULL CHECK (is_correct IN (0, 1)),
    score            REAL NOT NULL CHECK (score >= 0 AND score <= 1),
    hints_used       INTEGER NOT NULL DEFAULT 0,
    revealed         INTEGER NOT NULL DEFAULT 0 CHECK (revealed IN (0, 1)),
    difficulty       TEXT NOT NULL DEFAULT 'intermediate',
    duration_seconds INTEGER NOT NULL DEFAULT 0,
    created_at       TEXT NOT NULL
);
CREATE INDEX idx_attempts_user_topic ON exercise_attempts(user_id, topic_id, created_at);
CREATE INDEX idx_attempts_user_exercise ON exercise_attempts(user_id, exercise_id);

CREATE TABLE review_schedules (
    id                INTEGER PRIMARY KEY,
    user_id           INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    topic_id          INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    next_review_date  TEXT NOT NULL,
    interval_days     INTEGER NOT NULL DEFAULT 1 CHECK (interval_days >= 0),
    ease_factor       REAL NOT NULL DEFAULT 2.5 CHECK (ease_factor >= 1.3),
    repetition_count  INTEGER NOT NULL DEFAULT 0 CHECK (repetition_count >= 0),
    lapses            INTEGER NOT NULL DEFAULT 0,
    reviews_total     INTEGER NOT NULL DEFAULT 0,
    reviews_correct   INTEGER NOT NULL DEFAULT 0,
    mastery_score     REAL NOT NULL DEFAULT 0 CHECK (mastery_score >= 0 AND mastery_score <= 1),
    last_reviewed_at  TEXT,
    created_at        TEXT NOT NULL,
    UNIQUE (user_id, topic_id)
);
CREATE INDEX idx_review_due ON review_schedules(user_id, next_review_date);

CREATE TABLE review_items (
    id          INTEGER PRIMARY KEY,
    user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    review_date TEXT NOT NULL,
    topic_id    INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    exercise_id INTEGER REFERENCES exercises(id) ON DELETE SET NULL,
    reason      TEXT NOT NULL,
    snapshot    TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'answered')),
    is_correct  INTEGER,
    answered_at TEXT,
    UNIQUE (user_id, review_date, topic_id)
);
CREATE INDEX idx_review_items_day ON review_items(user_id, review_date);

CREATE TABLE review_sessions (
    user_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    review_date  TEXT NOT NULL,
    completed_at TEXT,
    PRIMARY KEY (user_id, review_date)
);

CREATE TABLE achievements (
    id          INTEGER PRIMARY KEY,
    code        TEXT NOT NULL UNIQUE,
    name        TEXT NOT NULL,
    description TEXT NOT NULL,
    xp_reward   INTEGER NOT NULL DEFAULT 0 CHECK (xp_reward >= 0)
);

CREATE TABLE user_achievements (
    user_id        INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    achievement_id INTEGER NOT NULL REFERENCES achievements(id) ON DELETE CASCADE,
    unlocked_at    TEXT NOT NULL,
    PRIMARY KEY (user_id, achievement_id)
);

CREATE TABLE learning_activities (
    id               INTEGER PRIMARY KEY,
    user_id          INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    activity_type    TEXT NOT NULL,
    xp_earned        INTEGER NOT NULL DEFAULT 0 CHECK (xp_earned >= 0),
    reward_key       TEXT,
    ref_id           INTEGER,
    duration_seconds INTEGER NOT NULL DEFAULT 0,
    meaningful       INTEGER NOT NULL DEFAULT 1 CHECK (meaningful IN (0, 1)),
    activity_date    TEXT NOT NULL,
    created_at       TEXT NOT NULL
);
CREATE INDEX idx_activities_user_date ON learning_activities(user_id, activity_date);
CREATE UNIQUE INDEX idx_activities_reward_key ON learning_activities(user_id, reward_key)
    WHERE reward_key IS NOT NULL;

INSERT INTO achievements (code, name, description, xp_reward) VALUES
    ('first_steps',      'First Steps',      'Complete your first lesson.', 10),
    ('mathematician',    'Mathematician',    'Complete your first chapter.', 25),
    ('perfectionist',    'Perfectionist',    'Achieve 100% on a Mini ZH.', 30),
    ('consistency',      'Consistency',      'Maintain a 7-day streak.', 40),
    ('knowledge_seeker', 'Knowledge Seeker', 'Complete 50 lessons.', 50),
    ('comeback',         'Comeback',         'Pass a Mini ZH after failing it previously.', 25),
    ('master_of_algebra','Master of Algebra','Complete every chapter.', 100),
    ('warm_up',          'Warm-up',          'Keep a 3-day streak.', 15),
    ('recall_habit',     'Recall Habit',     'Finish 5 daily reviews.', 25);

