import { createContext, ReactNode, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { api, setUnauthorizedHandler } from './api';
import type { GameEvents, SettingsData, User } from './types';

// --- theme ---------------------------------------------------------------------------------------

export type Theme = SettingsData['theme'];

export function applyTheme(theme: Theme): void {
  try {
    localStorage.setItem('aa_theme', theme);
  } catch {
    /* storage unavailable: theme still applies for this session */
  }
  const dark = theme === 'dark' || (theme === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches);
  document.documentElement.dataset.theme = dark ? 'dark' : 'light';
}

// --- auth ----------------------------------------------------------------------------------------

interface AuthCtx {
  user: User | null;
  loading: boolean;
  login: (identifier: string, password: string) => Promise<void>;
  register: (username: string, email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthCtx | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const loadSettings = useCallback(async () => {
    try {
      const s = await api.get<{ settings: SettingsData }>('/settings');
      applyTheme(s.settings.theme);
    } catch {
      /* keep the locally stored theme */
    }
  }, []);

  useEffect(() => {
    setUnauthorizedHandler(() => setUser(null));
    api
      .get<{ user: User }>('/auth/me')
      .then((r) => {
        setUser(r.user);
        void loadSettings();
      })
      .catch(() => setUser(null))
      .finally(() => setLoading(false));
    return () => setUnauthorizedHandler(null);
  }, [loadSettings]);

  const value = useMemo<AuthCtx>(
    () => ({
      user,
      loading,
      async login(identifier, password) {
        const r = await api.post<{ user: User }>('/auth/login', { identifier, password });
        setUser(r.user);
        void loadSettings();
      },
      async register(username, email, password) {
        const r = await api.post<{ user: User }>('/auth/register', { username, email, password });
        setUser(r.user);
      },
      async logout() {
        await api.post('/auth/logout', {});
        setUser(null);
      },
    }),
    [user, loading, loadSettings],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthCtx {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth outside AuthProvider');
  return ctx;
}

// --- toasts --------------------------------------------------------------------------------------

export interface Toast {
  id: number;
  kind: 'xp' | 'level' | 'achievement' | 'info' | 'error';
  title: string;
  detail?: string;
}

interface ToastCtx {
  toasts: Toast[];
  push: (t: Omit<Toast, 'id'>) => void;
  dismiss: (id: number) => void;
  announce: (events: GameEvents | undefined | null) => void;
}

const ToastContext = createContext<ToastCtx | null>(null);

export function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([]);
  const next = useRef(1);

  const dismiss = useCallback((id: number) => setToasts((t) => t.filter((x) => x.id !== id)), []);
  const push = useCallback(
    (t: Omit<Toast, 'id'>) => {
      const id = next.current++;
      setToasts((list) => [...list.slice(-3), { ...t, id }]);
      window.setTimeout(() => dismiss(id), t.kind === 'achievement' || t.kind === 'level' ? 6500 : 4000);
    },
    [dismiss],
  );
  const announce = useCallback(
    (e: GameEvents | undefined | null) => {
      if (!e) return;
      if (e.xp_gained > 0) push({ kind: 'xp', title: `+${e.xp_gained} XP`, detail: e.streak > 0 ? `${e.streak}-day streak` : undefined });
      if (e.level_up) push({ kind: 'level', title: `Level ${e.level} reached`, detail: 'Your knowledge is compounding.' });
      for (const a of e.achievements ?? []) push({ kind: 'achievement', title: a.name, detail: `${a.description} (+${a.xp_reward} XP)` });
    },
    [push],
  );
  const value = useMemo(() => ({ toasts, push, dismiss, announce }), [toasts, push, dismiss, announce]);
  return <ToastContext.Provider value={value}>{children}</ToastContext.Provider>;
}

export function useToasts(): ToastCtx {
  const ctx = useContext(ToastContext);
  if (!ctx) throw new Error('useToasts outside ToastProvider');
  return ctx;
}
