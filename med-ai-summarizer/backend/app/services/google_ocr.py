from google.cloud import documentai
from app.config import GOOGLE_PROJECT_ID, GOOGLE_LOCATION, GOOGLE_PROCESSOR_ID

def google_extract_text(content: bytes) -> str:
    """
    Extracts text using Google Document AI (Standard OCR).
    Best for clean text PDFs with no lab tables.
    """

    if not all([GOOGLE_PROJECT_ID, GOOGLE_LOCATION, GOOGLE_PROCESSOR_ID]):
        return "[Google OCR Error] Google Document AI not configured"

    try:
        client = documentai.DocumentProcessorServiceClient()

        name = client.processor_path(
            project=GOOGLE_PROJECT_ID,
            location=GOOGLE_LOCATION,
            processor=GOOGLE_PROCESSOR_ID
        )

        raw_document = documentai.RawDocument(
            content=content,
            mime_type="application/pdf"
        )

        request = documentai.ProcessRequest(
            name=name,
            raw_document=raw_document
        )

        result = client.process_document(request=request)
        return result.document.text.strip()

    except Exception as e:
        return f"[Google OCR Error] {str(e)}" 
