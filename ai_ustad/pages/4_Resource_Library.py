import streamlit as st
from theme import setup_page, html
from ui_art import panel_title_html, empty_html, esc

user = setup_page("Resources Library", "📚", require=True)

if not user or not isinstance(user, dict) or not user.get("id"):
    st.warning("Please sign in on the Home page to access your Resources Library.")
    if st.button("Go to Home / Sign In", key="lib_go_home", type="primary"):
        st.switch_page("app.py")
    st.stop()

user_id = user["id"]
username = esc(user.get("username", "Learner"))

html(panel_title_html(f"Resources Library · {username}"))
st.caption("Organize KPK syllabus notes, PDFs, reference links, and study bookmarks.")

st.session_state.setdefault("resources_library", [])

with st.form("add_resource_form", clear_on_submit=True):
    c1, c2 = st.columns([2, 1])
    with c1:
        title = st.text_input("Resource title", placeholder="e.g., KPK Class 10 Physics — Chapter 4 Notes")
    with c2:
        category = st.selectbox(
            "Category",
            ["Notes", "PDF", "Syllabus", "Link / Reference"],
            key="lib_category",
        )
    url_or_ref = st.text_input(
        "Link or file reference (optional)",
        placeholder="https://... or filename.pdf",
    )
    summary = st.text_area(
        "Key takeaways / tags",
        placeholder="Short summary, board/class tags, or exam topics...",
        height=110,
    )
    submitted = st.form_submit_button("Save to Library", type="primary")

if submitted:
    if not title.strip():
        st.warning("Please enter a resource title.")
    else:
        st.session_state["resources_library"].append(
            {
                "id": f"res_{len(st.session_state['resources_library']) + 1}",
                "user_id": user_id,
                "title": title.strip(),
                "category": category,
                "ref": url_or_ref.strip(),
                "summary": summary.strip(),
            }
        )
        st.success("Resource saved to your library.")

user_items = [r for r in st.session_state["resources_library"] if r.get("user_id") == user_id]

f1, f2 = st.columns([2, 1])
with f1:
    search_term = st.text_input("Filter library", placeholder="Search title, tags, or notes...", key="lib_filter")
with f2:
    filter_cat = st.selectbox(
        "Filter by category",
        ["All", "Notes", "PDF", "Syllabus", "Link / Reference"],
        key="lib_filter_cat",
    )

filtered = [
    r
    for r in user_items
    if (filter_cat == "All" or r["category"] == filter_cat)
    and (
        not search_term.strip()
        or search_term.strip().lower() in f"{r['title']} {r['summary']} {r['ref']}".lower()
    )
]

if not filtered:
    html(empty_html("No matching resources yet. Add a note, PDF reference, or link above."))
else:
    for item in reversed(filtered):
        with st.expander(f"[{item['category']}] {item['title']}"):
            if item["ref"]:
                st.write(f"**Reference:** {item['ref']}")
            st.write(item["summary"] or "No summary added.")
            if st.button("Remove", key=f"del_{item['id']}"):
                st.session_state["resources_library"] = [
                    r for r in st.session_state["resources_library"] if r["id"] != item["id"]
                ]
                st.rerun()
