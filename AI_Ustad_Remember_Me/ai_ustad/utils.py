import re
from pathlib import Path
from config import MAX_UPLOAD_MB

def safe_filename(name):
    name = Path(name).name
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", name)
    return name[:120] or "uploaded.pdf"

def validate_pdf_upload(uploaded_file):
    if uploaded_file is None:
        raise ValueError("Choose a PDF file first.")
    if not uploaded_file.name.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported.")
    data = uploaded_file.getvalue()
    if not data.startswith(b"%PDF"):
        raise ValueError("The uploaded file does not appear to be a valid PDF.")
    if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise ValueError(f"File exceeds the {MAX_UPLOAD_MB} MB upload limit.")
    return data
