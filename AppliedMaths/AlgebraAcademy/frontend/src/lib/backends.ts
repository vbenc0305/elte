import { api } from '../api';
import type { QuestionBackend } from '../components/Feedback';
import type { AttemptResponse, ReviewAnswerResponse, GameEvents, Solution } from '../types';

/** Backend for lesson and practice exercises (`/api/exercises/...`). */
export function exerciseBackend(id: number, onAttempt?: (r: AttemptResponse) => void): QuestionBackend {
  return {
    async attempt(submission, hintsUsed, seconds) {
      const r = await api.post<AttemptResponse>(`/exercises/${id}/attempt`, { submission, hints_used: hintsUsed, duration_seconds: seconds });
      onAttempt?.(r);
      return r;
    },
    hint: (n, step) => api.get(`/exercises/${id}/hint?n=${n}${step !== undefined ? `&step=${step}` : ''}`),
    reveal: (hintsUsed) => api.post<{ solution: Solution; events: GameEvents }>(`/exercises/${id}/reveal`, { hints_used: hintsUsed }),
    stepCheck: (index, submission) => api.post(`/exercises/${id}/step-check`, { index, submission }),
  };
}

/** Backend for daily-review items. Each item can be answered once; the solution is shown afterwards. */
export function reviewBackend(itemId: number, exerciseId: number, onAnswer: (r: ReviewAnswerResponse) => void): QuestionBackend {
  return {
    async attempt(submission, hintsUsed, seconds) {
      const r = await api.post<ReviewAnswerResponse>(`/review/items/${itemId}/answer`, { submission, hints_used: hintsUsed, duration_seconds: seconds });
      onAnswer(r);
      return r;
    },
    hint: (n) => api.get(`/review/items/${itemId}/hint?n=${n}`),
    stepCheck: exerciseId ? (index, submission) => api.post(`/exercises/${exerciseId}/step-check`, { index, submission }) : undefined,
  };
}
