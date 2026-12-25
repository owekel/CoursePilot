# CoursePilot

Turn selected pages of university course notes into practice questions. Work through one problem at a time, reveal the solution, and mark what you got right or want to review.

**[Watch a sample session](docs/session.gif)** · [View a worked solution](docs/practice.png) · [Run locally](#run-locally)

![CoursePilot demo showing a three-question linear algebra session and its results](docs/session.gif)

## Run locally

Tested with Python 3.14 and Node.js 24. Start both terminals in the repository root. The sample uses the local API and SQLite, so you can try the full practice flow without a PDF or credentials.

**Terminal 1 · API** (macOS or Linux)

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn api:app --reload
```

**Terminal 2 · Web app**

```sh
cd frontend
npm ci
npm run dev
```

Open [CoursePilot](http://localhost:5173) and select **Start sample**. Reveal a solution, rate your answer and advance. After three questions, view the session summary. The library retains the set, and starting it again records new attempts. [Interactive API documentation](http://127.0.0.1:8000/docs) is available while the backend runs.

### Generate from your notes

For optional live generation, use a confirmed free-tier Gemini project. Supply `GEMINI_API_KEY` in the backend process environment before starting the server. Keep credentials out of the browser and repository. Choose **New set** and select a PDF up to 20 MiB, 1–10 consecutive pages, 1–10 questions and a difficulty. The backend sends images of the selected pages to Gemini. Only submit material you can share.

The CLI is also available via `python main.py` with the virtual environment active. It supports generating, reviewing and exporting sets as JSON.

### Organize sets and see progress

Open **Library**, add a course such as **MATH 115**, and use **Assign course** on each relevant set. Existing sets start unassigned and retain their original titles and attempts. Select a course under **Show sets** to see the running count and percentage of correct attempts by topic, including retries.

Choose **Review mistakes** to retry questions you most recently marked wrong, newest mistakes first. A correct retry clears the question from the queue immediately and counts toward topic progress. The full attempt history remains in SQLite.

**Targeted practice** recommends the topic with the lowest running accuracy among topics with recorded misses. Distinct unresolved mistakes break accuracy ties. A session includes a retry when there is an unresolved mistake, plus two fresh questions with a separate score. Saved questions come first. If you need more, **Generate more** opens the PDF form with the course and topic filled in and generates only the missing questions.

## How it works

```mermaid
flowchart LR
    UI[React + KaTeX] --> API[FastAPI]
    API --> S[Sample questions]
    API --> P[Practice service]
    CLI[Python CLI] --> P
    P --> R[PyMuPDF] --> G[Gemini] --> V[Validation]
    V --> DB[(SQLite)]
    S --> DB
    API -->|Read sets and record attempts| DB
```

- **Generation** renders selected pages in a temporary directory, requests structured questions and checks the question count and required fields. Generated math and solutions can contain errors.
- **Persistence** writes each set and its questions in one transaction. Reading it back gives each question a stable database ID. The API creates the local schema in `data/coursepilot.db` at startup.
- **Practice** sends the question ID and a self-assessed result to `POST /attempts`. A foreign key protects against orphaned attempts. The UI waits for confirmation before counting the answer. Session summaries live in React, while attempt history persists in SQLite.

## Verification

Run these from the project root with the Python environment active and frontend dependencies installed.

```sh
python -m pytest -q
npm --prefix frontend run lint
npm --prefix frontend run build
```

Tests use temporary storage and mocked AI generation. Coverage includes database rollback and migration, invalid uploads, PDF rendering through saved-set retrieval, and attempt recording against real SQLite. GitHub Actions runs the checks on pushes and pull requests.

## Direction

CoursePilot is a single-user local app. Saved practice works without a Gemini key. Optional generation needs a free-tier key and a PDF that covers the topic.
