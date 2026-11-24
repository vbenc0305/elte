import { FormEvent, useEffect, useState } from 'react';
import { api, errorMessage } from '../api';
import { RichText } from '../components/RichText';
import { Loadable, Notice, PageHeader } from '../components/ui';
import { useAsync, useDocumentTitle } from '../hooks';
import { minutesLabel } from '../lib/format';
import { applyTheme, Theme, useToasts } from '../state';
import type { AiStatus, SettingsData } from '../types';

interface Answer {
  answer: string;
  sources: Array<{ label: string; block_id?: number; excerpt?: string }>;
  [k: string]: unknown;
}

export function SettingsPage() {
  useDocumentTitle('Settings');
  const settings = useAsync((s) => api.get<{ settings: SettingsData }>('/settings', s), []);
  const ai = useAsync((s) => api.get<AiStatus>('/ai/status', s), []);
  const { push } = useToasts();
  const [theme, setTheme] = useState<Theme>('system');
  const [goal, setGoal] = useState(6);
  const [offset, setOffset] = useState(0);
  const [share, setShare] = useState(60);
  const [minutes, setMinutes] = useState(60);
  const [lastFoundationWeek, setLastFoundationWeek] = useState(6);
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState<Answer | null>(null);
  const [asking, setAsking] = useState(false);
  const [askError, setAskError] = useState<string | null>(null);

  useEffect(() => {
    if (settings.data) {
      setTheme(settings.data.settings.theme);
      setGoal(settings.data.settings.daily_goal);
      setOffset(settings.data.settings.utc_offset_minutes);
      setShare(settings.data.settings.current_share);
      setMinutes(settings.data.settings.daily_minutes);
      setLastFoundationWeek(settings.data.settings.foundation_until_week);
    }
  }, [settings.data]);

  const save = async (e: FormEvent) => {
    e.preventDefault();
    try {
      const r = await api.patch<{ settings: SettingsData }>('/settings', {
        theme,
        daily_goal: goal,
        utc_offset_minutes: offset,
        current_share: share,
        daily_minutes: minutes,
        foundation_until_week: lastFoundationWeek,
      });
      applyTheme(r.settings.theme);
      push({ kind: 'info', title: 'Settings saved' });
    } catch (err) {
      push({ kind: 'error', title: 'Could not save settings', detail: errorMessage(err) });
    }
  };

  const ask = async (e: FormEvent) => {
    e.preventDefault();
    setAsking(true);
    setAskError(null);
    setAnswer(null);
    try {
      setAnswer(await api.post<Answer>('/ai/ask', { question }));
    } catch (err) {
      setAskError(errorMessage(err));
    } finally {
      setAsking(false);
    }
  };

  const detectOffset = () => setOffset(-new Date().getTimezoneOffset());

  return (
    <>
      <PageHeader title="Settings" />
      <Loadable state={settings}>
        {() => (
          <form className="card" onSubmit={(e) => void save(e)} aria-labelledby="pref-h">
            <h2 id="pref-h">Preferences</h2>
            <fieldset className="field">
              <legend>Theme</legend>
              <div className="choices choices-row">
                {(['system', 'light', 'dark'] as Theme[]).map((t) => (
                  <label key={t} className={`choice ${theme === t ? 'selected' : ''}`}>
                    <input
                      type="radio"
                      name="theme"
                      checked={theme === t}
                      onChange={() => {
                        setTheme(t);
                        applyTheme(t);
                      }}
                    />
                    <span>{t === 'system' ? 'Match my device' : t[0].toUpperCase() + t.slice(1)}</span>
                  </label>
                ))}
              </div>
            </fieldset>
            <div className="field">
              <label htmlFor="goal">Daily learning goal (review questions per day)</label>
              <input id="goal" type="number" min={1} max={30} value={goal} onChange={(e) => setGoal(Math.max(1, Math.min(30, Number(e.target.value) || 1)))} />
              <span className="help">Your Daily Review aims for this many questions. A small goal you meet every day beats a big one you skip.</span>
            </div>
            <fieldset className="field">
              <legend>Daily study time and track allocation</legend>
              <label htmlFor="minutes">Time you want to study per day (minutes)</label>
              <input id="minutes" type="number" min={10} max={480} step={5} value={minutes} onChange={(e) => setMinutes(Math.max(10, Math.min(480, Number(e.target.value) || 10)))} />
              <label htmlFor="share">Split between the two learning tracks</label>
              <input
                id="share"
                className="share-slider"
                type="range"
                min={0}
                max={100}
                step={5}
                value={share}
                onChange={(e) => setShare(Number(e.target.value))}
                aria-valuetext={`${share}% Current Semester Track, ${100 - share}% Foundation Track`}
              />
              <div className="split-bar" aria-hidden="true">
                <span className="track-foundation-fill" style={{ width: `${100 - share}%` }} />
                <span className="track-current-fill" style={{ width: `${share}%` }} />
              </div>
              <span className="help">
                Current Semester Track {share}% ({minutesLabel(Math.round((minutes * share) / 100))}) · Foundation Track {100 - share}% ({minutesLabel(minutes - Math.round((minutes * share) / 100))}).
                The default is 60/40. If one track has nothing left to do, its time goes to the other. Overdue reviews are always included first.
              </span>
            </fieldset>
            <div className="field">
              <label htmlFor="fw">Last week of the Foundation Track</label>
              <input id="fw" type="number" min={1} max={59} value={lastFoundationWeek} onChange={(e) => setLastFoundationWeek(Math.max(1, Math.min(59, Number(e.target.value) || 1)))} />
              <span className="help">
                Weeks 1 to {lastFoundationWeek} are the catch-up material; later weeks belong to the Current Semester Track. This only changes the suggestions made when you import a
                lecture – existing weeks and your progress are never moved.
              </span>
            </div>
            <div className="field">
              <label htmlFor="tz">Time zone offset from UTC (minutes)</label>
              <div className="row">
                <input id="tz" type="number" min={-840} max={840} step={15} value={offset} onChange={(e) => setOffset(Number(e.target.value) || 0)} />
                <button type="button" className="btn btn-ghost" onClick={detectOffset}>
                  Use this device's time zone
                </button>
              </div>
              <span className="help">Determines when your day (and your streak) rolls over.</span>
            </div>
            <button className="btn btn-primary">Save settings</button>
          </form>
        )}
      </Loadable>

      <Loadable state={ai}>
        {(a) => (
          <section className="card" aria-labelledby="ai-h">
            <h2 id="ai-h">AI tutor</h2>
            {a.configured ? (
              <Notice tone="good">Provider “{a.provider}” is configured. Answers are grounded in your lecture passages and cite them.</Notice>
            ) : (
              <Notice tone="warn" title="No AI provider configured">
                {a.setup} Importing, lessons, exercises, grading, spaced repetition and Mini ZH all work without AI.
              </Notice>
            )}
            <div className="grid grid-2">
              <div>
                <h3>Works without AI</h3>
                <ul>{a.works_without_ai.map((x) => <li key={x}>{x}</li>)}</ul>
              </div>
              <div>
                <h3>Requires AI</h3>
                <ul>{a.requires_ai.map((x) => <li key={x}>{x}</li>)}</ul>
              </div>
            </div>
            <form onSubmit={(e) => void ask(e)} className="stack">
              <div className="field">
                <label htmlFor="ask">Ask the tutor about your lectures</label>
                <textarea id="ask" rows={2} value={question} onChange={(e) => setQuestion(e.target.value)} minLength={3} maxLength={1500} required disabled={!a.configured} placeholder={a.configured ? 'e.g. Why must a basis be linearly independent?' : 'Configure an AI provider to enable this.'} />
              </div>
              <button className="btn btn-secondary" disabled={!a.configured || asking}>
                {asking ? 'Thinking…' : 'Ask'}
              </button>
            </form>
            {askError && <p className="form-error">{askError}</p>}
            {answer && (
              <div className="solution">
                <RichText text={answer.answer} />
                {answer.sources?.length > 0 && (
                  <p className="small muted">Sources: {answer.sources.map((s) => s.label).join('; ')}</p>
                )}
              </div>
            )}
          </section>
        )}
      </Loadable>
    </>
  );
}
