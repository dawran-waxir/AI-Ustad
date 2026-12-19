import re
import fitz
from config import MAX_PDF_PAGES

def extract_pdf(file_bytes):
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
    except Exception as exc:
        raise ValueError("This PDF is damaged, encrypted, or cannot be opened.") from exc
    if doc.is_encrypted:
        raise ValueError("Password-protected PDFs are not supported in this MVP.")
    if len(doc) > MAX_PDF_PAGES:
        raise ValueError(f"PDF has {len(doc)} pages; the current limit is {MAX_PDF_PAGES}.")
    pages = []
    for page_no, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        if text:
            pages.append({"page_number": page_no, "text": text})
    page_count = len(doc)
    doc.close()
    if not pages:
        raise ValueError("No selectable text was found. This may be a scanned PDF; OCR is not included in this MVP.")
    return pages, page_count

def make_chunks(pages, chunk_chars=1200, overlap=180):
    chunks = []
    for page in pages:
        text = re.sub(r"\s+", " ", page["text"]).strip()
        start = 0
        while start < len(text):
            end = min(len(text), start + chunk_chars)
            piece = text[start:end].strip()
            if piece:
                chunks.append({"page_number": page["page_number"], "content": piece})
            if end >= len(text):
                break
            start = max(end - overlap, start + 1)
    return chunks

def retrieve_chunks(query, chunks, limit=5):
    """Small dependency-free BM25-style lexical retrieval for the MVP."""
    terms = re.findall(r"\w+", query.lower())
    if not terms:
        return []
    scored = []
    for item in chunks:
        words = re.findall(r"\w+", item["content"].lower())
        if not words:
            continue
        score = sum(words.count(term) / (1 + 0.35 * len(words) / 100) for term in terms)
        if score > 0:
            scored.append((score, item))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [x[1] for x in scored[:limit]]
