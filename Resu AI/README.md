# Resu AI

Resu AI is an AI-powered semantic resume-to-job-description matching and ranking system. The web interface uses FastAPI, Jinja2 templates, and one shared stylesheet and script.

## Features

- PDF/DOCX resume ingestion
- Job description parsing
- SBERT embeddings with TF-IDF fallback
- FAISS indexing with an in-memory cosine fallback
- Configurable composite scoring
- Counterfactual bias auditing
- Optional LLM explanations with transparent template fallback
- FastAPI REST API and Jinja2 browser interface
- SQLite persistence

## Project structure

```text
app/
  main.py                 API routes and page routes
  db.py                   SQLite queries and schema
  models.py               Parsed resume and job data models
  skills.py               Shared skill vocabulary
  parsers/                Resume and job text extraction
  services/               Embeddings, scoring, explanations, bias audit
  templates/              Shared layout and page templates
    auth/                 Login and sign-up
    recruiter/            Recruiter workspace
    candidate/            Candidate profile workspace
  static/
    css/app.css           Shared visual theme
    js/app.js             Page interactions and API calls
tests/                    Parser, scoring, and API tests
eval/                     Small labeled-ranking evaluation helper
```

The backend is organized by responsibility: `main.py` connects routes, parsers turn documents into structured data, services calculate and explain scores, and templates render the pages. The stylesheet and browser script are shared rather than repeated in each page.

## Quick start

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000` for the landing page, `http://127.0.0.1:8000/login` or `/signup` for authentication, and `http://127.0.0.1:8000/docs` for Swagger. Recruiter and candidate accounts open their corresponding workspace at `/dashboard`.

## API

- `POST /resumes` — upload one PDF or DOCX resume
- `POST /jobs` — create a job from text or a PDF/DOCX file
- `GET /match/{job_id}` — rank every uploaded resume
- `GET /health`
- `GET /metrics`
- `POST /audit/{job_id}`

The upload forms accept `multipart/form-data`. The jobs endpoint accepts `raw_text` or `file`.

## Configuration

Copy `.env.example` to `.env`. Scoring weights and the bias threshold are configurable through environment variables.

## Tests

```powershell
pytest -q
```

## Docker

```powershell
docker compose up --build
```
