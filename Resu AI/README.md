# ResuMatch AI

ResuMatch AI is an AI-powered semantic resume-to-job-description matching and ranking system.

## Features

- PDF/DOCX resume ingestion
- Job description parsing
- SBERT embeddings with TF-IDF fallback
- FAISS indexing with an in-memory cosine fallback
- Configurable composite scoring
- Counterfactual bias auditing
- Optional LLM explanations with transparent template fallback
- FastAPI REST API and browser interface
- SQLite persistence

## Quick start

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000` for the UI and `http://127.0.0.1:8000/docs` for Swagger.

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
