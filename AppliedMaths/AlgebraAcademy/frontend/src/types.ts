export type Difficulty = 'beginner' | 'intermediate' | 'advanced';

export interface User {
  id: number;
  username: string;
  email: string;
  created_at: string;
  preferences: Record<string, unknown>;
}

export interface SourceRef {
  document_id: number;
  filename: string;
  page: number | null;
  section?: string;
  block_id?: number;
  label: string;
}

export interface QuestionView {
  id?: number;
  index?: number;
  type: 'multiple_choice' | 'true_false' | 'numeric' | 'expression' | 'matrix' | 'vector' | 'number_list' | 'fill_blank' | 'proof' | 'multi_step';
  prompt: string;
  difficulty: Difficulty;
  category: string;
  choices: string[];
  hint_count: number;
  origin: string;
  source_reference: SourceRef | null;
  self_assessed: boolean;
  justify: boolean;
  stage: string | null;
  shape?: [number, number];
  blank_count?: number;
  criteria?: string[];
  steps?: QuestionView[];
  topic_id?: number | null;
  topic_title?: string;
  progress?: { attempts: number; solved: boolean };
}

export type Submission = Record<string, unknown>;

export interface GradeResult {
  correct: boolean;
  score: number;
  feedback: string;
  needs_review: boolean;
  details: Array<Record<string, unknown>>;
}

export interface Solution {
  explanation: string;
  answer: string | null;
  source_reference: SourceRef | null;
}

export interface Achievement {
  id?: number;
  code: string;
  name: string;
  description: string;
  xp_reward: number;
  unlocked_at?: string | null;
}

export interface LevelInfo {
  level: number;
  xp: number;
  xp_into_level: number;
  xp_for_next: number;
  progress: number;
}

export interface GameEvents {
  xp_gained: number;
  total_xp: number;
  level: number;
  level_up: boolean;
  achievements: Achievement[];
  streak: number;
  lesson_completed?: boolean;
  lesson_id?: number;
}

export type TrackId = 'foundation' | 'current';

export interface TopicMastery {
  topic_id: number;
  title: string;
  chapter_id?: number;
  chapter_title?: string;
  track?: TrackId;
  week_number?: number | null;
  attempts: number;
  correct?: number;
  accuracy: number | null;
  mastery: number;
  label: string;
  confidence: string;
  is_weak: boolean;
}

export interface ChapterProgress {
  lessons_total: number;
  lessons_done: number;
  percent: number;
  next_lesson_id: number | null;
}

export interface ZhBrief {
  eligible: boolean;
  attempts: number;
  best_score: number | null;
  last_score: number | null;
  passed: boolean;
  reasons: string[];
  in_progress_id: number | null;
}

export type ChapterStatus = 'locked' | 'available' | 'in_progress' | 'completed';

export interface ChapterCard {
  id: number;
  title: string;
  description: string;
  order_index: number;
  track: TrackId;
  week_id: number | null;
  week_number: number | null;
  week_title?: string | null;
  status: ChapterStatus;
  completion_date: string | null;
  document_id: number | null;
  progress: ChapterProgress;
  topic_count: number;
  zh: ZhBrief;
  mastery: number | null;
  weak_topics: number;
}

export interface Subject {
  id: number;
  name: string;
  description: string;
}

export interface LessonBrief {
  id: number;
  topic_id: number | null;
  title: string;
  lesson_type: LessonType;
  difficulty: Difficulty;
  estimated_duration: number;
  order_index: number;
  assessment_id: number | null;
  completed: boolean;
}

export type LessonType = 'theory' | 'guided' | 'practice' | 'summary' | 'remedial';

export interface ZhState {
  chapter_id: number;
  chapter_title: string;
  track: TrackId;
  week_number: number | null;
  chapter_status: ChapterStatus;
  eligible: boolean;
  reasons: string[];
  in_progress_id: number | null;
  attempt_count: number;
  best_score: number | null;
  last_score: number | null;
  passed: boolean;
  remedial: { assessment_id: number; lessons: Array<{ id: number; title: string; topic_id: number | null; order_index: number; completed: boolean }>; done: number; total: number } | null;
  pass_threshold: number;
  question_count: number;
}

export interface ChapterDetail extends ChapterCard {
  lessons: LessonBrief[];
  topics: TopicMastery[];
  zh_state: ZhState;
}

export interface Section {
  kind: 'source' | 'supplement' | 'worked_example' | 'mistakes' | 'connections' | 'notice';
  heading: string;
  body?: string;
  items?: string[];
  note?: string;
  block_type?: string;
  source_reference?: SourceRef;
  flagged?: boolean;
  flag_reason?: string;
}

export interface SummaryItem {
  title: string;
  body: string;
  source_reference?: SourceRef;
  topic?: string;
}

export interface LessonContent {
  objectives?: string[];
  sections?: Section[];
  intro?: string;
  angle?: string;
  weakness?: {
    topic: string;
    accuracy: number;
    summary: string;
    missed: Array<{ prompt: string; your_answer: string; correct_answer: string; explanation: string; feedback: string; difficulty: Difficulty }>;
  };
  definitions?: SummaryItem[];
  theorems?: SummaryItem[];
  formulas?: Array<SummaryItem | string>;
  algorithms?: string[];
  mistakes?: string[];
  revision?: string[];
}

export interface Lesson {
  id: number;
  chapter_id: number;
  chapter_title: string;
  topic_id: number | null;
  title: string;
  lesson_type: LessonType;
  difficulty: Difficulty;
  estimated_duration: number;
  content: LessonContent;
  exercises: QuestionView[];
  completed: boolean;
  ai_notice?: string | null;
  position: number;
  total: number;
  prev_id: number | null;
  next_id: number | null;
  completes_by: 'reading' | 'exercises';
}

export interface AttemptResponse {
  result: GradeResult;
  events: GameEvents;
  mastery: TopicMastery;
  solution: Solution;
}

export interface Assessment {
  id: number;
  chapter_id: number;
  attempt_number: number;
  status: 'in_progress';
  created_at: string;
  pass_threshold: number;
  answers: Record<string, Submission>;
  questions: QuestionView[];
}

export interface ZhQuestionResult {
  index: number;
  topic_id: number;
  topic_title: string;
  difficulty: Difficulty;
  type: QuestionView['type'];
  category: string;
  prompt: string;
  correct: boolean;
  score: number;
  feedback: string;
  unreadable: boolean;
  unanswered: boolean;
  needs_review: boolean;
  your_answer: string;
  answer: string;
  explanation: string;
  source_reference: SourceRef | null;
}

export interface WeakTopic {
  topic_id: number;
  title: string;
  accuracy: number;
  missed: number;
  asked: number;
}

export interface AssessmentResult {
  id: number;
  chapter_id: number;
  attempt_number: number;
  status: 'submitted';
  score: number;
  passed: boolean;
  pass_threshold: number;
  submitted_at: string;
  results: ZhQuestionResult[];
  weak_topics: WeakTopic[];
  remedial_lessons: Array<{ id: number; title: string; topic_id: number | null; exercise_count?: number; completed?: boolean }> | null;
  previous_score: number | null;
  improvement: number | null;
  self_assessed_count: number;
  correct_count: number;
  question_count: number;
  events?: GameEvents;
  next_chapter?: { id: number; title: string; status: ChapterStatus } | null;
}

export interface HistoryEntry {
  id: number;
  chapter_id: number;
  chapter_title: string;
  track?: TrackId;
  week_number?: number | null;
  attempt_number: number;
  score: number;
  passed: boolean;
  submitted_at: string;
  weak_topics: WeakTopic[];
  improvement: number | null;
}

export interface DueCounts {
  overdue: number;
  due_today: number;
  due: number;
  enrolled: number;
}

export interface PlanTask {
  key: string;
  label: string;
  total: number;
  done: number;
  lesson_id?: number;
}

export interface ReviewItem {
  id: number;
  topic_id: number;
  topic_title: string;
  chapter_title: string;
  track?: TrackId;
  week_number?: number | null;
  reason: string;
  reason_label: string;
  status: 'pending' | 'answered';
  is_correct: boolean | null;
  question: QuestionView;
  conceptual: boolean;
}

export interface ReviewPlan {
  date: string;
  goal: number;
  items: ReviewItem[];
  answered: number;
  total: number;
  completed: boolean;
  tasks: PlanTask[];
  new_lesson: { lesson_id: number; title: string; chapter_id: number; done: boolean } | null;
  due: DueCounts;
  xp_reward: number;
  empty_reason: string | null;
}

export interface ReviewAnswerResponse {
  result: GradeResult;
  solution: Solution;
  schedule: { next_review_date: string; interval_days: number; ease_factor: number; quality: number };
  mastery: TopicMastery;
  session_completed: boolean;
  remaining: number;
  events: GameEvents;
}

export interface Action {
  kind: string;
  label: string;
  path: string;
  detail: string;
}

export const TRACK_IDS: TrackId[] = ['foundation', 'current'];

export interface TrackWeek {
  week_number: number | null;
  label: string;
  title: string;
  chapters: Array<{ id: number; title: string; status: ChapterStatus; percent: number }>;
  chapter_count: number;
  completed_chapters: number;
  lessons_total: number;
  lessons_done: number;
  status: 'completed' | 'in_progress' | 'up_next' | 'not_started';
  percent: number;
  lesson_percent: number;
  mastery: number | null;
  mastery_label: string;
  attempts: number;
  weak_topics: number;
}

export interface TrackCurrentChapter {
  id: number;
  title: string;
  status: ChapterStatus;
  week_number: number | null;
  lessons_total: number;
  lessons_done: number;
  percent: number;
  next_lesson_id: number | null;
  zh: { eligible: boolean; attempts: number; last_score: number | null };
}

export interface TrackWeakTopic {
  topic_id: number;
  title: string;
  chapter_id: number;
  chapter_title: string;
  week_number: number | null;
  mastery: number;
  label: string;
  attempts: number;
  is_weak: boolean;
}

export interface TrackWeakConcept {
  id: string;
  label: string;
  mastery: number | null;
  mastery_label: string;
  weeks: number[];
  is_weak: boolean;
  shared: boolean;
}

export interface PendingAssessment {
  chapter_id: number;
  chapter_title: string;
  week_number: number | null;
  state: 'in_progress' | 'remedial' | 'ready' | 'not_ready';
  attempts: number;
  last_score: number | null;
  lessons_left: number;
  percent: number;
  assessment_id: number | null;
  path: string;
}

export interface UpcomingLesson {
  lesson_id: number;
  title: string;
  lesson_type: LessonType;
  minutes: number;
  chapter_id: number;
  chapter_title: string;
  week_number: number | null;
  locked: boolean;
}

export interface TrackOverview {
  track: TrackId;
  label: string;
  purpose: string;
  range: string;
  progress: { chapters_total: number; chapters_completed: number; percent: number; lessons_total: number; lessons_done: number; lesson_percent: number };
  weeks: TrackWeek[];
  weeks_total: number;
  weeks_completed: number;
  remaining_chapters: Array<{ id: number; title: string; week_number: number | null; status: ChapterStatus; percent: number }>;
  current_chapter: TrackCurrentChapter | null;
  continue: Action;
  recommended: Action;
  weakest_topics: TrackWeakTopic[];
  weak_concepts: TrackWeakConcept[];
  pending_assessments: PendingAssessment[];
  remedial_queue: Array<{ lesson_id: number; title: string; chapter_id: number; chapter_title: string; week_number: number | null }>;
  upcoming_lessons: UpcomingLesson[];
  remaining_minutes: number;
  remaining_lessons: number;
  mini_zh: { attempts: number; chapters_passed: number; pending: number; average_score: number | null; best_score: number | null; last_score: number | null; history: HistoryEntry[] };
  xp: number;
  study_seconds: number;
  message: string;
  has_content: boolean;
  // Current Semester Track only
  current_week?: number | null;
  latest_week?: TrackWeek | null;
  latest_week_completion?: number | null;
  latest_material?: Array<{ id: number; filename: string; uploaded_at: string; week_number: number | null; chapters: number }>;
  // Foundation Track only
  foundation_last_week?: number;
}

export interface CombinedOverview {
  tracks: Record<TrackId, {
    label: string;
    percent: number;
    chapters_completed: number;
    chapters_total: number;
    lesson_percent: number;
    xp: number;
    study_seconds: number;
    remaining_minutes: number;
    mini_zh_average: number | null;
  }>;
  shared_xp: number;
  total_xp: number;
  study_seconds: number;
  streak: { current: number; longest: number; active_today: boolean; days: string[] };
  shared_concepts: string[];
  note: string;
}

export interface PlannerTask {
  id: string;
  track: TrackId;
  priority: 1 | 2 | 3 | 4 | 5;
  priority_label: string;
  kind: string;
  title: string;
  detail: string;
  minutes: number;
  path: string;
  done: boolean;
  week_number?: number | null;
  cross_track?: boolean;
  practice_path?: string;
  questions?: number;
}

export interface PlannerTrack {
  track: TrackId;
  label: string;
  purpose: string;
  budget_minutes: number;
  planned_minutes: number;
  done_minutes: number;
  done: number;
  total: number;
  tasks: PlannerTask[];
  has_material: boolean;
  more_available: number;
}

export interface PlannerAllocation {
  current_share: number;
  foundation_share: number;
  daily_minutes: number;
  foundation_until_week: number;
  current_minutes: number;
  foundation_minutes: number;
}

export interface ConceptAlert {
  concept_id: string;
  label: string;
  direct: boolean;
  mastery: number | null;
  attempts: number;
  foundation_weeks: number[];
  needed_by: { chapter_id: number; chapter_title: string; week_number: number | null; via_concept: string };
  evidence: Array<{ topic_id: number; title: string; chapter_id: number; chapter_title: string; track: TrackId; week_number: number | null; mastery: number; label: string }>;
  revision: { lesson_id: number; title: string; chapter_id: number; topic_id: number; topic_title: string; week_number: number | null; minutes: number } | null;
  practice_path: string;
  concept_path: string;
  message: string;
}

export interface HeadStart {
  concept_id: string;
  label: string;
  mastery: number | null;
  foundation_weeks: number[];
  chapter_id: number;
  chapter_title: string;
  week_number: number | null;
}

export interface DependencyAlerts {
  alerts: ConceptAlert[];
  head_starts: HeadStart[];
  checked_chapters: Array<{ id: number; title: string; week_number: number | null }>;
}

export interface PlannerPlan {
  date: string;
  allocation: PlannerAllocation;
  priorities: Array<{ priority: number; label: string }>;
  tracks: Record<TrackId, PlannerTrack>;
  tasks: PlannerTask[];
  done: number;
  total: number;
  planned_minutes: number;
  alerts: ConceptAlert[];
  head_starts: HeadStart[];
  message: string;
  review: { total: number; answered: number; completed: boolean };
}

export interface ConceptAggregate {
  topic_count: number;
  attempts: number;
  mastery: number | null;
  label: string;
  is_weak: boolean;
  is_strong: boolean;
  weeks: number[];
}

export interface ConceptEntry {
  id: string;
  label: string;
  requires: string[];
  required_by: string[];
  tracks: Record<TrackId, ConceptAggregate>;
  combined: ConceptAggregate;
  shared: boolean;
}

export interface ConceptTopicRef {
  topic_id: number;
  title: string;
  chapter_id: number;
  chapter_title: string;
  track: TrackId;
  week_number: number | null;
  attempts: number;
  mastery: number;
  label: string;
  chapter_status: ChapterStatus;
}

export interface ConceptDetail extends ConceptEntry {
  appears_in: ConceptTopicRef[];
  prerequisites: Array<{ id: string; label: string; combined: ConceptAggregate; direct: boolean }>;
  needed_for: Array<{ id: string; label: string }>;
  supplement: { intuition?: string; mistakes?: string[]; connections?: string } | null;
  related_note: string | null;
}

export interface TrackStatistics extends TrackOverview {
  chapters: Array<{ id: number; title: string; week_number: number | null; status: ChapterStatus; percent: number; best_score: number | null; attempts: number }>;
  exercises_attempted: number;
  accuracy: number | null;
  topics: Array<{
    topic_id: number;
    title: string;
    chapter_title: string;
    chapter_id: number;
    week_number: number | null;
    attempts: number;
    accuracy: number | null;
    mastery: number;
    label: string;
    confidence: string;
    is_weak: boolean;
  }>;
}

export interface TrackStatsResponse {
  tracks: Record<TrackId, TrackStatistics>;
  combined: CombinedOverview;
}

export interface WeekRecord {
  id: number;
  track: TrackId;
  week_number: number;
  title: string;
  label: string;
  chapter_count: number;
  document_count: number;
}

export interface WeekSuggestion {
  track: TrackId;
  week_number: number;
  exists: boolean;
  title: string;
  reason: string;
  foundation_last_week: number;
}

export interface Dashboard {
  username: string;
  level: LevelInfo;
  streak: { current: number; longest: number; active_today: boolean };
  tracks: Record<TrackId, TrackOverview>;
  planner: PlannerPlan;
  combined: CombinedOverview;
  current_chapter: TrackCurrentChapter | null;
  continue: Action;
  recommended: Action;
  daily_plan: { goal: number; answered: number; total: number; tasks: PlanTask[]; completed: boolean };
  pending_reviews: DueCounts;
  recent_achievements: Achievement[];
  has_content: boolean;
}

export interface Stats {
  totals: {
    study_seconds: number;
    lessons_completed: number;
    exercises_attempted: number;
    accuracy: number | null;
    chapters_completed: number;
    chapters_total: number;
    average_zh_score: number | null;
    zh_attempts: number;
    review_completion_rate: number | null;
    reviews_answered: number;
    reviews_assigned: number;
  };
  streak: { current: number; longest: number; active_today: boolean; days: string[] };
  level: LevelInfo;
  daily: Array<{ date: string; xp: number; exercises: number; lessons: number; minutes: number }>;
  chapters: Array<{ id: number; title: string; track?: TrackId; week_number?: number | null; status: ChapterStatus; percent: number; best_score: number | null; attempts: number }>;
  assessments: HistoryEntry[];
  topics: TopicMastery[];
  due: DueCounts;
  insights: string[];
}

export interface Gamification {
  level: LevelInfo;
  streak: { current: number; longest: number; active_today: boolean; days: string[] };
  achievements: Achievement[];
  xp_rules: Record<string, number>;
}

export interface SettingsData {
  theme: 'light' | 'dark' | 'system';
  daily_goal: number;
  utc_offset_minutes: number;
  current_share: number;
  daily_minutes: number;
  foundation_until_week: number;
}

export interface DocumentSummary {
  id: number;
  filename: string;
  track: TrackId;
  week_id: number | null;
  week_number: number | null;
  page_count: number;
  is_sample: boolean;
  status: string;
  split_mode: string;
  warnings: string[];
  uploaded_at: string;
  flagged_blocks: number;
  block_count: number;
  chapters: Array<{ id: number; title: string }>;
}

export interface SourceBlockBrief {
  id: number;
  page_number: number | null;
  section: string;
  block_type: string;
  title: string;
  number: string;
  term: string;
  flagged: number;
  flag_reason: string;
  preview: string;
  topic_id: number | null;
  topic_title: string | null;
}

export interface MaterialDetail {
  document: DocumentSummary & { warnings: string[] };
  blocks: SourceBlockBrief[];
  pages: number;
  chapters: Array<{ id: number; title: string }>;
}

export interface SourceBlock {
  block: {
    id: number;
    document_id: number;
    filename: string;
    page_number: number | null;
    section: string;
    block_type: string;
    title: string;
    number: string;
    term: string;
    body: string;
    flagged: number;
    flag_reason: string;
  };
  page: { page_number: number; text: string } | null;
}

export interface AiStatus {
  configured: boolean;
  provider: string;
  requires_ai: string[];
  works_without_ai: string[];
  setup: string;
}

export interface PracticeOptions {
  chapters: Array<{ id: number; title: string; status: ChapterStatus; track: TrackId; week_number: number | null; topics: Array<{ id: number; title: string }> }>;
  weak_topics: Array<{ topic_id: number; title: string; chapter_title: string; track: TrackId; week_number: number | null; mastery: number; label: string; lesson: unknown }>;
}
