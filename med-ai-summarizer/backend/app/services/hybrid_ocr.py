from typing import Dict
from app.services.azure_ocr import azure_extract_layout
from app.services.google_ocr import google_extract_text
from app.utils.table_detection import contains_table
from app.utils.file_utils import is_pdf, is_image, is_text, load_pdf_from_bytes, sha256_bytes
from app.services.preprocess import clean_ocr_output


# Simple in-memory OCR cache keyed by file hash to avoid repeated OCR in a single process
_ocr_cache: Dict[str, str] = {}


async def extract_text_from_file(file):
    """
    Hybrid OCR logic:
    - If PDF contains tables → Azure Layout OCR
    - If PDF simple → Google OCR
    - Images → Azure (better structured extraction)
    - TXT → return plaintext
    """

    content = await file.read()
    file_hash = sha256_bytes(content)

    if file_hash in _ocr_cache:
        return _ocr_cache[file_hash]
    filename = file.filename.lower()

    # TXT → direct return
    if is_text(filename):
        text_out = clean_ocr_output(content.decode("utf-8"))
        _ocr_cache[file_hash] = text_out
        return text_out

    # PDF Handling
    if is_pdf(filename):
        pdf_doc = load_pdf_from_bytes(content)
        if pdf_doc is None:
            return "[Error] Invalid PDF file"

        first_page_text = pdf_doc[0].get_text()

        # Table detection → Azure
        if contains_table(first_page_text):
            extracted = azure_extract_layout(content)
            text_out = clean_ocr_output(extracted)
            _ocr_cache[file_hash] = text_out
            return text_out

        # Simple PDF → Google OCR
        extracted = google_extract_text(content)
        text_out = clean_ocr_output(extracted)
        _ocr_cache[file_hash] = text_out
        return text_out

    # Images → Always Azure
    if is_image(filename):
        extracted = azure_extract_layout(content)
        text_out = clean_ocr_output(extracted)
        _ocr_cache[file_hash] = text_out
        return text_out

    return "[Error] Unsupported file type"
