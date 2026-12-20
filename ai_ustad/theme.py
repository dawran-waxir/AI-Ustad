import streamlit as st

CUSTOM_CSS = r"""
<style>
:root {
  --au-bg-0: #01040f;
  --au-bg-1: #02081b;
  --au-bg-2: #071944;
  --au-card: rgba(7, 19, 47, 0.88);
  --au-border: rgba(56, 189, 248, 0.28);
  --au-text: #f3f7ff;
  --au-muted: #9fb3d9;
  --au-cyan: #38bdf8;
  --au-blue: #1d75ff;
}

/* Deep navy canvas (overrides default charcoal fallback) */
.stApp,
[data-testid="stAppViewContainer"] {
  background: radial-gradient(circle at 18% 12%, #0a286e 0%, #02081b 48%, #01040f 100%) !important;
  color: var(--au-text) !important;
}

header[data-testid="stHeader"] {
  background: transparent !important;
}

/* Sidebar navy styling + clean spacing */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #040d24 0%, #020817 100%) !important;
  border-right: 1px solid rgba(56, 189, 248, 0.18) !important;
}

[data-testid="stSidebarNav"] a {
  border-radius: 10px !important;
  margin: 2px 6px !important;
}

[data-testid="stSidebarNav"] a[aria-current="page"] {
  background: linear-gradient(90deg, #0b5cff, #1d4ed8) !important;
  color: #ffffff !important;
}

/* Auth / glass panels */
[data-testid="stForm"],
[data-testid="stExpander"],
.st-key-auth_card {
  background: var(--au-card) !important;
  border: 1px solid var(--au-border) !important;
  border-radius: 18px !important;
  box-shadow: 0 12px 32px rgba(2, 12, 40, 0.45) !important;
}

.au-auth-title {
  font-size: 1.35rem;
  font-weight: 700;
  color: var(--au-text);
  margin-bottom: 4px;
}

.au-auth-sub,
.au-note {
  color: var(--au-muted);
  font-size: 0.9rem;
}

/* Primary buttons in AI Ustad blue/cyan instead of default red */
.stButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"] {
  background: linear-gradient(135deg, #1d75ff, #0ea5e9) !important;
  border: none !important;
  color: #ffffff !important;
  font-weight: 600 !important;
  border-radius: 10px !important;
}

.stTabs [aria-selected="true"] {
  color: var(--au-cyan) !important;
  border-bottom-color: var(--au-cyan) !important;
}

/* Hero & media safety on both desktop and mobile */
.au-hero,
.au-hero-brand,
[data-testid="stImage"] img {
  max-width: 100% !important;
  height: auto !important;
}

.au-topbar-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.au-icon-pill {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 38px;
  height: 38px;
  padding: 0 10px;
  border-radius: 11px;
  background: rgba(10, 25, 61, 0.92);
  border: 1px solid rgba(56, 189, 248, 0.28);
  color: var(--au-text);
  white-space: nowrap;
  flex-shrink: 0;
}

.au-icon-pill .au-dot {
  position: absolute;
  top: 7px;
  right: 7px;
  width: 7px;
  height: 7px;
  border-radius: 999px;
  background: #ff4d6d;
}

/* Mobile-first polish */
@media (max-width: 768px) {
  .block-container {
    padding-top: 3.85rem !important;
    padding-left: 0.9rem !important;
    padding-right: 0.9rem !important;
  }

  /* Stack split columns (hero left, auth right) cleanly on phones */
  [data-testid="stHorizontalBlock"] {
    flex-wrap: wrap !important;
    gap: 14px !important;
  }

  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    flex: 1 1 100% !important;
    width: 100% !important;
    min-width: 100% !important;
  }

  /* Keep utility icon pills on one horizontal row */
  [data-testid="stHorizontalBlock"].au-topbar-row {
    flex-wrap: nowrap !important;
    gap: 8px !important;
    align-items: center !important;
  }

  [data-testid="stHorizontalBlock"].au-topbar-row > [data-testid="stColumn"] {
    flex: 0 1 auto !important;
    width: auto !important;
    min-width: 0 !important;
  }

  .au-hero-title {
    font-size: 1.65rem !important;
    line-height: 1.15 !important;
  }
}
</style>
"""


def html(markup: str):
    st.markdown(markup, unsafe_allow_html=True)


def page_header(title: str, subtitle: str = ""):
    st.title(title)
    if subtitle:
        st.caption(subtitle)


def setup_page(title: str, icon: str = "📘", require: bool = True):
    st.set_page_config(page_title=f"AI Ustad · {title}", page_icon=icon, layout="wide")
    html(CUSTOM_CSS)

    from auth import current_user, require_login

    return require_login() if require else current_user()
