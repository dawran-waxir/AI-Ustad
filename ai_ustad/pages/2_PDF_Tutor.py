import uuid
import streamlit as st
from pathlib import Path
from config import UPLOAD_DIR
from database import get_db, utc_now
from pdf_service import extract_pdf, make_chunks, retrieve_chunks
from utils import validate_pdf_upload, safe_filename
from ai_service import tutor_answer, summarize_document
from theme import setup_page, page_header

user = setup_page("AI Tools · PDF Tutor", "📄")
page_header("PDF AI Tutor", "Upload your own study PDF, ask questions grounded in its text, or generate a summary.")

with st.container(key="panel_upload"):
    st.markdown("**Upload a document**")
    uploaded = st.file_uploader("Choose a PDF", type=["pdf"])
    title = st.text_input("Document title", value=(Path(uploaded.name).stem if uploaded else ""))
    if st.button("Upload and process PDF", type="primary", disabled=uploaded is None, icon=":material/cloud_upload:"):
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
                    [(doc_id, c["page_number"], i, c["content"]) for i, c in enumerate(chunks)]
                )
            st.success(f"Processed {page_count} pages and indexed {len(chunks)} text chunks.")
        except Exception as exc:
            st.error(str(exc))

with get_db() as conn:
    docs = conn.execute("SELECT * FROM documents WHERE owner_id=? ORDER BY id DESC", (user["id"],)).fetchall()


def load_chunks(document_id):
    with get_db() as conn:
        rows = conn.execute("""
          SELECT dc.page_number,dc.content,d.title FROM document_chunks dc
          JOIN documents d ON d.id=dc.document_id
          WHERE dc.document_id=? AND d.owner_id=?
        """, (document_id, user["id"])).fetchall()
    return [dict(r) for r in rows]


if docs:
    MODES = ["Ask questions", "Summarize"]
    start_mode = "Summarize" if st.session_state.pop("pdf_focus", "") == "summary" else "Ask questions"
    with st.container(key="panel_study"):
        pick, remove = st.columns([4, 1], vertical_alignment="bottom")
        doc_map = {f"{d['title']} ({d['page_count']} pages)": d["id"] for d in docs}
        with pick:
            selected_label = st.selectbox("Select your document", list(doc_map))
        selected_id = doc_map[selected_label]
        with remove:
            if st.button("Delete document", icon=":material/delete:"):
                with get_db() as conn:
                    row = conn.execute("SELECT file_path FROM documents WHERE id=? AND owner_id=?",
                                       (selected_id, user["id"])).fetchone()
                    conn.execute("DELETE FROM documents WHERE id=? AND owner_id=?", (selected_id, user["id"]))
                if row:
                    try:
                        Path(row["file_path"]).unlink(missing_ok=True)
                    except OSError:
                        pass
                st.success("Document deleted.")
                st.rerun()

        mode = st.radio("What would you like to do?", MODES, horizontal=True,
                        index=MODES.index(start_mode), key="pdf_mode")
        language = st.selectbox("Answer language", ["English", "Urdu", "Pashto"])

        if mode == "Ask questions":
            question = st.text_area("Ask a question about this PDF")
            style = st.selectbox("Explanation style", ["Simple", "Step-by-step", "Detailed", "Summary"])
            if st.button("Ask AI Ustad", type="primary", disabled=not question.strip(), icon=":material/auto_awesome:"):
                hits = retrieve_chunks(question, load_chunks(selected_id), limit=6)
                try:
                    st.markdown(tutor_answer(question, hits, language, style))
                    if hits:
                        with st.expander("Retrieved source passages"):
                            for p in hits:
                                st.caption(f"{p['title']} · page {p['page_number']}")
                                st.write(p["content"])
                except Exception as exc:
                    st.error(str(exc))
        else:
            length = st.selectbox("Summary length", ["Key points", "Short summary", "Detailed"])
            if st.button("Generate summary", type="primary", icon=":material/auto_awesome:"):
                try:
                    with st.spinner("Reading the document..."):
                        summary = summarize_document(selected_label, load_chunks(selected_id), language, length)
                    st.markdown(summary)
                except Exception as exc:
                    st.error(str(exc))
else:
    st.info("You have not uploaded any PDFs yet.")
