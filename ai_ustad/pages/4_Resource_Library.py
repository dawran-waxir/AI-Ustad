import streamlit as st
from pathlib import Path
from auth import require_login
from database import get_db

st.set_page_config(page_title="Resource Library", page_icon="📚", layout="wide")
from ui_theme import apply_theme
apply_theme()
user = require_login()
st.title("Past Papers and Preparation Resource Library")
st.caption("Only published resources are shown to learners. Official status must be verified by an authorised reviewer.")

with get_db() as conn:
    rows = conn.execute("""
      SELECT * FROM resources WHERE review_status='Published' AND visibility='Public'
      ORDER BY created_at DESC
    """).fetchall()

types = sorted({r["resource_type"] for r in rows})
agencies = sorted({r["agency"] for r in rows if r["agency"]})
col1,col2 = st.columns(2)
with col1:
    type_filter = st.selectbox("Resource type", ["All"] + types)
with col2:
    agency_filter = st.selectbox("Agency", ["All"] + agencies)

filtered = [r for r in rows
            if (type_filter == "All" or r["resource_type"] == type_filter)
            and (agency_filter == "All" or r["agency"] == agency_filter)]
if not filtered:
    st.info("No published resources match these filters yet. Administrators can add ETEA papers, other past papers, guides, books, notes and syllabi.")
for r in filtered:
    with st.container(border=True):
        st.subheader(r["title"])
        st.write(f"**Type:** {r['resource_type']} · **Agency:** {r['agency'] or 'Not specified'} · **Year/edition:** {r['year'] or r['edition'] or 'Not specified'}")
        st.write(f"**Post:** {r['post_title'] or 'General'} · **Subject:** {r['subject'] or 'Not specified'} · **Language:** {r['language']}")
        st.caption(f"Source status: {r['source_status']} · Permission: {r['permission_status']}")
        if r["description"]:
            st.write(r["description"])
        if r["file_path"] and Path(r["file_path"]).is_file():
            with open(r["file_path"], "rb") as f:
                st.download_button("Download resource", f.read(), file_name=Path(r["file_path"]).name,
                                   key=f"download_{r['id']}")
        elif r["source_url"]:
            st.link_button("Open source", r["source_url"])
