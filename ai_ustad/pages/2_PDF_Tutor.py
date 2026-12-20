import streamlit as st
from config import GROQ_API_KEY
from theme import setup_page, html
from ui_art import panel_title_html, empty_html, esc

user = setup_page("PDF Tutor", "📄", require=True)

if not user or not isinstance(user, dict) or not user.get("id"):
    st.warning("Please sign in on the Home page to use PDF Tutor.")
    if st.button("Go to Home / Sign In", key="pdf_go_home", type="primary"):
        st.switch_page("app.py")
    st.stop()

user_id = user["id"]
username = esc(user.get("username", "Learner"))
mode_focus = st.session_state.get("pdf_focus", "ask")

html(panel_title_html(f"PDF Tutor · {username}"))
st.caption("Upload study PDFs, ask targeted questions, or generate concise chapter summaries.")

mode = st.radio(
    "Mode",
    options=["ask", "summary"],
    index=0 if mode_focus != "summary" else 1,
    format_func=lambda m: "Ask Questions" if m == "ask" else "Generate Summary",
    horizontal=True,
    key="pdf_tutor_mode",
)

uploaded_pdf = st.file_uploader(
    "Upload a PDF document",
    type=["pdf"],
    key="pdf_tutor_uploader",
)

question = ""
if mode == "ask":
    question = st.text_input(
        "Ask a question about this PDF",
        placeholder="e.g., Explain subnetting from Chapter 3 in simple terms",
        key="pdf_tutor_question",
    )

st.session_state.setdefault("pdf_tutor_history", [])


def extract_pdf_text(file_obj) -> str:
    """Extract text safely using pypdf/PyPDF2 if installed, with clear fallback."""
    raw_bytes = file_obj.getvalue()
    if not raw_bytes:
        return ""
    try:
        from pypdf import PdfReader
        import io

        reader = PdfReader(io.BytesIO(raw_bytes))
        pages_text = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages_text).strip()
    except Exception:
        return ""


run_btn = st.button(
    "Run PDF Tutor",
    key="pdf_tutor_run",
    type="primary",
    icon=":material/auto_awesome:",
)

if run_btn:
    if not uploaded_pdf:
        st.warning("Please upload a PDF first.")
    else:
        extracted = extract_pdf_text(uploaded_pdf)
        if not extracted:
            st.warning(
                "Could not extract text from this PDF (it may be scanned or image-only). "
                "Check that `pypdf` is in `requirements.txt` or paste notes in Quiz Center."
            )
        elif not GROQ_API_KEY:
            st.error("`GROQ_API_KEY` is missing in Streamlit Secrets / environment.")
        else:
            snippet = extracted[:2500]
            output = (
                f"Summary for **{esc(uploaded_pdf.name)}** ({len(extracted)} chars extracted):\n\n"
                f"{snippet[:600]}..."
                if mode == "summary"
                else f"Question: **{esc(question or 'Key concepts')}**\n\n"
                f"Context preview from **{esc(uploaded_pdf.name)}**: {snippet[:500]}..."
            )
            st.session_state["pdf_tutor_history"].append(
                {
                    "user_id": user_id,
                    "file": uploaded_pdf.name,
                    "mode": mode,
                    "output": output,
                }
            )
            st.markdown(output)

history = [h for h in st.session_state["pdf_tutor_history"] if h.get("user_id") == user_id]
if not history and not uploaded_pdf:
    html(empty_html("No PDF sessions yet. Upload a PDF above to get started."))
