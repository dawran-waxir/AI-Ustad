import streamlit as st

BRAND_LOGO_SVG = """
<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#FBBF24" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
  <path d="M2 6s3-2 10-2 10 2 10 2v13s-3-2-10-2-10 2-10 2V6z"/>
  <path d="M12 4v13"/>
  <path d="M12 2.2l.8 1.6 1.6.8-1.6.8-.8 1.6-.8-1.6-1.6-.8 1.6-.8z" fill="#FBBF24" stroke="none"/>
</svg>
"""


def inject_modern_ui():
    st.markdown(
        """
        <style>
          @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

          html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
          }

          /* Background with subtle ambient glow */
          .stApp {
            background:
              radial-gradient(600px 300px at 50% -60px, rgba(16, 185, 129, 0.22), transparent 70%),
              radial-gradient(400px 260px at 10% 10%, rgba(245, 158, 11, 0.10), transparent 70%),
              #0B0F0E !important;
            color: #F3F4F6 !important;
          }

          .block-container {
            max-width: 480px !important;
            padding: 1.25rem 1rem 5.5rem 1rem !important;
          }

          /* Hide Streamlit chrome clutter */
          [data-testid="stHeaderActionElements"] { display: none !important; }
          header[data-testid="stHeader"] { background: transparent !important; }

          /* Modern Hero Card */
          .aiu-hero {
            position: relative;
            background: linear-gradient(145deg, rgba(17, 54, 41, 0.92) 0%, rgba(12, 24, 21, 0.95) 100%);
            border: 1px solid rgba(16, 185, 129, 0.28);
            border-radius: 22px;
            padding: 1.35rem 1.3rem 1.25rem 1.3rem;
            box-shadow: 0 18px 45px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.08);
            margin-bottom: 1.1rem;
            overflow: hidden;
          }

          .aiu-hero::after {
            content: "";
            position: absolute;
            inset: 0;
            background-image: radial-gradient(rgba(255,255,255,0.06) 1px, transparent 1px);
            background-size: 16px 16px;
            pointer-events: none;
            opacity: 0.45;
          }

          .aiu-hero-inner { position: relative; z-index: 1; }

          .aiu-top-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.85rem;
          }

          .aiu-brand {
            display: flex;
            align-items: center;
            gap: 0.7rem;
          }

          .aiu-logo-box {
            width: 44px;
            height: 44px;
            border-radius: 13px;
            background: linear-gradient(135deg, rgba(16,185,129,0.22), rgba(245,158,11,0.16));
            border: 1px solid rgba(251, 191, 36, 0.35);
            display: grid;
            place-items: center;
            box-shadow: 0 6px 18px rgba(16,185,129,0.2);
          }

          .aiu-title {
            font-size: 1.55rem;
            font-weight: 800;
            letter-spacing: -0.03em;
            color: #FFFFFF;
            margin: 0;
            line-height: 1.1;
          }

          .aiu-pill {
            font-size: 0.7rem;
            font-weight: 600;
            color: #FCD34D;
            background: rgba(245, 158, 11, 0.14);
            border: 1px solid rgba(245, 158, 11, 0.32);
            padding: 0.24rem 0.6rem;
            border-radius: 999px;
            letter-spacing: 0.02em;
          }

          .aiu-subtitle {
            font-size: 0.92rem;
            line-height: 1.5;
            color: rgba(229, 231, 235, 0.82);
            margin: 0;
          }

          .aiu-tags {
            display: flex;
            flex-wrap: wrap;
            gap: 0.4rem;
            margin-top: 0.85rem;
          }

          .aiu-tag {
            font-size: 0.72rem;
            color: #A7F3D0;
            background: rgba(16, 185, 129, 0.12);
            border: 1px solid rgba(16, 185, 129, 0.24);
            padding: 0.2rem 0.55rem;
            border-radius: 999px;
          }

          /* Segmented Tabs (Sign in / Register) */
          div[data-baseweb="tab-list"] {
            background: rgba(255, 255, 255, 0.04) !important;
            border: 1px solid rgba(255, 255, 255, 0.08) !important;
            border-radius: 14px !important;
            padding: 4px !important;
            gap: 4px !important;
            margin-bottom: 0.9rem !important;
          }

          button[data-baseweb="tab"] {
            flex: 1 !important;
            border-radius: 10px !important;
            padding: 0.5rem 0.75rem !important;
            font-weight: 600 !important;
            color: #9CA3AF !important;
            border: none !important;
          }

          button[data-baseweb="tab"][aria-selected="true"] {
            background: linear-gradient(135deg, #10B981, #059669) !important;
            color: #FFFFFF !important;
            box-shadow: 0 4px 14px rgba(16, 185, 129, 0.35) !important;
          }

          div[data-baseweb="tab-highlight"] { display: none !important; }

          /* Auth Form Card */
          div[data-testid="stForm"] {
            background: rgba(18, 24, 22, 0.88) !important;
            border: 1px solid rgba(255, 255, 255, 0.08) !important;
            border-radius: 20px !important;
            padding: 1.25rem 1.15rem !important;
            box-shadow: 0 16px 40px rgba(0, 0, 0, 0.4) !important;
          }

          /* Inputs */
          .stTextInput label, .stSelectbox label {
            color: #D1D5DB !important;
            font-size: 0.82rem !important;
            font-weight: 500 !important;
            margin-bottom: 0.25rem !important;
          }

          .stTextInput input, .stSelectbox div[data-baseweb="select"] > div {
            background: rgba(255, 255, 255, 0.04) !important;
            border: 1px solid rgba(255, 255, 255, 0.12) !important;
            border-radius: 12px !important;
            color: #FFFFFF !important;
            padding: 0.6rem 0.75rem !important;
            transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
          }

          .stTextInput input:focus, .stSelectbox div[data-baseweb="select"] > div:focus-within {
            border-color: #10B981 !important;
            box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.2) !important;
          }

          /* Primary CTA Button */
          div[data-testid="stFormSubmitButton"] > button,
          .stButton > button[kind="primary"] {
            width: 100% !important;
            background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 13px !important;
            padding: 0.68rem 1rem !important;
            font-weight: 700 !important;
            font-size: 0.95rem !important;
            letter-spacing: 0.01em !important;
            box-shadow: 0 8px 22px rgba(16, 185, 129, 0.35) !important;
            transition: transform 0.15s ease, box-shadow 0.15s ease !important;
          }

          div[data-testid="stFormSubmitButton"] > button:hover {
            transform: translateY(-1px) !important;
            box-shadow: 0 12px 26px rgba(16, 185, 129, 0.45) !important;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero():
    st.markdown(
        f"""
        <div class="aiu-hero">
          <div class="aiu-hero-inner">
            <div class="aiu-top-row">
              <div class="aiu-brand">
                <div class="aiu-logo-box">{BRAND_LOGO_SVG}</div>
                <h1 class="aiu-title">AI Ustad</h1>
              </div>
              <span class="aiu-pill">KPK 5–10</span>
            </div>
            <p class="aiu-subtitle">
              Multilingual AI learning assistant &amp; teaching-post preparation built for students and educators.
            </p>
            <div class="aiu-tags">
              <span class="aiu-tag">English · اردو · پښتو</span>
              <span class="aiu-tag">PDF Tutor</span>
              <span class="aiu-tag">MCQs</span>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
