import re

def clean_text(text: str) -> str:
    """
    Clean extracted OCR text:
    - Remove extra spaces
    - Remove invalid characters
    - Normalize newlines
    """
    if not text:
        return ""

    # Replace multiple newlines with single newline
    text = re.sub(r"\n\s*\n+", "\n\n", text)

    # Remove strange OCR artifacts
    text = re.sub(r"[^\x00-\x7F]+", " ", text)

    # Remove duplicate spaces
    text = re.sub(r" +", " ", text)

    return text.strip()


def extract_numbers(text: str):
    """Return all numbers found in text."""
    return re.findall(r"\d+\.?\d*", text)


def normalize_whitespace(text: str) -> str:
    """Normalize spaces and newlines."""
    return "\n".join([line.strip() for line in text.split("\n") if line.strip()])
