from pydantic import BaseModel
from typing import List, Optional

class AbnormalValue(BaseModel):
    test_name: str
    result: str
    unit: Optional[str] = None
    reference_range: Optional[str] = None
    interpretation: Optional[str] = None

class MedicalSummary(BaseModel):
    patient_info: Optional[str]
    key_findings: List[str]
    abnormal_values: List[AbnormalValue]
    possible_causes: List[str]
    critical_alerts: List[str]
    doctor_summary: str
    patient_summary: str
    followup_recommendations: List[str]
