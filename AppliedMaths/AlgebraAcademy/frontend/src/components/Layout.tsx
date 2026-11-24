import { useEffect, useState } from 'react';
import { NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom';
import { api } from '../api';
import { useAuth, useToasts } from '../state';
import type { Gamification } from '../types';
import { ProgressBar } from './ui';

const NAV = [
  { to: '/', label: 'Dashboard', end: true },
  { to: '/path', label: 'Learning Path' },
  { to: '/review', label: 'Daily Review' },
  { to: '/practice', label: 'Practice' },
  { to: '/concepts', label: 'Concepts' },
  { to: '/assessments', label: 'Assessments' },
  { to: '/stats', label: 'Statistics' },
  { to: '/library', label: 'Material Library' },
  { to: '/settings', label: 'Settings' },
];

export function Layout() {
  const { user, logout } = useAuth();
  const { toasts, dismiss } = useToasts();
  const [menu, setMenu] = useState(false);
  const [game, setGame] = useState<Gamification | null>(null);
  const loc = useLocation();
  const nav = useNavigate();

  useEffect(() => {
    setMenu(false);
    let live = true;
    api
      .get<Gamification>('/gamification')
      .then((g) => live && setGame(g))
      .catch(() => undefined);
    return () => {
      live = false;
    };
  }, [loc.pathname, toasts.length]);

  const signOut = async () => {
    await logout();
    nav('/login');
  };

  return (
    <div className="shell">
      <a href="#main" className="skip-link">
        Skip to content
      </a>
      <header className="topbar">
        <button className="btn btn-ghost" onClick={() => setMenu((m) => !m)} aria-expanded={menu} aria-controls="sidebar">
          Menu
        </button>
        <span className="brand-name">Algebra Academy</span>
        {game && <span className="topbar-xp">Lv {game.level.level} · {game.streak.current}d</span>}
      </header>

      <nav id="sidebar" className={`sidebar ${menu ? 'open' : ''}`} aria-label="Main navigation">
        <div className="brand">
          <span className="brand-mark" aria-hidden="true">
            λ
          </span>
          <span className="brand-name">Algebra Academy</span>
        </div>
        <ul>
          {NAV.map((n) => (
            <li key={n.to}>
              <NavLink to={n.to} end={n.end} className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
                {n.label}
              </NavLink>
            </li>
          ))}
        </ul>
        <div className="sidebar-foot">
          {game && (
            <div className="mini-level" aria-label="Level progress">
              <div className="mini-level-row">
                <strong>Level {game.level.level}</strong>
                <span className="muted small">{game.level.xp} XP</span>
              </div>
              <ProgressBar value={game.level.progress} label="Progress to next level" height={6} />
              <span className="muted small">
                {game.streak.current > 0 ? `${game.streak.current}-day streak` : 'No streak yet'} · best {game.streak.longest}
              </span>
            </div>
          )}
          <div className="user-row">
            <span className="small" title={user?.email}>
              {user?.username}
            </span>
            <button className="btn btn-ghost small" onClick={() => void signOut()}>
              Sign out
            </button>
          </div>
        </div>
      </nav>

      <main id="main" className="main" tabIndex={-1}>
        <Outlet />
      </main>

      <div className="toasts" aria-live="polite" aria-atomic="false">
        {toasts.map((t) => (
          <div key={t.id} className={`toast toast-${t.kind}`} role="status">
            <div>
              <strong>{t.title}</strong>
              {t.detail && <p>{t.detail}</p>}
            </div>
            <button className="btn btn-ghost small" onClick={() => dismiss(t.id)} aria-label="Dismiss notification">
              ×
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
