import streamlit as st


def html(markup: str):
    st.markdown(markup, unsafe_allow_html=True)


def page_header(title: str, subtitle: str = ""):
    st.title(title)
    if subtitle:
        st.caption(subtitle)


def setup_page(title: str, icon: str = "📘", require: bool = True):
    st.set_page_config(page_title=f"AI Ustad · {title}", page_icon=icon, layout="wide")

    from auth import current_user, require_login

    user = require_login() if require else current_user()
    return user
