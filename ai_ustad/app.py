import streamlit as st
from config import (
    GROQ_API_KEY,
    BOOTSTRAP_ADMIN_USERNAME,
    BOOTSTRAP_ADMIN_PASSWORD,
    BOOTSTRAP_ADMIN_EMAIL,
)
from database import init_db, get_db
from auth import authenticate, bootstrap_admin, create_user
from quiz_service import get_attempt_history
from ui_theme import apply_theme, render_hero, render_progress_ring

st.set_page_config(page_title="AI Ustad", page_icon="🎓", layout="wide")
init_db()
bootstrap_admin(BOOTSTRAP_ADMIN_USERNAME, BOOTSTRAP_ADMIN_PASSWORD, BOOTSTRAP_ADMIN_EMAIL)
apply_theme()


def login_panel():
    st.subheader("Sign in")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in", use_container_width=True)
    if submitted:
        user = authenticate(username, password)
        if user:
            st.session_state.user = user
            st.success("Signed in successfully.")
            st.rerun()
        else:
            st.error("Incorrect username/password or inactive account.")


def register_panel():
    st.subheader("Create learner account")
    with st.form("register_form"):
        username = st.text_input("Username (at least 3 characters)")
        email = st.text_input("Email (optional)")
        password = st.text_input("Password (at least 10 characters)", type="password")
        confirm = st.text_input("Confirm password", type="password")
        submitted = st.form_submit_button("Create account", use_container_width=True)
    if submitted:
        if password != confirm:
            st.error("Passwords do not match.")
        else:
            try:
                create_user(username, password, email, "learner")
                st.success("Account created. You can now sign in.")
            except Exception as exc:
                st.error(str(exc))


user = st.session_state.get("user")

if user:
    # Hero Welcome Banner
    render_hero(
        "Welcome back,",
        f"{user['username']} 👋",
        "What do you want to learn today? Upload a PDF, take an AI quiz, or prepare for government jobs.",
    )

    if not GROQ_API_KEY:
        st.warning(
            "Groq API key is not configured. Account, catalogue, and saved-content features work; "
            "AI answers and AI quiz generation need GROQ_API_KEY."
        )

    # Top 3 Glowing Feature Cards (Matching reference UI)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            """
            <div class="au-card au-card-indigo">
                <div class="au-card-icon au-icon-indigo">📄</div>
                <h3>Upload &amp; Learn</h3>
                <p>Upload documents and get RAG-grounded AI insights with page citations.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("☁ Upload Document", key="btn_upload", use_container_width=True):
            st.switch_page("pages/2_PDF_Tutor.py")

    with c2:
        st.markdown(
            """
            <div class="au-card au-card-blue">
                <div class="au-card-icon au-icon-blue">❓</div>
                <h3>AI Quiz</h3>
                <p>Generate smart MCQs from your syllabus, PDFs, or past papers.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("▶ Take Quiz", key="btn_quiz", use_container_width=True):
            st.switch_page("pages/3_Quiz_Center.py")

    with c3:
        st.markdown(
            """
            <div class="au-card au-card-violet">
                <div class="au-card-icon au-icon-violet">✨</div>
                <h3>Generate Summary</h3>
                <p>Get key points and revision notes in English, Urdu, or Pashto.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("✨ Summarize", key="btn_summary", use_container_width=True):
            st.switch_page("pages/2_PDF_Tutor.py")

    st.write("")

    # Bottom Grid: Recent Activities + Learning Progress
    left, right = st.columns([1.2, 1])

    with left:
        st.markdown('<div class="au-panel"><h3 style="margin-top:0;">Recent Activities</h3>', unsafe_allow_html=True)
        with get_db() as conn:
            recent_docs = conn.execute(
                "SELECT title, page_count, extraction_status, created_at FROM documents WHERE owner_id=? ORDER BY id DESC LIMIT 3",
                (user["id"],),
            ).fetchall()
        attempts = get_attempt_history(user["id"])

        if recent_docs:
            for d in recent_docs:
                st.markdown(
                    f"""
                    <div class="au-activity-row">
                        <div>
                            <div class="au-activity-title">📕 {d['title']}</div>
                            <div class="au-activity-meta">{d['page_count']} pages · {d['extraction_status']}</div>
                        </div>
                        <span class="au-badge">PDF</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        if attempts:
            for a in attempts[:2]:
                st.markdown(
                    f"""
                    <div class="au-activity-row">
                        <div>
                            <div class="au-activity-title">📝 {a['quiz_title']}</div>
                            <div class="au-activity-meta">Scored {a['score']}/{a['total']} ({a['percentage']:.0f}%)</div>
                        </div>
                        <span class="au-badge">Quiz</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        if not recent_docs and not attempts:
            st.info("No activity yet. Upload a PDF or take a quiz to see your recent progress here.")
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="au-panel"><h3 style="margin-top:0;">Learning Progress</h3>', unsafe_allow_html=True)
        avg_pct = (sum(a["percentage"] for a in attempts) / len(attempts)) if attempts else 0.0
        render_progress_ring(avg_pct if attempts else 0, "Avg Score")
        c_a, c_b = st.columns(2)
        c_a.metric("Quizzes Taken", len(attempts))
        c_b.metric("Role", user["role"].title())
        st.markdown("</div>", unsafe_allow_html=True)

    st.write("")
    if st.button("Sign out"):
        st.session_state.pop("user", None)
        st.rerun()

else:
    render_hero(
        "AI",
        "Ustad",
        "Multilingual AI-Powered Learning, RAG PDF Tutor & All-Government-Jobs Preparation Platform",
    )
    st.info(
        "AI Ustad is an independent learning tool. It is not affiliated with ETEA, FPSC, KPPSC or any government department."
    )
    if not GROQ_API_KEY:
        st.warning(
            "Groq API key is not configured. Account, catalogue and saved-content features work; "
            "AI answers and AI quiz generation need GROQ_API_KEY."
        )

    tab1, tab2 = st.tabs(["Sign in", "Register"])
    with tab1:
        login_panel()
    with tab2:
        register_panel()

    with st.expander("First-time setup"):
        st.markdown(
            """
1. Copy `.env.example` to `.env`.
2. Add your Groq API key and set a strong administrator password.
3. Run `pip install -r requirements.txt`.
4. Start the app with `streamlit run app.py`.
5. The first run creates the administrator account if `BOOTSTRAP_ADMIN_PASSWORD` is set.
"""
        )
