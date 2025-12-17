# Backend

FastAPI backend for Med AI Summarizer.

## Quick start
1) Create and activate a virtualenv.
2) `pip install -r requirements.txt`
3) Export env vars (see ../infra/env.example) for OpenAI/Azure/GCP if available.
4) `uvicorn app.main:app --reload --host 0.0.0.0 --port 8080`

## Endpoints
- `POST /upload` — multipart file upload; runs hybrid OCR (Azure + Google) with in-memory cache keyed by file hash.
- `POST /summarize` — JSON `{ "text": "...", "patient_id": "optional" }`; caches by patient+text hash to avoid duplicate LLM calls.

Both endpoints degrade gracefully when keys are missing (returning clear error strings or a dev placeholder summary).
