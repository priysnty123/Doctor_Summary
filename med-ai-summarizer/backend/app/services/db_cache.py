from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.db import models as orm


def get_cached_ocr(db: Optional[Session], file_hash: str) -> Optional[orm.OcrCache]:
    if not db:
        return None
    return db.query(orm.OcrCache).filter(orm.OcrCache.file_hash == file_hash).first()


def upsert_ocr_cache(db: Session, file_hash: str, text: str, engine_used: str, contains_table: bool, confidence: Optional[float], processing_time_ms: Optional[int]):
    if not db:
        return
    existing = db.query(orm.OcrCache).filter(orm.OcrCache.file_hash == file_hash).first()
    if existing:
        existing.extracted_text = text
        existing.engine_used = engine_used
        existing.contains_table = contains_table
        existing.confidence = confidence
    else:
        db.add(orm.OcrCache(
            file_hash=file_hash,
            extracted_text=text,
            engine_used=engine_used,
            contains_table=contains_table,
            confidence=confidence,
        ))
    db.commit()

    # Also record document shell if missing
    doc = db.query(orm.Document).filter(orm.Document.file_hash == file_hash).first()
    if not doc:
        doc = orm.Document(
            file_hash=file_hash,
            file_name="unknown",
            mime_type="application/octet-stream",
            contains_table=contains_table,
            engine_used=engine_used,
            processing_time_ms=processing_time_ms,
        )
        db.add(doc)
        db.commit()


def record_document(db: Optional[Session], *, file_hash: str, file_name: str, mime_type: str, size_bytes: Optional[int], contains_table: Optional[bool], engine_used: Optional[str], processing_time_ms: Optional[int], patient_id=None, visit_id=None):
    if not db:
        return
    existing = db.query(orm.Document).filter(orm.Document.file_hash == file_hash).first()
    if existing:
        return existing
    doc = orm.Document(
        file_hash=file_hash,
        file_name=file_name,
        mime_type=mime_type,
        size_bytes=size_bytes,
        contains_table=contains_table,
        engine_used=engine_used,
        processing_time_ms=processing_time_ms,
        patient_id=patient_id,
        visit_id=visit_id,
    )
    db.add(doc)
    db.commit()
    return doc


def ensure_patient(db: Optional[Session], patient_id):
    """Create a placeholder patient if id is provided but missing."""
    if not db or not patient_id:
        return None
    existing = db.query(orm.Patient).filter(orm.Patient.id == patient_id).first()
    if existing:
        return existing.id
    try:
        patient = orm.Patient(id=patient_id)
        db.add(patient)
        db.commit()
        return patient.id
    except IntegrityError:
        db.rollback()
        return None


def get_cached_summary(db: Optional[Session], patient_id, state_hash: str) -> Optional[orm.Summary]:
    if not db:
        return None
    return (
        db.query(orm.Summary)
        .filter(orm.Summary.patient_id == patient_id)
        .filter(orm.Summary.state_hash == state_hash)
        .first()
    )


def save_summary(db: Session, *, patient_id, state_hash: str, model_name: str, summary_text: str, structured_summary: dict):
    if not db:
        return
    existing = get_cached_summary(db, patient_id, state_hash)
    if existing:
        existing.summary_text = summary_text
        existing.structured_summary = structured_summary
        db.commit()
        return existing
    summary = orm.Summary(
        patient_id=patient_id,
        state_hash=state_hash,
        model_name=model_name,
        summary_text=summary_text,
        structured_summary=structured_summary,
    )
    db.add(summary)
    db.commit()
    return summary
