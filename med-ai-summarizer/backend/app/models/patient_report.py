from pydantic import BaseModel
from typing import Optional
from app.models.summary import MedicalSummary
from app.models.ocr_result import OCRResult


class PatientReport(BaseModel):
    file_name: str
    file_type: str
    ocr_result: OCRResult
    summarized_data: Optional[MedicalSummary] = None
    upload_date: Optional[str] = None  # ISO format date string
    patient_id: Optional[str] = None
