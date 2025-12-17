from fastapi import APIRouter, Body, HTTPException, Depends
from typing import Dict
from sqlalchemy.orm import Session
from app.services.llm_service import summarize_medical_report
from app.models.summary import MedicalSummary
from app.services.preprocess import clean_ocr_output
from app.utils.file_utils import sha256_bytes
from app.db.database import get_session
from app.services import db_cache
import re

router = APIRouter(prefix="/summarize", tags=["Summarization"])

# Simple in-memory summary cache to avoid duplicate LLM calls within a process
_summary_cache: Dict[str, MedicalSummary] = {}


def parse_llm_summary(llm_response: str) -> MedicalSummary:
    """
    Converts GPT-4o text output into a structured MedicalSummary object.
    """

    # Clean response
    text = llm_response.strip()

    # Extract list sections using regex
    def extract_list(pattern):
        match = re.search(pattern, text, re.DOTALL)
        if not match:
            return []
        items = match.group(1).split("\n")
        return [item.strip("-• ").strip() for item in items if item.strip()]

    def match_section(pattern):
        m = re.search(pattern, text, re.DOTALL)
        return m.group(1).strip() if m else ""

    return MedicalSummary(
        patient_info=None,
        key_findings=extract_list(r"Key Findings:(.*?)(?:Abnormal|Possible|Critical|Doctor Friendly Summary|$)"),
        abnormal_values=[],  # Optional: Fill with entity extraction module
        possible_causes=extract_list(r"Possible Medical Causes:(.*?)(?:Critical|Doctor Friendly Summary|$)"),
        critical_alerts=extract_list(r"Critical Alerts:(.*?)(?:Doctor Friendly Summary|$)"),
        doctor_summary=match_section(r"Doctor Summary:(.*?)(?:Patient-Friendly Summary|$)"),
        patient_summary=match_section(r"Patient-Friendly Summary:(.*?)(?:Follow-up Recommendations|$)"),
        followup_recommendations=extract_list(r"Follow-up Recommendations:(.*)")
    )


@router.post("", response_model=MedicalSummary)
def summarize(text: str = Body(...), patient_id: str | None = Body(None), db: Session | None = Depends(get_session)):
    """
    Summarizes OCR text using GPT-4o.
    Returns structured MedicalSummary (doctor-friendly + patient-friendly).
    """
    cleaned_text = clean_ocr_output(text)

    cache_key = sha256_bytes((patient_id or "").encode() + b"::" + cleaned_text.encode())
    if cache_key in _summary_cache:
        return _summary_cache[cache_key]

    cached_db = db_cache.get_cached_summary(db, patient_id, cache_key)
    if cached_db and cached_db.structured_summary:
        parsed = MedicalSummary(**cached_db.structured_summary)
        _summary_cache[cache_key] = parsed
        return parsed

    llm_response = summarize_medical_report(cleaned_text)

    if not llm_response:
        raise HTTPException(status_code=500, detail="Summarization failed.")

    summary_obj = parse_llm_summary(llm_response)

    db_cache.save_summary(
        db,
        patient_id=db_cache.ensure_patient(db, patient_id) if patient_id else None,
        state_hash=cache_key,
        model_name="gpt-4o",
        summary_text=summary_obj.doctor_summary or summary_obj.patient_summary or "",
        structured_summary=summary_obj.model_dump(),
    )

    _summary_cache[cache_key] = summary_obj
    return summary_obj
