from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import upload, summarize
from app.db.database import Base, get_engine

app = FastAPI(
    title="Medical Report Summarization API",
    description="Hybrid OCR + GPT-4o medical summarizer",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router)
app.include_router(summarize.router)

@app.get("/")
def root():
    return {"status": "API running", "message": "Medical AI backend ready."}


# Create tables at startup when DB is configured
engine = get_engine()
if engine:
    Base.metadata.create_all(bind=engine)
