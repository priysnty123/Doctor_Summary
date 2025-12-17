from fastapi import APIRouter, UploadFile, File, HTTPException, Form, Depends
from sqlalchemy.orm import Session
from app.services.hybrid_ocr import extract_text_from_file
from app.models.ocr_result import OCRResult
from app.utils.table_detection import contains_table
from app.utils.file_utils import is_pdf, is_image, is_text, sha256_bytes, get_mime_type
from app.db.database import get_session
from app.services import db_cache
import time

router = APIRouter(prefix="/upload", tags=["Upload"])


@router.post("", response_model=OCRResult)
async def upload_document(
    file: UploadFile = File(...),
    patient_id: str | None = Form(None),
    db: Session | None = Depends(get_session),
):
    """
    Upload endpoint for PDF, image, or text file.
    Runs hybrid OCR and returns extracted text + metadata.
    """

    start_time = time.time()

    filename = file.filename.lower()
    content = await file.read()
    file.file.seek(0)

    file_hash = sha256_bytes(content)

    cached = db_cache.get_cached_ocr(db, file_hash)
    if cached:
        return OCRResult(
            text=cached.extracted_text,
            engine_used=cached.engine_used or "cached",
            contains_table=bool(cached.contains_table),
            confidence=cached.confidence,
            processing_time_ms=cached.updated_at.timestamp() if cached.updated_at else None
        )

    # Validate file type
    if not (is_pdf(filename) or is_image(filename) or is_text(filename)):
        raise HTTPException(status_code=400, detail="Unsupported file type.")

    # Run hybrid OCR
    extracted_text = await extract_text_from_file(file)

    if "Error" in extracted_text or extracted_text is None:
        raise HTTPException(status_code=500, detail="OCR failed.")

    # Detect if the document contains tables
    has_tables = contains_table(extracted_text)

    processing_time = int((time.time() - start_time) * 1000)

    # Select OCR engine used
    engine_used = (
        "azure" if has_tables else "google"
        if is_pdf(filename)
        else "azure" if is_image(filename)
        else "text"
    )

    db_cache.upsert_ocr_cache(
        db,
        file_hash=file_hash,
        text=extracted_text,
        engine_used=engine_used,
        contains_table=has_tables,
        confidence=None,
        processing_time_ms=processing_time,
    )

    db_cache.record_document(
        db,
        file_hash=file_hash,
        file_name=file.filename,
        mime_type=get_mime_type(file.filename),
        size_bytes=len(content),
        contains_table=has_tables,
        engine_used=engine_used,
        processing_time_ms=processing_time,
        patient_id=db_cache.ensure_patient(db, patient_id) if patient_id else None,
        visit_id=None,
    )

    return OCRResult(
        text=extracted_text,
        engine_used=engine_used,
        contains_table=has_tables,
        confidence=None,  # Optional: Add confidence when needed
        processing_time_ms=processing_time
    )
