import streamlit as st

UI_THEME_CSS = """
<style>
:root {
    --bg-main: #070b14;
    --bg-surface: #0f172a;
    --bg-input: #161c28;
    --border-subtle: rgba(148, 163, 184, 0.22);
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
    padding-top: 4.2rem !important;
    padding-bottom: 5.5rem !important;
    max-width: 1240px;
}

/* Sticky top bar container */
.ai-ustad-topbar-wrap {
    position: sticky;
    top: 0.45rem;
    z-index: 950;
    background: rgba(7, 11, 20, 0.92);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 0.4rem 0.55rem;
    margin-bottom: 1.15rem;
}

div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) {
    align-items: center !important;
    flex-wrap: nowrap !important;
    gap: 0.35rem !important;
    margin: 0 !important;
}

/* Search column stays flexible; action columns stay compact */
div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) > div:first-child {
    flex: 1 1 auto !important;
    min-width: 0 !important;
}

div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) > div:not(:first-child) {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    flex: 0 0 auto !important;
    width: auto !important;
    min-width: 0 !important;
}

/* Compact, unique icon buttons & profile chip */
div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) [data-testid="stPopover"] > button,
div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) button {
    height: 36px !important;
    min-height: 36px !important;
    min-width: 36px !important;
    width: auto !important;
    padding: 0 0.55rem !important;
    border-radius: 999px !important;
    font-size: 0.8rem !important;
    font-weight: 600 !important;
    line-height: 1 !important;
    white-space: nowrap !important;
    background: rgba(30, 41, 59, 0.72) !important;
    border: 1px solid rgba(148, 163, 184, 0.24) !important;
    color: #e2e8f0 !important;
    box-shadow: none !important;
}

/* Subtle accent ring on the last (profile) chip */
div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) > div:last-child button {
    background: linear-gradient(135deg, rgba(37, 99, 235, 0.28), rgba(14, 165, 233, 0.22)) !important;
    border-color: rgba(96, 165, 250, 0.55) !important;
    color: #f8fafc !important;
    padding: 0 0.68rem !important;
}

div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) button:hover {
    border-color: rgba(96, 165, 250, 0.75) !important;
    transform: translateY(-0.5px);
}

/* Hide bulky popover chevron on tiny icon buttons */
div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) [data-testid="stPopover"] button svg {
    width: 14px !important;
    height: 14px !important;
}

/* Scoped fix: only shrink/align the highlighted top-right header controls */
div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) > div:not(:first-child) [data-testid="stPopover"] > button,
div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) > div:not(:first-child) button {
    width: 34px !important;
    min-width: 34px !important;
    height: 34px !important;
    min-height: 34px !important;
    padding: 0 !important;
    border-radius: 10px !important;
    font-size: 0.78rem !important;
    line-height: 1 !important;
}

div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) > div:last-child [data-testid="stPopover"] > button,
div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) > div:last-child button {
    width: auto !important;
    min-width: 44px !important;
    padding: 0 8px !important;
}

div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) > div:not(:first-child) svg {
    width: 13px !important;
    height: 13px !important;
}

/* Search input & syllabus textarea */
div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea {
    background-color: var(--bg-input) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 11px !important;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

div[data-testid="stTextInput"] input {
    height: 36px !important;
    padding: 0 0.75rem !important;
    font-size: 0.86rem !important;
}

div[data-testid="stTextArea"] textarea {
    min-height: 190px !important;
    padding: 0.9rem 1rem !important;
    line-height: 1.55 !important;
    font-size: 0.94rem !important;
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
        padding-left: 0.75rem !important;
        padding-right: 0.75rem !important;
        padding-top: 3.8rem !important;
    }
}

/* Mobile responsiveness */
@media (max-width: 640px) {
    .ai-ustad-topbar-wrap {
        padding: 0.35rem 0.45rem;
        border-radius: 12px;
    }

    div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) [data-testid="stPopover"] > button,
    div[data-testid="stHorizontalBlock"]:has(.st-topbar-marker) button {
        height: 32px !important;
        min-height: 32px !important;
        min-width: 32px !important;
        padding: 0 0.42rem !important;
        font-size: 0.74rem !important;
    }

    [data-testid="stHorizontalBlock"]:not(:has(.st-topbar-marker)) {
        flex-direction: column !important;
        gap: 0.65rem !important;
    }

    [data-testid="stHorizontalBlock"]:not(:has(.st-topbar-marker)) > [data-testid="column"] {
        width: 100% !important;
        flex: 1 1 100% !important;
    }

    div[data-testid="stTextArea"] textarea {
        min-height: 150px !important;
    }
}
</style>
"""


def inject_modern_ui() -> None:
    """Inject global AI Ustad dark theme, compact sticky topbar, and responsive styles."""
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
    try:
        st.set_page_config(
            page_title=f"{title} — AI Ustad",
            page_icon=icon,
            layout=layout,
            initial_sidebar_state=initial_sidebar_state,
        )
    except st.StreamlitAPIException:
        pass
    inject_modern_ui()

    user = st.session_state.get("user")
    if require and not user:
        st.warning("Please sign in to access this page.")
        st.stop()
    return user
