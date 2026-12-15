import { useState } from "react";
import { startExam, totalQuestions, EXAM_SIZE, LABELS } from "./exam.js";

export default function App() {
  const [phase, setPhase] = useState("home"); // home | loading | exam | results
  const [exam, setExam] = useState([]);
  const [chosen, setChosen] = useState({}); // question index -> option index
  const [current, setCurrent] = useState(0);
  const [error, setError] = useState("");

  async function begin() {
    setError("");
    setPhase("loading");
    try {
      const questions = await startExam();
      setExam(questions);
      setChosen({});
      setCurrent(0);
      setPhase("exam");
    } catch (e) {
      setError(e.message);
      setPhase("home");
    }
  }

  if (phase === "loading") {
    return (
      <main className="card center">
        <div className="spinner" />
        <h2>Gemini is writing your exam…</h2>
        <p className="muted">Generating answers for {EXAM_SIZE} questions. This takes a few seconds.</p>
      </main>
    );
  }

  if (phase === "exam") {
    const q = exam[current];
    const answered = Object.keys(chosen).length;
    return (
      <main className="card">
        <header className="bar">
          <span className="muted">{q.section}</span>
          <span className="muted">
            Question {current + 1} / {exam.length} · answered {answered}
          </span>
        </header>
        <h2>{q.q}</h2>
        <div className="options">
          {q.options.map((o, i) => {
            const picked = chosen[current];
            const revealed = picked !== undefined;
            let cls = "option";
            if (revealed && o.correct) cls += " right";
            else if (revealed && picked === i) cls += " wrongpick";
            return (
              <button
                key={i}
                className={cls}
                disabled={revealed}
                onClick={() => setChosen({ ...chosen, [current]: i })}
              >
                <b>{LABELS[i]}</b>
                <span>{o.text}</span>
              </button>
            );
          })}
        </div>
        {chosen[current] !== undefined && (
          <div className={"feedback " + (q.options[chosen[current]].correct ? "ok" : "bad")}>
            <b>{q.options[chosen[current]].correct ? "Correct!" : "Wrong."}</b>{" "}
            {!q.options[chosen[current]].correct && (
              <>The correct answer is <b>{LABELS[q.options.findIndex((o) => o.correct)]}</b>. </>
            )}
            {q.explanation}
          </div>
        )}
        <div className="nav">
          {exam.map((_, i) => (
            <button
              key={i}
              className={"dot" + (i === current ? " current" : "") + (chosen[i] !== undefined ? " done" : "")}
              onClick={() => setCurrent(i)}
            >
              {i + 1}
            </button>
          ))}
        </div>
        <footer className="bar">
          <button disabled={current === 0} onClick={() => setCurrent(current - 1)}>
            Previous
          </button>
          {current < exam.length - 1 ? (
            <button onClick={() => setCurrent(current + 1)}>Next</button>
          ) : null}
          <button
            className="primary"
            onClick={() => {
              if (answered < exam.length && !window.confirm(`${exam.length - answered} question(s) unanswered. Submit anyway?`)) return;
              setPhase("results");
            }}
          >
            Submit exam
          </button>
        </footer>
      </main>
    );
  }

  if (phase === "results") {
    const score = exam.filter((q, i) => q.options[chosen[i]]?.correct).length;
    return (
      <main className="card">
        <h1>
          Score: {score} / {exam.length} ({Math.round((score / exam.length) * 100)}%)
        </h1>
        <button className="primary" onClick={begin}>
          New exam (fresh answers)
        </button>
        <button onClick={() => setPhase("home")}>Home</button>
        {exam.map((q, i) => {
          const ok = q.options[chosen[i]]?.correct;
          return (
            <section key={q.id} className={"review " + (ok ? "ok" : "bad")}>
              <p className="muted">
                {i + 1}. {q.section} · {ok ? "correct" : chosen[i] === undefined ? "unanswered" : "wrong"}
              </p>
              <h3>{q.q}</h3>
              {q.options.map((o, k) => (
                <div
                  key={k}
                  className={"ans" + (o.correct ? " right" : "") + (chosen[i] === k && !o.correct ? " wrongpick" : "")}
                >
                  <b>{LABELS[k]}</b> {o.text}
                </div>
              ))}
              {q.explanation && <p className="muted">{q.explanation}</p>}
            </section>
          );
        })}
      </main>
    );
  }

  return (
    <main className="card center">
      <h1>Principles of AI – Exam Simulator</h1>
      <p className="muted">
        {EXAM_SIZE} random questions from a pool of {totalQuestions()}. Every start, Gemini writes new answers:
        one correct, three wrong – so you cannot memorise option positions or wording.
      </p>
      {error && <p className="error">{error}</p>}
      <button className="primary big" onClick={begin}>
        Start exam
      </button>
    </main>
  );
}
