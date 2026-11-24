export function pct(x: number | null | undefined, digits = 0): string {
  return x === null || x === undefined ? '–' : `${(x * 100).toFixed(digits)}%`;
}

export function duration(seconds: number): string {
  if (seconds < 60) return `${Math.round(seconds)} s`;
  const m = Math.round(seconds / 60);
  if (m < 60) return `${m} min`;
  const h = Math.floor(m / 60);
  return `${h} h ${m % 60} min`;
}

export function shortDate(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' });
}

export function weekday(isoDate: string): string {
  const d = new Date(`${isoDate}T12:00:00`);
  return d.toLocaleDateString(undefined, { weekday: 'short' });
}

export function masteryTone(label: string): 'good' | 'ok' | 'warn' | 'bad' | 'muted' {
  switch (label) {
    case 'Strong':
    case 'Mastered':
      return 'good';
    case 'Good':
      return 'ok';
    case 'Weak':
      return 'warn';
    case 'Critical':
      return 'bad';
    default:
      return 'muted';
  }
}

export function plural(n: number, one: string, many = `${one}s`): string {
  return `${n} ${n === 1 ? one : many}`;
}

export const TRACK_LABEL: Record<'foundation' | 'current', string> = {
  foundation: 'Foundation Track',
  current: 'Current Semester Track',
};

export function weekLabel(week: number | null | undefined): string {
  return week ? `Week ${week}` : 'Unassigned week';
}

/** "45 min" / "1 h 15 min" for a number of minutes. */
export function minutesLabel(minutes: number): string {
  if (minutes < 60) return `${Math.round(minutes)} min`;
  const h = Math.floor(minutes / 60);
  const m = Math.round(minutes % 60);
  return m ? `${h} h ${m} min` : `${h} h`;
}

export const CHAPTER_STATUS_LABEL: Record<string, string> = {
  locked: 'Locked',
  available: 'Available',
  in_progress: 'In progress',
  completed: 'Completed',
};

export const LESSON_TYPE_LABEL: Record<string, string> = {
  theory: 'Theory',
  guided: 'Guided practice',
  practice: 'Independent practice',
  summary: 'Chapter summary',
  remedial: 'Remedial',
};
