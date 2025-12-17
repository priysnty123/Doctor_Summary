import re

def clean_ocr_output(text: str) -> str:
    """
    Cleans OCR-generated text:
    - Removes artifacts
    - Reduces whitespace
    - Normalizes lines
    """
    if not text:
        return ""

    # Remove non-ASCII noise
    text = re.sub(r"[^\x00-\x7F]+", " ", text)

    # Remove duplicate spaces
    text = re.sub(r" +", " ", text)

    # Collapse excessive newlines
    text = re.sub(r"\n\s*\n+", "\n\n", text)

    return text.strip()
