# CoursePilot progress

## Current status

CoursePilot turns selected PDF pages into targeted practice questions with solutions. The local app supports a CLI and a React home dashboard, library and single-question study view. The README includes a browser demo and setup for a credential-free sample.

## How it works

- `main.py` initializes SQLite, supports generation and review of saved sets, reveals solutions and exports JSON via `storage.py`.
- `frontend/src/App.jsx` connects a React 19 generation form, saved-set list and question cards with revealable solutions. `api.js` uses fetch against `http://127.0.0.1:8000`. Vite serves the UI on port 5173, allowed by FastAPI CORS on localhost and 127.0.0.1.
- `api.py` exposes `GET /practice-sets`, `GET /practice-sets/{practice_set_id}` and multipart `POST /practice-sets/generate`. Startup initializes SQLite. POST /practice-sets/sample saves three original linear algebra questions with the same SQLite workflow. Uploads are temporary. Limits are 20 MiB, 1–10 consecutive pages and 1–10 questions. Difficulty options are easy, medium, hard and mixed. Generation returns `{id, practice_set}`, while detail returns the set directly.
- Both entry points call `practice_service.create_practice_set`. PyMuPDF renders pages as temporary images. `practice_generator.py` requests structured JSON through google-genai using `gemini-3.1-flash-lite`. `validator.py` checks count and required fields, without verifying answer correctness. The service adds the PDF filename stem as course, page range, timestamp and requested settings before saving.
- `database.py` saves sets and linked questions in one SQLite transaction in `data/coursepilot.db`. Initialization migrates missing metadata columns. Generated sets are reloaded after saving so both generation and saved-set responses include SQLite question IDs.
- `POST /attempts` validates JSON with `AttemptCreate` and calls `record_attempt` to save the question ID, correctness and timestamp. It returns `201` with the attempt ID and maps the foreign-key failure for a missing question to `404`. After revealing a solution in React, “Got it wrong” sends the question ID and `false`, and “Got it right” sends the question ID and `true`.
- React renders math with KaTeX and waits for save confirmation before advancing. Attempt history persists in SQLite. Leaving a session resets its in-memory summary.
- Library users can create a named course, assign or move sets, and filter by course or Unassigned. The nullable `practice_sets.course_id` foreign key preserves legacy sets and their PDF labels. New sets also start unassigned.
- `GET /courses/{course_id}/progress` counts correct and total attempts across assigned sets, including retries. The UI always shows both the running count and the percentage. The query merges topic labels that differ only by surrounding spaces or ASCII capitalization. It does not resolve synonyms.
- The course slice passed 23 pytest tests, lint and a Vite build. An isolated mobile browser check covered creating a course, assigning an existing set with an attempt, displaying the score, and unassigning the set.
- `GET /courses/{course_id}/mistakes` returns questions whose latest recorded attempt was wrong, newest mistakes first. The Library opens them in the shared study view and preserves the course filter on return. A correct retry clears a question immediately, and a later wrong answer puts it back. The queue comes from existing attempts and requires no migration or Gemini call.
- Mistake review passed an isolated mobile browser check. The API tests verify that a correct retry clears a question and adds to running topic progress.
- `GET /courses/{course_id}/targeted-practice` recommends the lowest running accuracy among topics with recorded misses. It breaks accuracy ties by distinct unresolved mistakes, then by total attempts. It recommends a topic even after a successful retry clears its queue or when too few fresh questions are saved.
- A targeted session includes a retry when a mistake remains unresolved, plus two fresh questions scored separately. Saved questions with no recorded attempts come first. Exact duplicate saved prompts do not supply fresh questions. `Generate more` asks for PDF pages on the recommended topic, requests only the missing questions, and saves them under the selected course.
- Targeted practice passed 25 pytest tests, frontend lint and build. An isolated browser check reproduced a 1-of-13 Projections score with no unresolved mistakes, uploaded a real PDF with Gemini mocked, completed the fresh-only session and reopened the generated set's course library.
- Milestone 1 passed 22 pytest tests, lint and a production build locally and in GitHub Actions on commit `6a65e11`. A browser walkthrough exercised the sample, save failure and retry, results and mobile layout with isolated SQLite. Gemini was mocked for generation.
- Remaining limits include self-rated answers and no independent mathematical validation. A retry after a lost server response could duplicate an attempt.

## Agreed roadmap

1. Portfolio release for January recruiting. Published on `main` after Owen reviewed the demo. AI handled UI, setup, documentation and additional test coverage on top of Owen’s attempt endpoint, persistence work and button integration.
2. Personalization (in progress). Course organization, running topic progress, mistake review and targeted practice with a PDF-backed generation fallback are implemented. Next, evaluate whether recommendations are useful in real study sessions.
3. AI reliability and exam preparation. Evaluate correctness and source grounding against reviewed examples, then explore timed sessions and exam goals.
4. Expand based on student feedback. Validate demand before adding scheduling, adaptive difficulty or agents.

At each milestone review demo quality, measured outcomes and interview readiness against Owen's other recruiting and coursework commitments.
