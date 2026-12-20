import streamlit as st

UI_THEME_CSS = """
<style>
:root {
    --bg-main: #070b14;
    --bg-surface: #0f172a;
    --bg-input: #1b202b;
    --border-subtle: rgba(148, 163, 184, 0.24);
    --border-focus: #60a5fa;
    --text-primary: #f8fafc;
    --text-muted: #94a3b8;
    --accent: #ef4444;
}

/* Prevent horizontal overflow across mobile, tablet, and desktop */
html, body, [data-testid="stAppViewContainer"], .main {
    max-width: 100vw;
    overflow-x: hidden;
}

.block-container {
    padding-top: 4.5rem !important;
    padding-bottom: 5.5rem !important;
    max-width: 1240px;
}

/* Sticky top bar container */
.ai-ustad-topbar-wrap {
    position: sticky;
    top: 0.5rem;
    z-index: 950;
    background: rgba(7, 11, 20, 0.92);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 0.5rem 0.75rem;
    margin-bottom: 1.25rem;
}

div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) {
    align-items: center !important;
    gap: 0.5rem !important;
    margin: 0 !important;
}

/* Pin right-side action controls cleanly without wrapping */
div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) > div:not(:first-child) {
    display: flex !important;
    align-items: center !important;
    justify-content: flex-end !important;
    gap: 0.35rem !important;
    flex-shrink: 0 !important;
}

div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) button {
    white-space: nowrap !important;
    border-radius: 10px !important;
}

/* Search input & syllabus textarea */
div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea {
    background-color: var(--bg-input) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 12px !important;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

div[data-testid="stTextInput"] input {
    height: 42px !important;
    padding: 0 0.9rem !important;
}

div[data-testid="stTextArea"] textarea {
    min-height: 200px !important;
    padding: 0.95rem 1.05rem !important;
    line-height: 1.6 !important;
    font-size: 0.96rem !important;
    resize: vertical !important;
}

div[data-testid="stTextInput"] input::placeholder,
div[data-testid="stTextArea"] textarea::placeholder {
    color: var(--text-muted) !important;
}

div[data-testid="stTextInput"] input:focus,
div[data-testid="stTextArea"] textarea:focus {
    border-color: var(--border-focus) !important;
    box-shadow: 0 0 0 3px rgba(96, 165, 250, 0.2) !important;
    outline: none !important;
}

/* Keep sidebar drawer above topbar on mobile/tablet */
section[data-testid="stSidebar"] {
    z-index: 1001 !important;
}

/* Tablet responsiveness */
@media (max-width: 900px) {
    .block-container {
        padding-left: 0.9rem !important;
        padding-right: 0.9rem !important;
        padding-top: 4rem !important;
    }

    div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) {
        flex-wrap: wrap !important;
    }

    div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) > div:first-child {
        flex: 1 1 100% !important;
        min-width: 100% !important;
    }
}

/* Mobile responsiveness */
@media (max-width: 640px) {
    [data-testid="stHorizontalBlock"]:not(:has(.st-topbar-marker)) {
        flex-direction: column !important;
        gap: 0.7rem !important;
    }

    [data-testid="stHorizontalBlock"]:not(:has(.st-topbar-marker)) > [data-testid="column"] {
        width: 100% !important;
        flex: 1 1 100% !important;
    }

    div[data-testid="stTextArea"] textarea {
        min-height: 155px !important;
    }
}
</style>
"""


def inject_modern_ui() -> None:
    """Inject global AI Ustad dark theme, sticky topbar, and responsive styles."""
    st.markdown(UI_THEME_CSS, unsafe_allow_html=True)


def html(content: str) -> None:
    """Render raw HTML inside Streamlit."""
    st.markdown(content, unsafe_allow_html=True)


def setup_page(
    title: str = "AI Ustad",
    icon: str = "📘",
    require: bool = False,
    layout: str = "wide",
    initial_sidebar_state: str = "expanded",
):
    """Configure Streamlit page, inject CSS, and return the logged-in user."""
    st.set_page_config(
        page_title=f"{title} — AI Ustad",
        page_icon=icon,
        layout=layout,
        initial_sidebar_state=initial_sidebar_state,
    )
    inject_modern_ui()

    user = st.session_state.get("user")
    if require and not user:
        st.warning("Please sign in to access this page.")
        st.stop()
    return user
