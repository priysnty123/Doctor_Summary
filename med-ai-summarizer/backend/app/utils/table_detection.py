import re

def contains_table(text: str) -> bool:
    """
    Detects whether a page contains a medical table.
    This decides if the document should be routed to Azure Layout OCR,
    which is better at extracting structured tables (CBC, LFT, KFT, etc.).
    """

    if not text:
        return False

    # 1. Numeric density check (medical tables have many numbers)
    digits = sum(c.isdigit() for c in text)
    density = digits / max(len(text), 1)

    # 2. Lab-specific keywords (very strong indicator of tables)
    table_keywords = [
        "g/dl", "mg/dl", "mmol", "platelet", "hb", "hgb",
        "wbc", "rbc", "neutrophil", "lymphocyte", "%", "/µl", "/ul"
    ]
    keyword_present = any(k.lower() in text.lower() for k in table_keywords)

    # 3. Column-style spacing (lab tables often have large spacing)
    column_like = len(re.findall(r"\s{4,}", text)) > 5

    # Decision logic (tuned for medical PDFs)
    if density > 0.10:   # many numbers → likely a lab table
        return True

    if keyword_present:  # clear medical lab keywords
        return True

    if column_like:      # repeated multiple spaces in columns
        return True

    return False
