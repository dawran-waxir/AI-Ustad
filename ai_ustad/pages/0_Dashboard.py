import streamlit as st
from dashboard_service import recent_activities, weekly_progress, global_search, time_ago
from theme import setup_page, html
from ui_art import (
    welcome_html,
    card_head_html,
    panel_title_html,
    activity_row_html,
    empty_html,
    progress_html,
    esc,
)

user = setup_page("Dashboard", "📊", require=True)

if not user or not isinstance(user, dict) or not user.get("id"):
    st.warning("Please sign in on the Home page to view your dashboard.")
    if st.button("Go to Home / Sign In", key="dash_go_home", type="primary"):
        st.switch_page("app.py")
    st.stop()

username = esc(user.get("username", "Learner"))
user_id = user["id"]

def go(page: str, focus: str | None = None) -> None:
    if focus:
        st.session_state["pdf_focus"] = focus
    st.switch_page(page)


html(welcome_html(username))

# ---- search results (shown only after using the top-bar search) -----------------------
query = st.session_state.get("global_query", "").strip()
if query:
    with st.container(key="panel_search"):
        head, clear = st.columns([5, 1], vertical_alignment="center")
        with head:
            html(panel_title_html(f"Search results for “{esc(query)}”"))
        with clear:
            st.button(
                "Clear",
                key="clear_search",
                icon=":material/close:",
                on_click=lambda: st.session_state.update(global_query=""),
            )
        hits = global_search(user_id, query)
        if not hits:
            html(empty_html("Nothing matched. Try a different word."))
        for hit in hits:
            row, open_col = st.columns([5, 1], vertical_alignment="center")
            with row:
                html(
                    activity_row_html(
                        "quiz" if hit["kind"] == "Quiz" else "document",
                        hit["title"],
                        f"{hit['kind']} · {hit['detail']}",
                    )
                )
            with open_col:
                st.page_link(hit["page"], label="Open", icon=":material/arrow_forward:")

# ---- three action cards ---------------------------------------------------------------
c1, c2, c3 = st.columns(3, gap="medium")
with c1:
    with st.container(key="card_upload"):
        html(
            card_head_html(
                "upload",
                "purple",
                "Upload & Learn",
                "Upload documents and get AI insights",
            )
        )
        if st.button(
            "Upload Document",
            key="dash_upload",
            type="primary",
            icon=":material/cloud_upload:",
        ):
            go("pages/2_PDF_Tutor.py", "ask")
with c2:
    with st.container(key="card_quiz"):
        html(card_head_html("quiz", "blue", "AI Quiz", "Generate smart quizzes"))
        if st.button(
            "Take Quiz",
            key="dash_quiz",
            type="primary",
            icon=":material/play_arrow:",
        ):
            go("pages/3_Quiz_Center.py")
with c3:
    with st.container(key="card_summary"):
        html(
            card_head_html(
                "summary",
                "violet",
                "Generate Summary",
                "Get key points instantly",
            )
        )
        if st.button(
            "Summarize",
            key="dash_summary",
            type="primary",
            icon=":material/auto_awesome:",
        ):
            go("pages/2_PDF_Tutor.py", "summary")

# ---- recent activity + learning progress ---------------------------------------------
st.write("")
left, right = st.columns([1.1, 1], gap="medium")
with left:
    with st.container(key="panel_recent"):
        html(panel_title_html("Recent Activities"))
        activities = recent_activities(user_id, 4)
        if not activities:
            html(empty_html("No activity yet. Upload a PDF or take a quiz to get started."))
        for a in activities:
            row, view = st.columns([4.2, 1], vertical_alignment="center")
            with row:
                html(
                    activity_row_html(
                        a["kind"],
                        a["title"],
                        f"{a['detail']} · {time_ago(a['when'])}",
                    )
                )
            with view:
                st.page_link(a["page"], label="View", icon=":material/arrow_forward:")
with right:
    with st.container(key="panel_progress"):
        html(panel_title_html("Learning Progress"))
        progress = weekly_progress(user_id)
        html(progress_html(progress["overall"], progress["bars"]))
        if progress["attempts"] == 0:
            st.caption("Complete a quiz and your average score and daily results will appear here.")
        else:
            st.caption(
                f"Average score across {progress['attempts']} quiz attempt(s) · bars show the last 7 days."
            )
