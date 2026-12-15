import allQuestions from "./data/questions.js";

export const EXAM_SIZE = 30;
export const LABELS = ["A", "B", "C", "D"];

function shuffle(list) {
  const a = [...list];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

export function totalQuestions() {
  return allQuestions.length;
}

// Pick 30 random questions, ask the server (Gemini) for the answers, shuffle the options locally.
export async function startExam() {
  const picked = shuffle(allQuestions).slice(0, EXAM_SIZE);
  const res = await fetch("/api/generate-exam", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ questions: picked.map(({ id, section, q }) => ({ id, section, q })) }),
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(body.error || `Server error ${res.status}`);

  const answers = new Map(body.answers.map((a) => [a.id, a]));
  return picked.map((q, index) => {
    const a = answers.get(q.id);
    const options = shuffle([
      { text: a.correct, correct: true },
      ...a.wrong.map((text) => ({ text, correct: false })),
    ]);
    return { ...q, index, options, explanation: a.explanation };
  });
}
