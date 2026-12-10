import hashlib

ALLOWED_EXT = (".pdf", ".docx")
MAX_FILE_BYTES = 5 * 1024 * 1024
MAX_FILES = 50


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate_upload(filename: str, data: bytes) -> str:
    """Return an error message, or empty string if valid."""
    if not filename.lower().endswith(ALLOWED_EXT):
        return "Unsupported file type. Only PDF and DOCX are accepted."
    if not data:
        return "File is empty."
    if len(data) > MAX_FILE_BYTES:
        return "File exceeds the 5 MB limit."
    if filename.lower().endswith(".pdf") and not data.startswith(b"%PDF"):
        return "File is not a valid PDF."
    if filename.lower().endswith(".docx") and not data.startswith(b"PK"):
        return "File is not a valid DOCX."
    return ""
