import hashlib
import os
import mimetypes
import fitz  # PyMuPDF


def get_file_extension(filename: str) -> str:
    """Return lowercase file extension."""
    return os.path.splitext(filename)[1].lower()


def is_pdf(filename: str) -> bool:
    return get_file_extension(filename) == ".pdf"


def is_image(filename: str) -> bool:
    ext = get_file_extension(filename)
    return ext in [".jpg", ".jpeg", ".png"]


def is_text(filename: str) -> bool:
    ext = get_file_extension(filename)
    return ext in [".txt"]


def load_pdf_from_bytes(content: bytes):
    """Return PyMuPDF document from bytes."""
    try:
        doc = fitz.open(stream=content, filetype="pdf")
        return doc
    except Exception:
        return None


def get_mime_type(filename: str) -> str:
    """Detect MIME type based on filename."""
    mime, _ = mimetypes.guess_type(filename)
    return mime or "application/octet-stream"


def sha256_bytes(data: bytes) -> str:
    """Return hex sha256 of bytes for cache keys."""
    return hashlib.sha256(data).hexdigest()
