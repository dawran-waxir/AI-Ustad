import streamlit as st

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bg-deep: #02081b;
    --bg-panel: rgba(7, 19, 47, 0.88);
    --bg-sidebar: #040d24;
    --border-glow: rgba(56, 189, 248, 0.28);
    --text-main: #f3f7ff;
    --text-muted: #93a6c8;
    --blue: #1d75ff;
    --cyan: #38bdf8;
    --indigo: #4f46e5;
    --violet: #7c3aed;
}

/* Global App Background */
.stApp {
    background: radial-gradient(circle at top left, #08205a 0%, #02081b 48%, #01040f 100%) !important;
    color: var(--text-main) !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

/* Sidebar Styling */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #040d24 0%, #020817 100%) !important;
    border-right: 1px solid rgba(56, 189, 248, 0.18) !important;
}
[data-testid="stSidebar"] * {
    color: #cbd5e1 !important;
}
[data-testid="stSidebarNav"] a {
    border-radius: 10px !important;
    margin: 2px 6px !important;
    transition: all 0.2s ease !important;
}
[data-testid="stSidebarNav"] a:hover {
    background: rgba(37, 99, 235, 0.18) !important;
    color: #ffffff !important;
}
[data-testid="stSidebarNav"] a[aria-current="page"] {
    background: linear-gradient(90deg, #0b5cff, #1d4ed8) !important;
    color: #ffffff !important;
    box-shadow: 0 6px 18px rgba(29, 117, 255, 0.35) !important;
}

/* Hide default Streamlit header chrome */
header[data-testid="stHeader"] {
    background: transparent !important;
}

/* Headings */
h1, h2, h3, h4 {
    color: #f3f7ff !important;
    font-family: 'Inter', sans-serif !important;
    letter-spacing: -0.02em;
}

/* Glassmorphic Inputs / Selectboxes / Textareas */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stNumberInput > div > div > input,
.stSelectbox > div > div > div {
    background: rgba(10, 25, 61, 0.85) !important;
    color: #f3f7ff !important;
    border: 1px solid rgba(56, 189, 248, 0.28) !important;
    border-radius: 10px !important;
}

/* Primary Buttons */
.stButton > button,
.stDownloadButton > button,
.stLinkButton > a {
    background: linear-gradient(135deg, #1d75ff, #3b82f6) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.2rem !important;
    box-shadow: 0 4px 16px rgba(29, 117, 255, 0.32) !important;
    transition: transform 0.15s ease, box-shadow 0.15s ease !important;
}
.stButton > button:hover,
.stDownloadButton > button:hover,
.stLinkButton > a:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 22px rgba(56, 189, 248, 0.42) !important;
}

/* Metric Cards */
[data-testid="stMetric"] {
    background: rgba(7, 19, 47, 0.85) !important;
    border: 1px solid rgba(56, 189, 248, 0.22) !important;
    border-radius: 14px !important;
    padding: 16px 20px !important;
}
[data-testid="stMetricValue"] {
    color: #38bdf8 !important;
    font-weight: 800 !important;
}
[data-testid="stMetricLabel"] {
    color: #93a6c8 !important;
}

/* Containers / Expanders / Tabs */
[data-testid="stExpander"],
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(7, 19, 47, 0.72) !important;
    border: 1px solid rgba(56, 189, 248, 0.2) !important;
    border-radius: 14px !important;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}
.stTabs [data-baseweb="tab"] {
    background: rgba(255, 255, 255, 0.04) !important;
    border-radius: 10px 10px 0 0 !important;
    color: #93a6c8 !important;
    padding: 8px 16px !important;
}
.stTabs [aria-selected="true"] {
    background: rgba(29, 117, 255, 0.25) !important;
    color: #38bdf8 !important;
    border-bottom: 2px solid #38bdf8 !important;
}

/* Custom AI Ustad Components */
.au-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 6px 4px 18px 4px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.07);
    margin-bottom: 12px;
}
.au-brand-icon {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    background: linear-gradient(135deg, #2563eb, #38bdf8);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    box-shadow: 0 0 18px rgba(37, 99, 235, 0.7);
}
.au-brand-text {
    font-size: 21px;
    font-weight: 800;
    color: #ffffff;
}
.au-brand-text span {
    color: #38bdf8;
}

.au-hero {
    background: linear-gradient(135deg, rgba(13, 36, 94, 0.85), rgba(5, 15, 38, 0.92));
    border: 1px solid rgba(56, 189, 248, 0.3);
    border-radius: 18px;
    padding: 24px 28px;
    margin-bottom: 20px;
    box-shadow: 0 0 32px rgba(0, 102, 255, 0.16);
}
.au-hero h1 {
    font-size: 28px !important;
    margin: 0 0 6px 0 !important;
}
.au-hero h1 span {
    color: #38bdf8;
}
.au-hero p {
    color: #93a6c8;
    font-size: 14px;
    margin: 0;
}

.au-card {
    border-radius: 16px;
    padding: 22px;
    border: 1px solid rgba(255, 255, 255, 0.12);
    height: 100%;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.au-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 28px rgba(0, 102, 255, 0.25);
}
.au-card-indigo {
    background: linear-gradient(155deg, rgba(67, 56, 202, 0.48), rgba(15, 23, 66, 0.92));
}
.au-card-blue {
    background: linear-gradient(155deg, rgba(2, 132, 199, 0.45), rgba(10, 29, 74, 0.92));
}
.au-card-violet {
    background: linear-gradient(155deg, rgba(124, 58, 237, 0.45), rgba(22, 20, 68, 0.92));
}
.au-card-icon {
    width: 44px;
    height: 44px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    margin-bottom: 12px;
}
.au-icon-indigo { background: #6366f1; box-shadow: 0 0 16px rgba(99, 102, 241, 0.65); }
.au-icon-blue   { background: #0ea5e9; box-shadow: 0 0 16px rgba(14, 165, 233, 0.65); }
.au-icon-violet { background: #8b5cf6; box-shadow: 0 0 16px rgba(139, 92, 246, 0.65); }

.au-card h3 {
    font-size: 18px !important;
    margin: 0 0 6px 0 !important;
}
.au-card p {
    font-size: 13px;
    color: #cbd5e1;
    line-height: 1.45;
    margin: 0 0 14px 0;
}

.au-panel {
    background: rgba(7, 19, 47, 0.85);
    border: 1px solid rgba(56, 189, 248, 0.2);
    border-radius: 16px;
    padding: 20px;
    margin-top: 10px;
}
.au-activity-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 12px;
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.03);
    margin-bottom: 10px;
}
.au-activity-row:last-child {
    margin-bottom: 0;
}
.au-activity-title {
    font-size: 14px;
    font-weight: 600;
    color: #f3f7ff;
}
.au-activity-meta {
    font-size: 12px;
    color: #93a6c8;
}
.au-badge {
    font-size: 11px;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 999px;
    background: rgba(56, 189, 248, 0.14);
    color: #38bdf8;
    border: 1px solid rgba(56, 189, 248, 0.3);
}

.au-progress-wrap {
    display: flex;
    align-items: center;
    justify-content: space-around;
    gap: 16px;
    padding: 12px 0;
}
.au-ring {
    position: relative;
    width: 132px;
    height: 132px;
}
.au-ring svg {
    transform: rotate(-90deg);
}
.au-ring-label {
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}
.au-ring-label strong {
    font-size: 24px;
    color: #ffffff;
}
.au-ring-label span {
    font-size: 11px;
    color: #93a6c8;
}
</style>
"""


def apply_theme():
    """Inject the AI Ustad glowing dark-blue/cyan CSS theme and sidebar brand."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown(
            """
            <div class="au-brand">
                <div class="au-brand-icon">🎓</div>
                <div class="au-brand-text">AI <span>Ustad</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_hero(title_prefix: str, highlight: str, subtitle: str):
    """Render a glowing hero header banner."""
    st.markdown(
        f"""
        <div class="au-hero">
            <h1>{title_prefix} <span>{highlight}</span></h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_progress_ring(percentage: float, label: str = "Complete"):
    """Render a glowing SVG circular progress ring."""
    pct = max(0.0, min(100.0, float(percentage)))
    circumference = 326.73  # 2 * pi * 52
    offset = circumference * (1 - pct / 100.0)
    st.markdown(
        f"""
        <div class="au-ring" style="margin:0 auto;">
            <svg width="132" height="132">
                <circle cx="66" cy="66" r="52" fill="none" stroke="rgba(255,255,255,0.08)" stroke-width="11"/>
                <circle cx="66" cy="66" r="52" fill="none" stroke="#22d3ee" stroke-width="11"
                        stroke-linecap="round" stroke-dasharray="{circumference:.2f}" stroke-dashoffset="{offset:.2f}"/>
            </svg>
            <div class="au-ring-label">
                <strong>{pct:.0f}%</strong>
                <span>{label}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
