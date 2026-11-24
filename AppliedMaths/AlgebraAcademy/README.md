# Algebra Academy

A gamified, adaptive learning platform that turns university lecture material (PDF, DOCX, TXT, Markdown) into
structured chapters, guided and independent practice, a mandatory **Mini ZH** (80 % pass mark), remedial lessons,
spaced repetition, per-topic weakness detection, XP, levels, streaks and achievements.

Subject → Chapter → Topic → Lesson → Exercise. The first subject is university Algebra; further subjects only need
new rows (the schema and UI are subject-agnostic).

## Two learning tracks

The semester is under way, so the app keeps two independent paths on one learning engine:

| | Foundation Track | Current Semester Track |
|---|---|---|
| Purpose | Catch up and consolidate Weeks 1–6 | Stay up to date, Week 7 onwards |
| Weeks | Fixed by the "last foundation week" setting | Created dynamically as lectures are imported |
| Progress | Own completion %, chapter statuses, Mini ZH history, XP, stats, mastery, remedial queue | Same, measured separately |

* **Import** – in the Material Library choose the track and week for each lecture; the next university week is
  suggested automatically, several documents can share a week and importing never overwrites weeks or progress. A
  document can be reassigned later without losing progress.
* **Dashboard** – two clearly labelled, differently coloured panels (Foundation Track / Current Semester Track), the
  unified **Daily learning plan** and an optional combined overview that lists the two tracks side by side (percentages
  are never merged).
* **Daily planner** – one plan for both tracks. Priorities: overdue reviews → current semester material → foundation
  weaknesses → Mini ZH → reinforcement. The time split is configurable in *Settings* (default 60 % current / 40 %
  foundation of 60 minutes).
* **Concepts** – a shared concept layer links topics across weeks and tracks (e.g. eigenvalues in Week 4 and Week 7).
  Weak prerequisites trigger a short revision recommendation before a dependent chapter; strong ones give a head
  start. Shared mastery informs recommendations but never completes or unlocks a chapter.
* **Statistics** – separate pages for each track plus an optional combined view.

## Stack

| Layer    | Technology |
|----------|------------|
| Backend  | Python, FastAPI, SQLite (versioned SQL migrations), SymPy for mathematical validation |
| Frontend | Vite, React 18, TypeScript (strict), react-router 6, KaTeX, hand-written CSS (light/dark) |
| Auth     | scrypt password hashes, httpOnly `aa_session` cookie (or Bearer token), per-user data isolation |
| AI       | Optional provider abstraction (OpenAI-compatible); everything works without it |

## Run it

### Quick start

**On Windows (PowerShell or CMD):**
```powershell
.\start.ps1
```
*Or double-click `start.bat` in File Explorer or run `.\start.bat`.*

**On Linux / macOS / Git Bash:**
```bash
./start.sh
```

This starts both the FastAPI backend (`http://localhost:8000`) and the Vite React frontend (`http://localhost:5173`) concurrently with hot-reload enabled.

### Manual / Step-by-step

```powershell
# one-time backend setup
cd AppliedMaths/AlgebraAcademy
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r backend\requirements.txt

# one-time frontend setup + production build
cd frontend
npm.cmd install
npm.cmd run build

# serve API + built UI on http://localhost:8000
cd ..\backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app_factory --factory --port 8000
```

Development with hot reload: run the backend as above, then `npm.cmd run dev` in `frontend`
(http://localhost:5173, `/api` is proxied to port 8000).

First use: register an account, open **Material Library**, pick the learning track (and week) and either upload a
lecture or import the clearly labelled **sample lectures** (for trying the app only; they go into the selected track).

### Configuration (environment variables)

| Variable | Default | Meaning |
|---|---|---|
| `AA_DATABASE_PATH` | `backend/data/algebra_academy.db` | SQLite file (created and migrated on start) |
| `AA_SESSION_DAYS` | `30` | session lifetime |
| `AA_COOKIE_SECURE` | `0` | set `1` behind HTTPS |
| `AA_MAX_UPLOAD_MB` | `25` | upload size limit |
| `AA_FRONTEND_DIST` | `frontend/dist` | built UI served by the backend |
| `AA_CORS_ORIGINS` | `http://localhost:5173` | comma-separated origins |
| `AA_AI_PROVIDER` | `none` | `none` or `openai` (any OpenAI-compatible endpoint) |
| `AA_AI_API_KEY` | – | never stored in the repo |
| `AA_AI_MODEL` | – | model name |
| `AA_AI_BASE_URL` | `https://api.openai.com/v1` | endpoint |

### Tests

```powershell
cd backend ; ..\.venv\Scripts\python.exe -m pytest -q       # unit + integration + end-to-end workflow
cd frontend; npm.cmd test; npm.cmd run typecheck           # pure-function tests + strict type check
```

`backend/tests/test_e2e_workflow.py` drives the whole Definition of Done over the real HTTP API: import → theory →
guided → practice → failed Mini ZH → exactly five remedial lessons → different retake → pass → next chapter unlocks →
spaced repetition entries → review on a later (simulated) day → persistence across a restart.

## What needs AI, what does not

| Works without AI | Needs `AA_AI_PROVIDER` configured |
|---|---|
| Upload/import and structure detection (rule-based), source viewer | Free-form "Ask the material" answers by an LLM |
| Lessons built from the source blocks, with supplements labelled | LLM-written paraphrase or extra explanations |
| Template-based exercise generation with SymPy-verified answers | |
| Mini ZH, remedial lessons, spaced repetition, analytics, gamification | |
| Retrieval-only "Ask" mode (shows the best matching source passages) | |

When AI is enabled, answers are grounded on retrieved source blocks with citations; ungrounded output is flagged.

## Known limitations

* PDF extraction is text-only: formulas lose their layout and scanned PDFs (no OCR) yield nothing. Warnings are
  shown at import; the original page is always viewable next to the generated content.
* Proof answers are graded by a rubric the student self-assesses. This is explicitly **not** formal verification.
* Automatic math grading asks for clarification (`needs_clarification` / `unreadable_math`) instead of marking
  uncertain input wrong.
* There is no browser-level E2E suite; the workflow is covered at HTTP level by the backend E2E test and the
  frontend has unit tests for its pure logic only.
* Single-node SQLite; sufficient for a personal learning tool.

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for design details.
