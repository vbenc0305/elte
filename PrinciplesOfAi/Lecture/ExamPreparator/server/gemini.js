// Server-side Gemini integration. The API key never reaches the browser.
const SYSTEM_PROMPT = `You are an examiner for the university course "Principles of Artificial Intelligence" (ELTE).
You write multiple-choice answer options for given exam questions.

For EACH question return:
- "correct": exactly ONE correct answer.
- "wrong": exactly THREE wrong answers (distractors).
- "explanation": one or two sentences explaining why the correct answer is right.

Rules:
- Questions of the form "Which is NOT ..." / "What is NOT ...": the "correct" answer is the statement that is NOT true (the odd one out), and the three wrong answers must be TRUE statements.
- Questions of the form "Which is true ...": the correct answer is the true statement, the three wrong ones are false.
- The original question has no printed options, so make every option self-contained and understandable without seeing the others.
- Distractors must be plausible, tempting and exactly wrong (typical misconceptions, confusion with a neighbouring concept, a swapped condition, a wrong number, a wrong formula). They must NOT be silly, and they must NOT be partly correct.
- Nothing may be guessable from form: the correct answer must not be systematically the longest, most detailed, or most hedged option. Keep all four options similar in length and style.
- The four options of a question must be different from each other and must not overlap in meaning.
- Use the terminology of the course (Gregorics-style AI course): representation graph, state space graph, delta-graph, global workspace, search rules, control strategy (tentative / irrevocable), backtracking (BT1, BT2, BT3), graph search with open/closed nodes and parent pointers (pi), evaluation function f, cost g, heuristic h, optimal cost h*, A / A* / A^c algorithms, monotone (consistent) heuristic, admissibility, alpha-beta, minimax, evolutionary algorithms, machine learning basics.
- Be factually accurate. When a question refers to a formula, give the formula in plain text, e.g. "f(n) = g(n) + h(n)".
- Do not reveal the answer position and do not prefix options with letters.
- Write in English.`;

const RESPONSE_SCHEMA = {
  type: "ARRAY",
  items: {
    type: "OBJECT",
    properties: {
      id: { type: "INTEGER" },
      correct: { type: "STRING" },
      wrong: { type: "ARRAY", items: { type: "STRING" } },
      explanation: { type: "STRING" },
    },
    required: ["id", "correct", "wrong", "explanation"],
    propertyOrdering: ["id", "correct", "wrong", "explanation"],
  },
};

function buildPrompt(questions, notes) {
  const list = questions.map((q) => `${q.id}. [${q.section}] ${q.q}`).join("\n");
  const notesBlock = notes.trim()
    ? `\nCourse notes provided by the student (treat them as authoritative where they conflict with your own knowledge):\n"""\n${notes.trim()}\n"""\n`
    : "";
  return `${notesBlock}\nGenerate the answer options for these ${questions.length} questions. Return a JSON array with one object per question, using the given question ids.\n\n${list}`;
}

// Statuses / messages that mean "this model is unusable right now" -> try the next model.
const SWITCH_STATUSES = new Set([404, 429, 500, 503, 504]);
const SWITCH_MESSAGE = /no longer available|not found|not supported|quota|exhausted|rate.?limit|overloaded|unavailable|high demand|billing|free tier/i;

async function callGemini({ apiKey, model, prompt }) {
  const url = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(model)}:generateContent`;
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json", "x-goog-api-key": apiKey },
    body: JSON.stringify({
      systemInstruction: { parts: [{ text: SYSTEM_PROMPT }] },
      contents: [{ role: "user", parts: [{ text: prompt }] }],
      generationConfig: {
        temperature: 1,
        responseMimeType: "application/json",
        responseSchema: RESPONSE_SCHEMA,
      },
    }),
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) {
    const msg = body?.error?.message || `HTTP ${res.status}`;
    const err = new Error(`Gemini API error (${model}): ${msg}`);
    err.status = res.status === 400 || res.status === 403 ? 502 : res.status;
    err.switchModel = SWITCH_STATUSES.has(res.status) || SWITCH_MESSAGE.test(msg);
    // Bad key / malformed request: no other model will help.
    err.fatal = !err.switchModel && res.status >= 400 && res.status < 500;
    throw err;
  }
  const parts = body?.candidates?.[0]?.content?.parts ?? [];
  const text = parts.filter((p) => !p.thought).map((p) => p.text ?? "").join("");
  if (!text) throw new Error("Gemini returned an empty response");
  return JSON.parse(text);
}

function normalise(items, questions) {
  const byId = new Map(items.map((i) => [i.id, i]));
  return questions.map((q) => {
    const item = byId.get(q.id);
    if (!item || typeof item.correct !== "string" || !Array.isArray(item.wrong)) {
      throw new Error(`Missing or malformed answer for question ${q.id}`);
    }
    const correct = item.correct.trim();
    const seen = new Set([correct.toLowerCase()]);
    const wrong = [];
    for (const w of item.wrong) {
      const t = String(w).trim();
      if (t && !seen.has(t.toLowerCase())) {
        seen.add(t.toLowerCase());
        wrong.push(t);
      }
    }
    if (!correct || wrong.length < 3) throw new Error(`Question ${q.id} lacks 3 distinct wrong answers`);
    return { id: q.id, correct, wrong: wrong.slice(0, 3), explanation: String(item.explanation ?? "").trim() };
  });
}

// Models that just failed with quota/availability errors are skipped for a while.
const COOLDOWN_MS = 10 * 60 * 1000;
const coolingDown = new Map(); // model -> timestamp until which it is skipped

export function parseModels(env) {
  const list = (env.GEMINI_MODELS || env.GEMINI_MODEL || "")
    .split(",")
    .map((m) => m.trim())
    .filter(Boolean);
  return list.length ? list : DEFAULT_MODELS;
}

export const DEFAULT_MODELS = [
  "gemini-3.5-flash-lite",
  "gemini-3.5-flash",
  "gemini-3.1-flash-lite",
  "gemini-flash-lite-latest",
  "gemini-flash-latest",
];

// Tries the models in order. Quota/availability errors switch to the next model;
// malformed output is retried once on the same model before moving on.
export async function generateAnswers({ questions, apiKey, models, notes }) {
  if (!apiKey) {
    const err = new Error("GEMINI_API_KEY is not set. Add your key to .env and restart the dev server.");
    err.status = 500;
    throw err;
  }
  const prompt = buildPrompt(questions, notes);
  const now = Date.now();
  const active = models.filter((m) => (coolingDown.get(m) ?? 0) <= now);
  const order = active.length ? active : models; // everything cooling down: try all again
  const errors = [];
  console.log(`\n[gemini] Exam requested: ${questions.length} questions, models in order: ${order.join(", ")}`);

  for (const model of order) {
    for (let attempt = 0; attempt < 2; attempt++) {
      const started = Date.now();
      console.log(`[gemini] -> ${model} (attempt ${attempt + 1})`);
      try {
        const answers = normalise(await callGemini({ apiKey, model, prompt }), questions);
        coolingDown.delete(model);
        const secs = ((Date.now() - started) / 1000).toFixed(1);
        console.log(`[gemini] OK ${model}: generated answers for ${answers.length}/${questions.length} questions (1 correct + 3 wrong each) in ${secs}s`);
        for (const [i, a] of answers.entries()) {
          const q = questions.find((x) => x.id === a.id);
          console.log(`  ${String(i + 1).padStart(2)}. [${q.section}] ${q.q.slice(0, 70)}\n      correct: ${a.correct.slice(0, 110)}`);
        }
        return { answers, model };
      } catch (e) {
        if (e.fatal) {
          e.status = e.status ?? 502;
          throw e;
        }
        if (e.switchModel) {
          coolingDown.set(model, Date.now() + COOLDOWN_MS);
          console.warn(`[gemini] ${model} unavailable, switching model: ${e.message}`);
          errors.push(e.message);
          break; // next model
        }
        console.warn(`[gemini] ${model} returned unusable output, ${attempt === 0 ? "retrying" : "giving up on this model"}: ${e.message}`);
        errors.push(e.message); // malformed output / network hiccup: retry once
      }
    }
  }
  const err = new Error(`All Gemini models failed. Last errors: ${errors.slice(-3).join(" | ")}`);
  err.status = 502;
  throw err;
}

export function isValidRequest(body) {
  return (
    body &&
    Array.isArray(body.questions) &&
    body.questions.length > 0 &&
    body.questions.length <= 60 &&
    body.questions.every((q) => Number.isInteger(q.id) && typeof q.q === "string" && typeof q.section === "string")
  );
}
