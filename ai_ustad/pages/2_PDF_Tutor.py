import uuid
import streamlit as st
from pathlib import Path
from auth import require_login
from config import UPLOAD_DIR
from database import get_db, utc_now
from pdf_service import extract_pdf, make_chunks, retrieve_chunks
from utils import validate_pdf_upload, safe_filename
from ai_service import tutor_answer

st.set_page_config(page_title="PDF AI Tutor", page_icon="📄", layout="wide")
from ui_theme import apply_theme
apply_theme()
user = require_login()
st.title("PDF AI Tutor")
st.caption("Upload your own study PDF and ask questions grounded in its extracted text.")

uploaded = st.file_uploader("Choose a PDF", type=["pdf"])
title = st.text_input("Document title", value=(Path(uploaded.name).stem if uploaded else ""))
if st.button("Upload and process PDF", disabled=uploaded is None):
    try:
        data = validate_pdf_upload(uploaded)
        pages, page_count = extract_pdf(data)
        chunks = make_chunks(pages)
        saved_name = f"user_{user['id']}_{uuid.uuid4().hex}_{safe_filename(uploaded.name)}"
        path = UPLOAD_DIR / saved_name
        path.write_bytes(data)
        with get_db() as conn:
            cur = conn.execute(
                "INSERT INTO documents(owner_id,title,file_path,page_count,extraction_status,created_at) VALUES (?,?,?,?,?,?)",
                (user["id"], title.strip() or Path(uploaded.name).stem, str(path), page_count, "Processed", utc_now())
            )
            doc_id = cur.lastrowid
            conn.executemany(
                "INSERT INTO document_chunks(document_id,page_number,chunk_index,content) VALUES (?,?,?,?)",
                [(doc_id, c["page_number"], i, c["content"]) for i,c in enumerate(chunks)]
            )
        st.success(f"Processed {page_count} pages and indexed {len(chunks)} text chunks.")
    except Exception as exc:
        st.error(str(exc))

with get_db() as conn:
    docs = conn.execute("SELECT * FROM documents WHERE owner_id=? ORDER BY id DESC", (user["id"],)).fetchall()

if docs:
    doc_map = {f"{d['title']} ({d['page_count']} pages)": d["id"] for d in docs}
    selected_label = st.selectbox("Select your document", list(doc_map))
    selected_id = doc_map[selected_label]
    col1, col2 = st.columns([3,1])
    with col1:
        question = st.text_area("Ask a question about this PDF")
        language = st.selectbox("Answer language", ["English", "Urdu", "Pashto"])
        style = st.selectbox("Explanation style", ["Simple", "Step-by-step", "Detailed", "Summary"])
    with col2:
        st.write("**Document actions**")
        if st.button("Delete selected document"):
            with get_db() as conn:
                row = conn.execute("SELECT file_path FROM documents WHERE id=? AND owner_id=?", (selected_id,user["id"])).fetchone()
                conn.execute("DELETE FROM documents WHERE id=? AND owner_id=?", (selected_id,user["id"]))
            if row:
                try: Path(row["file_path"]).unlink(missing_ok=True)
                except OSError: pass
            st.success("Document deleted.")
            st.rerun()
    if st.button("Ask AI Ustad", disabled=not question.strip()):
        with get_db() as conn:
            rows = conn.execute("""
              SELECT dc.page_number,dc.content,d.title FROM document_chunks dc
              JOIN documents d ON d.id=dc.document_id
              WHERE dc.document_id=? AND d.owner_id=?
            """, (selected_id,user["id"])).fetchall()
        chunks = [dict(r) for r in rows]
        hits = retrieve_chunks(question, chunks, limit=6)
        try:
            answer = tutor_answer(question, hits, language, style)
            st.markdown(answer)
            if hits:
                with st.expander("Retrieved source passages"):
                    for p in hits:
                        st.caption(f"{p['title']} · page {p['page_number']}")
                        st.write(p["content"])
        except Exception as exc:
            st.error(str(exc))
else:
    st.info("You have not uploaded any PDFs yet.")
