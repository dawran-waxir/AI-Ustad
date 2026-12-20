import streamlit as st

CUSTOM_CSS = r"""
<style>
.au-topbar-mobile {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  width: 100%;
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
  background: rgba(10, 25, 61, 0.9);
  border: 1px solid rgba(56, 189, 248, 0.28);
  color: #f3f7ff;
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

@media (max-width: 768px) {
  .block-container {
    padding-top: 3.75rem !important;
    padding-left: 0.9rem !important;
    padding-right: 0.9rem !important;
  }

  [data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important;
    gap: 8px !important;
    align-items: center !important;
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
