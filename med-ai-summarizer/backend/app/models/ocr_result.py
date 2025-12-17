from pydantic import BaseModel
from typing import Optional


class OCRResult(BaseModel):
    text: str
    engine_used: str
    contains_table: bool
    confidence: Optional[float] = None
    processing_time_ms: Optional[int] = None