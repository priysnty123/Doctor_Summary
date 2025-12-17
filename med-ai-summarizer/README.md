# med-ai-summarizer

Hybrid OCR + LLM pipeline for medical report summarization.

## Structure
- backend/ — FastAPI app with hybrid Azure/Google OCR and OpenAI summarization (with in-memory caches)
- frontend/ — React (Vite) UI to upload documents and view summaries
- infra/ — docker-compose and env templates

## Quick start
Backend:
```
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```

Frontend:
```
cd frontend
npm install
npm run dev
```

Environment variables are listed in infra/env.example (OpenAI, Azure Form Recognizer, Google Document AI).
