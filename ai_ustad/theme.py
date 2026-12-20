"""Shared AI Ustad shell: theme CSS, sidebar navigation, top bar and page setup."""
from pathlib import Path

import streamlit as st

from auth import current_user, restore_remembered_user, flush_cookie_job, sign_out
from dashboard_service import recent_activities, time_ago
from ui_art import brand_html, compact, esc

CSS_PATH = Path(__file__).resolve().parent / "assets" / "theme.css"
ADMIN_ROLES = ("admin", "super_admin", "reviewer")
DASHBOARD_PAGE = "pages/0_Dashboard.py"

# (label, page, material icon, only-for-roles)
NAV_ITEMS = [
    ("Home", "app.py", ":material/home:", None),
    ("Dashboard", DASHBOARD_PAGE, ":material/dashboard:", None),
    ("My Library", "pages/4_Resource_Library.py", ":material/local_library:", None),
    ("AI Tools", "pages/2_PDF_Tutor.py", ":material/auto_awesome:", None),
    ("Job Prep", "pages/1_Job_Preparation.py", ":material/work:", None),
    ("Quizzes", "pages/3_Quiz_Center.py", ":material/quiz:", None),
    ("Analytics", "pages/6_My_Progress.py", ":material/monitoring:", None),
    ("Admin", "pages/5_Admin_Panel.py", ":material/admin_panel_settings:", ADMIN_ROLES),
    ("Settings", "pages/7_Settings.py", ":material/settings:", None),
]


def html(markup):
    st.markdown(compact(markup), unsafe_allow_html=True)


def inject_css():
    css = CSS_PATH.read_text(encoding="utf-8")
    topbar_css = """
    [data-testid="stLayoutWrapper"] .st-key-topbar [data-testid="stHorizontalBlock"] {
        flex-wrap: nowrap;
        gap: 0.35rem;
    }
    [data-testid="stLayoutWrapper"] .st-key-topbar .st-key-avatar,
    [data-testid="stLayoutWrapper"] .st-key-topbar .st-key-avatar > div,
    [data-testid="stLayoutWrapper"] .st-key-topbar .st-key-avatar [data-testid="stPopover"] {
        width: auto !important;
        min-width: max-content !important;
        flex: 0 0 auto !important;
    }
    [data-testid="stLayoutWrapper"] .st-key-topbar .st-key-avatar button,
    [data-testid="stLayoutWrapper"] .st-key-topbar .st-key-avatar [data-testid="stPopover"] > button {
        width: auto !important;
        min-width: max-content !important;
        max-width: none !important;
        white-space: nowrap !important;
        padding-inline: 0.7rem !important;
    }
    @media (max-width: 640px) {
        [data-testid="stLayoutWrapper"] .st-key-topbar [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap;
            justify-content: flex-end;
        }
        [data-testid="stLayoutWrapper"] .st-key-topbar [data-testid="stColumn"]:first-child {
            flex: 1 1 100%;
            width: 100%;
        }
    }
    """
    st.markdown(f"<style>{css}\n{topbar_css}</style>", unsafe_allow_html=True)


def page_header(title, subtitle=""):
    sub = f'<p class="au-page-sub">{esc(subtitle)}</p>' if subtitle else ""
    html(f'<h1 class="au-page-title">{esc(title)}</h1>{sub}')


def render_sidebar(user):
    with st.sidebar:
        html(brand_html())
        for label, page, icon, roles in NAV_ITEMS:
            if user is None and page != "app.py":
                continue
            if roles and (user is None or user["role"] not in roles):
                continue
            st.page_link(page, label=label, icon=icon)


def _on_search():
    if st.session_state.get("global_query", "").strip():
        st.session_state["_goto_dashboard"] = True


def _clear_search():
    st.session_state["global_query"] = ""


def render_topbar(user):
    activities = recent_activities(user["id"], 3)
    fresh = any(time_ago(a["when"]).endswith(("just now", "m ago", "h ago")) for a in activities)
    with st.container(key="topbar"):
        c_search, c_bell, c_gear, c_avatar = st.columns([6.4, 0.7, 0.7, 2.2], vertical_alignment="center")
        with c_search:
            st.text_input("Search", key="global_query", placeholder="Search anything...",
                          label_visibility="collapsed", on_change=_on_search)
        with c_bell:
            with st.container(key="bell_on" if fresh else "bell_off"):
                with st.popover(" ", icon=":material/notifications:"):
                    st.markdown("**Recent updates**")
                    if not activities:
                        st.caption("You're all caught up.")
                    for a in activities:
                        st.markdown(f"**{a['title']}**  \n{a['detail']} · {time_ago(a['when'])}")
        with c_gear:
            st.page_link("pages/7_Settings.py", label=" ", icon=":material/settings:")
        with c_avatar:
            with st.container(key="avatar"):
                with st.popover("Profile", icon=":material/account_circle:"):
                    st.markdown(f"**{user['username']}**")
                    st.caption(f"Role: {user['role']}")
                    st.page_link("pages/7_Settings.py", label="Settings", icon=":material/settings:")
                    if st.button("Sign out", key="topbar_signout", icon=":material/logout:"):
                        sign_out()
                        st.switch_page("app.py")
    if st.session_state.pop("_goto_dashboard", False):
        st.switch_page(DASHBOARD_PAGE)


def setup_page(title, icon="📘", roles=None, topbar=True, require=True):
    """Configure the page, apply the theme, draw the shell and enforce sign-in / roles."""
    st.set_page_config(page_title=f"{title} · AI Ustad", page_icon=icon, layout="wide",
                       initial_sidebar_state="auto")
    inject_css()
    user = restore_remembered_user()
    flush_cookie_job()
    render_sidebar(user)
    if user is None and not require:
        return None
    if user is None:
        st.warning("Please sign in from the Home page.")
        st.page_link("app.py", label="Go to sign in", icon=":material/login:")
        st.stop()
    if roles and user["role"] not in roles:
        st.error("You do not have permission to access this page.")
        st.stop()
    if topbar:
        render_topbar(user)
    return user
