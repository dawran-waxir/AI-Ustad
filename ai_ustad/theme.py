"""Shared AI Ustad shell: theme CSS, sidebar navigation, top bar and page setup."""
from pathlib import Path

import streamlit as st

from auth import current_user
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

RESPONSIVE_SHELL_CSS = """
<style>
  /* Keep topbar container cleanly bounded on all viewports */
  [data-testid="stLayoutWrapper"]:has(.st-key-topbar),
  .st-key-topbar {
    max-width: 100%;
    overflow-x: clip;
  }

  /* Prevent the 4-item topbar row from stacking vertically on mobile */
  .st-key-topbar [data-testid="stHorizontalBlock"] {
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    gap: 0.45rem !important;
  }

  .st-key-topbar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    min-width: 0 !important;
  }

  .st-key-topbar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child {
    flex: 1 1 auto !important;
    width: auto !important;
  }

  .st-key-topbar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:not(:first-child) {
    flex: 0 0 auto !important;
    width: auto !important;
  }

  .st-key-topbar .stTextInput input {
    min-width: 0 !important;
    width: 100% !important;
  }

  /* Anchor notification badge inside the bell wrapper rather than drifting */
  .st-key-bell_on,
  .st-key-bell_off {
    position: relative;
    display: inline-flex;
    align-items: center;
    justify-content: center;
  }

  .st-key-bell_on [data-testid="stPopover"] > button,
  .st-key-bell_off [data-testid="stPopover"] > button,
  .st-key-topbar [data-testid="stPageLink"] > a,
  .st-key-avatar [data-testid="stPopover"] > button {
    min-width: 2.5rem !important;
    width: 2.5rem !important;
    height: 2.5rem !important;
    padding: 0 !important;
    white-space: nowrap !important;
    flex-shrink: 0 !important;
  }

  @media (max-width: 768px) {
    /* Slim header strip so the toggle does not leave a tall blank band */
    header[data-testid="stHeader"] {
      height: 3.1rem !important;
      min-height: 3.1rem !important;
    }

    [data-testid="stSidebarCollapsedControl"] {
      top: 0.45rem !important;
      left: 0.65rem !important;
      z-index: 50 !important;
    }

    .block-container {
      padding-top: 0.65rem !important;
      padding-left: 0.85rem !important;
      padding-right: 0.85rem !important;
    }

    .st-key-topbar {
      padding-left: 2.55rem !important;
    }

    .st-key-topbar [data-testid="stHorizontalBlock"] {
      gap: 0.35rem !important;
    }

    .st-key-bell_on [data-testid="stPopover"] > button,
    .st-key-bell_off [data-testid="stPopover"] > button,
    .st-key-topbar [data-testid="stPageLink"] > a,
    .st-key-avatar [data-testid="stPopover"] > button {
      min-width: 2.25rem !important;
      width: 2.25rem !important;
      height: 2.25rem !important;
    }
  }
</style>
"""


def html(markup):
    st.markdown(compact(markup), unsafe_allow_html=True)


def inject_css():
    if CSS_PATH.exists():
        css = CSS_PATH.read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    st.markdown(RESPONSIVE_SHELL_CSS, unsafe_allow_html=True)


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
        c_search, c_bell, c_gear, c_avatar = st.columns([8, .6, .6, .6], vertical_alignment="center")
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
                with st.popover(user["username"][:1].upper() or "?"):
                    st.markdown(f"**{user['username']}**")
                    st.caption(f"Role: {user['role']}")
                    st.page_link("pages/7_Settings.py", label="Settings", icon=":material/settings:")
                    if st.button("Sign out", key="topbar_signout", icon=":material/logout:"):
                        st.session_state.pop("user", None)
                        st.session_state.pop("global_query", None)
                        st.switch_page("app.py")
    if st.session_state.pop("_goto_dashboard", False):
        st.switch_page(DASHBOARD_PAGE)


def _resolve_user():
    user = current_user()
    if user is None:
        try:
            from auth import restore_remembered_user
            user = restore_remembered_user()
        except Exception:
            user = None
    return user


def setup_page(title, icon="📘", roles=None, topbar=True, require=True):
    """Configure the page, apply the theme, draw the shell and enforce sign-in / roles."""
    st.set_page_config(page_title=f"{title} · AI Ustad", page_icon=icon, layout="wide",
                       initial_sidebar_state="expanded")
    inject_css()
    user = _resolve_user()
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
