import streamlit as st

ICONS = {
    "book": """<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>""",
    "briefcase": """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>""",
    "spark_doc": """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>""",
    "quiz": """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>""",
    "library": """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m16 6 4 14"/><path d="M12 6v14"/><path d="M8 8v12"/><path d="M4 4v16"/></svg>""",
    "shield": """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>""",
    "chart": """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>""",
}

def apply_modern_theme():
    st.markdown(
        """
        <style>
          .block-container { padding-top: 1.25rem; padding-bottom: 5.5rem; max-width: 1120px; }
          .aiu-hero {
            position: relative;
            background: linear-gradient(135deg, #0B3B28 0%, #124E37 65%, #0D2F22 100%);
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 18px;
            padding: 1.35rem 1.5rem 1.35rem 1.75rem;
            overflow: hidden;
            margin-bottom: 1.25rem;
          }
          .aiu-hero::before {
            content: "";
            position: absolute;
            left: 0; top: 0; bottom: 0;
            width: 4px;
            background: #E07A5F;
          }
          .aiu-brand-row { display: flex; align-items: center; gap: 0.75rem; color: #FFFFFF; }
          .aiu-icon-badge {
            width: 42px; height: 42px; border-radius: 12px;
            background: rgba(255,255,255,0.12);
            display: grid; place-items: center; color: #FBBF24;
          }
          .aiu-title { font-size: 1.85rem; font-weight: 700; letter-spacing: -0.02em; margin: 0; line-height: 1.15; }
          .aiu-rule { width: 88px; height: 4px; border-radius: 999px; background: #F59E0B; margin: 0.7rem 0 0.85rem; }
          .aiu-sub { color: rgba(255,255,255,0.88); font-size: 1.02rem; line-height: 1.45; margin: 0; max-width: 46ch; }
          .stButton > button[kind="primary"], div[data-testid="stFormSubmitButton"] > button {
            border-radius: 12px;
            font-weight: 600;
            border: none;
            background: linear-gradient(180deg, #16A34A 0%, #0F766E 100%);
          }
          .stTextInput input, .stSelectbox div[data-baseweb="select"] > div {
            border-radius: 10px !important;
          }
          @media (max-width: 640px) {
            .aiu-title { font-size: 1.5rem; }
            .aiu-hero { padding: 1.1rem 1.15rem 1.1rem 1.35rem; }
          }
        </style>
        """,
        unsafe_allow_html=True,
    )

def render_hero(title="AI Ustad", subtitle="Multilingual AI learning assistant & teaching-post preparation (KPK Classes 5–10)"):
    st.markdown(
        f"""
        <div class="aiu-hero">
          <div class="aiu-brand-row">
            <div class="aiu-icon-badge">{ICONS["book"]}</div>
            <h1 class="aiu-title">{title}</h1>
          </div>
          <div class="aiu-rule"></div>
          <p class="aiu-sub">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
