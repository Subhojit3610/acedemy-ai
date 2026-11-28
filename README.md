# Acedemy — AI Learning Assistant for Online Degree Students

Acedemy is a learning portal with a set of LLM agents that help students study, practise and get unstuck, help teachers see where students struggle, and help admins debug the platform. It was built as the **Software Engineering project (Jan 2025 term, IIT Madras BS Degree, Team 36)**.

**Stack:** FastAPI · SQLAlchemy + PostgreSQL · LangChain + OpenAI (`gpt-4o-mini`) · Pinecone (vector search / RAG) · Vue 2 · Chart.js · pytest

## Features

### For students
| Feature | How it works | Endpoint(s) |
|---|---|---|
| **AI assistant with memory** | Chat organised by topic. Each reply uses the last 10 messages from the database plus passages retrieved from Pinecone. | `POST /api/conversation`, `/api/topics` |
| **Resource recommender** | RAG over the indexed course textbook; points the student to relevant pages. | `POST /api/resource-recommender` |
| **Study planner** | Student enters subject, level, priority, due date and hours per day. The agent combines the course's lectures and retrieved textbook passages into a day-by-day plan (validated JSON). | `POST /api/study-planner` |
| **Mother-tongue lecture summary** | Key-point summary of a lecture in the student's language (8 Indian languages). Long transcripts are summarised chunk by chunk, then merged. Full transcript translation is also available. | `POST /api/lecture-summary`, `POST /api/mtt-summarizer` |
| **Practice evaluator** | Compares the student's answers with the correct ones, explains the mistakes, and generates extra practice questions on the same concept. | `POST /api/evaluate-practice` |
| **Coding practice** | In-browser editor; code is run against public/private test cases, then the programming-mentor agent suggests optimisations. | `POST /api/evaluate-code`, `POST /api/ai/code-tips` |
| **Assignments & content** | Week-wise lectures, practice and graded MCQs, support tickets. | `/api/get-lecture/...`, `/api/mcq-questions/...`, `/api/create-support-ticket` |

### For teachers
- Student performance dashboard: score distribution and most-missed questions per week (Chart.js).
- **Concept identifier**: for commonly missed questions, the agent names the underlying concept to re-teach. (`POST /api/identify-concept`)

### For admins
- Support-ticket tracker.
- **Bug-fix assistant**: given a bug report, an LLM picks the relevant files from the GitHub repo (via PyGithub), reads them and suggests probable causes. (`POST /api/bug-fix-assistant`)

## How RAG works here

```mermaid
flowchart LR
    PDF[Course textbook PDF] -->|upload_resource.py: chunk 500 chars, 100 overlap| EMB[OpenAI embeddings]
    EMB --> PC[(Pinecone index<br/>namespace per source)]
    Q[Student question] --> QE[Embed query]
    QE -->|top-3 similarity search| PC
    PC --> CTX[Retrieved passages]
    H[(Postgres: last 10 messages)] --> P[Prompt]
    CTX --> P
    Q --> P
    P --> LLM[gpt-4o-mini] --> A[Answer]
```

- **Ingestion** (`backend/app/services/upload_resource.py`): reads the PDF page by page, splits text into ~500-character chunks on word boundaries with ~100 characters of overlap, embeds them, and upserts to Pinecone with ids `page.chunk` (so answers can cite pages).
- **Retrieval** (`backend/app/services/pinecone_service.py`): embeds the query and returns the top-3 matching chunks.
- **Generation**: the agents in `backend/app/agents/` put the retrieved chunks (and chat history, where relevant) into the prompt.

## Project structure

```
backend/
  app/
    agents/     # LLM agents (planner, summarizer, evaluator, mentor, conversation, ...)
    api/        # FastAPI routers
    services/   # Pinecone, OpenAI embeddings, PDF ingestion, logging
    core/       # config, database, models, schemas, auth utils
  tests/        # pytest (LLM and DB are mocked; no API keys needed)
frontend/
  src/components/{student,teacher,admin}/   # Vue pages
```

## Running locally

**Backend**
```bash
cd backend
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # then fill in your own keys and database URL
uvicorn app.main:app --reload  # API at http://127.0.0.1:8000, docs at /docs
```

Index the course textbook once (optional, needed for RAG features):
```bash
python -m app.services.upload_resource "path/to/book.pdf" algorithm_design_by_jon_kleinberg
```

**Frontend**
```bash
cd frontend
npm install
npm run serve                 # app at http://localhost:8080
```

**Tests**
```bash
cd backend && pytest -q
```

## Improvements made after the course submission

- Moved all credentials (OpenAI, Pinecone, GitHub token, database URL) out of the code into environment variables, with `.env.example` files.
- Login now returns a signed **JWT** and answers 401 (not a server crash) for unknown users.
- Pinecone and GitHub clients connect on first use instead of at import, so the app starts and tests run offline.
- Updated LangChain usage to `langchain-core` and pinned dependency versions; removed unused heavy packages (transformers, sentence-transformers, faiss).
- Turned the PDF ingestion script into a CLI with word-boundary, overlapping chunks.
- Rewrote the lecture API tests to mock the database properly and added tests for the planner, summarizer, chunking and login (24 tests).

## Known limitations

- The JWT is issued at login, but backend routes don't verify it yet, so there is no server-side role check.
- Student code in the coding editor runs in a subprocess with a 5-second timeout, without a sandbox. Fine for a demo, not for real users.
- Google sign-in, teacher content upload from the UI, and admin GitHub activity tracking are not built yet.

## Team

Sri Harsha Reddy Sagili · Sukrit Gupta · Sharma Priyanshu Dilip · Subhojit Kumar Patar · Ritwik Ghosh · Sameep Arun Kambli · Vaibhav Gupta
