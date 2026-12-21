# CoursePilot progress

## Local snapshot · 2026-12-20

CoursePilot turns selected PDF pages into targeted practice questions with solutions. The working tree includes a CLI and a local web app. The README still describes web support as planned. At handoff, the API, shared service, frontend and several tests were untracked, with additional edits to tracked Python files. This snapshot reflects source inspection only. Tests, builds and live generation were not run.

## How it works

- `main.py` initializes SQLite, supports generation and review of saved sets, reveals solutions and exports JSON via `storage.py`.
- `frontend/src/App.jsx` connects a React 19 generation form, saved-set list and question cards with revealable solutions. `api.js` uses fetch against `http://127.0.0.1:8000`. Vite serves the UI on port 5173, allowed by FastAPI CORS on localhost and 127.0.0.1.
- `api.py` exposes `GET /practice-sets`, `GET /practice-sets/{practice_set_id}` and multipart `POST /practice-sets/generate`. Uploads are temporary. Limits are 20 MiB, 1–10 consecutive pages and 1–10 questions. Difficulty options are easy, medium, hard and mixed. Generation returns `{id, practice_set}`, while detail returns the set directly.
- Both entry points call `practice_service.create_practice_set`. PyMuPDF renders pages as temporary images. `practice_generator.py` requests structured JSON through google-genai using `gemini-3.1-flash-lite`. `validator.py` checks count and required fields, without verifying answer correctness. The service adds the PDF filename stem as course, page range, timestamp and requested settings before saving.
- `database.py` saves sets and linked questions in one SQLite transaction in `data/coursepilot.db`. Initialization migrates missing metadata columns. The attempts table and `record_attempt` exist only at the database layer.

## Suggested next steps

1. Make a fresh checkout usable. Ensure the ignored `data/` directory and schema exist on API startup. Only the CLI currently calls initialization on launch. Add a temporary-database startup test and document Python dependencies including FastAPI, python-multipart, an ASGI server such as Uvicorn, pytest and HTTPX for TestClient. Frontend dependencies and dev/build/lint scripts are in `frontend/package.json`.
2. Make tests independent of local files. `test_integration.py` and `test_storage.py` read ignored JSON at import time, and the latter writes a copy during collection. Replace with fixtures and temporary paths. Existing tests cover validation, storage, migrations, rollback, attempts, temporary files and selected API cases. Add a mocked generation round trip through POST, list and detail.
3. Refresh saved sets after generation. The list fetches only on mount, so a newly displayed set can be missing from the list until reload.
4. Consider exposing attempt tracking through the API and UI, then using results to target future practice. Other AI study resources are a longer-term goal.
