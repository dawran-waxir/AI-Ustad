/* AI Ustad — dark-blue glass design system */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  --au-text: #eaf1ff;
  --au-muted: #8fa4d9;
  --au-stroke: rgba(110, 150, 255, .26);
  --au-stroke-soft: rgba(110, 150, 255, .14);
  --au-blue: #2f6bff;
  --au-cyan: #38bdf8;
  --au-violet: #6d4aff;
  --au-glass: linear-gradient(155deg, rgba(60, 104, 255, .17), rgba(10, 28, 105, .42));
  --au-font: 'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
}

/* ---------- canvas ---------- */
.stApp {
  background:
    radial-gradient(1100px 620px at 88% -8%, rgba(37, 99, 255, .55), transparent 60%),
    radial-gradient(900px 640px at -5% 108%, rgba(20, 120, 255, .34), transparent 55%),
    linear-gradient(160deg, #020a2e 0%, #041147 48%, #061a63 100%);
  color: var(--au-text);
  font-family: var(--au-font);
}
.stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp input, .stApp textarea, .stApp [data-testid="stMarkdownContainer"] * {
  font-family: var(--au-font);
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stDecoration"], #MainMenu, footer, [data-testid="stDeployButton"],
[data-testid="stMainMenu"], [data-testid="stToolbarActions"], [data-testid="stAppDeployButton"] { display: none !important; }

/* Never hide the toolbar itself: it holds the button that reopens a collapsed sidebar. */
[data-testid="stHeader"] { z-index: 999990; pointer-events: none; }
[data-testid="stHeader"] > * { pointer-events: auto; }
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] {
  display: flex !important; visibility: visible !important; opacity: 1 !important; z-index: 999999;
}
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] button, [data-testid="collapsedControl"] button {
  color: #cfdcff; background: rgba(255, 255, 255, .08); border: 1px solid var(--au-stroke); border-radius: 12px;
}
[data-testid="stSidebarCollapseButton"] { opacity: 1 !important; visibility: visible !important; }
.block-container { max-width: 1280px; padding: 1.2rem 2rem 3rem; }
h1, h2, h3 { letter-spacing: -.015em; }
hr { border-color: var(--au-stroke-soft) !important; }

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, rgba(7, 22, 92, .94), rgba(3, 12, 58, .97));
  border-right: 1px solid var(--au-stroke);
  backdrop-filter: blur(16px);
}
[data-testid="stSidebarNav"] { display: none !important; }
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] { padding-top: .8rem; }
.au-brand { display: flex; align-items: center; gap: .7rem; padding: .3rem .4rem 1.1rem;
  font-size: 1.25rem; font-weight: 700; color: #fff; }
.au-brand img { border-radius: 11px; box-shadow: 0 0 22px rgba(47, 107, 255, .6); }
[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"] {
  display: flex; align-items: center; gap: .7rem; padding: .62rem .85rem; margin-bottom: .15rem;
  border-radius: 12px; color: #b4c4f4; border: 1px solid transparent; transition: all .15s ease;
}
[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"]:hover {
  background: rgba(80, 120, 255, .12); color: #fff;
}
[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"][aria-current="page"] {
  background: linear-gradient(90deg, rgba(47, 107, 255, .55), rgba(47, 107, 255, .16));
  border-color: rgba(125, 165, 255, .5); color: #fff;
  box-shadow: 0 0 26px rgba(47, 107, 255, .32), inset 0 1px 0 rgba(255, 255, 255, .12);
}
[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"] p { color: inherit; font-weight: 500; font-size: .95rem; }

/* ---------- glass surfaces ---------- */
[class*="st-key-panel_"], [class*="st-key-card_"], .st-key-auth_card, [data-testid="stVerticalBlockBorderWrapper"], [data-testid="stExpander"], [data-testid="stMetric"],
[data-testid="stForm"], [data-testid="stFileUploader"] section {
  background: var(--au-glass);
  border: 1px solid var(--au-stroke) !important;
  border-radius: 20px;
  box-shadow: 0 12px 40px rgba(0, 10, 60, .42), inset 0 1px 0 rgba(255, 255, 255, .06);
  backdrop-filter: blur(14px);
}
[class*="st-key-panel_"], [class*="st-key-card_"], .st-key-auth_card { padding: 1.1rem 1.25rem 1.2rem; }
[data-testid="stVerticalBlockBorderWrapper"] { padding: .2rem .3rem; }
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlockBorderWrapper"],
[class*="st-key-panel_"] [data-testid="stVerticalBlockBorderWrapper"],
[class*="st-key-card_"] [data-testid="stVerticalBlockBorderWrapper"] { box-shadow: none; background: transparent; }
[data-testid="stExpander"] { overflow: hidden; }
[data-testid="stExpander"] details { border: 0 !important; }
[data-testid="stMetric"] { padding: 1rem 1.2rem; }
[data-testid="stMetricValue"] { color: #fff; font-weight: 700; }
[data-testid="stMetricLabel"] p { color: var(--au-muted); }
[data-testid="stAlert"] { border-radius: 14px; border: 1px solid var(--au-stroke-soft); backdrop-filter: blur(8px); }

/* ---------- top bar ---------- */
.st-key-topbar { margin-bottom: 1.1rem; }
.st-key-topbar [data-testid="stTextInput"] input {
  height: 44px; border-radius: 14px; padding-left: 2.5rem; background-color: rgba(255, 255, 255, .06);
  background-repeat: no-repeat; background-position: 14px center; background-size: 18px;
  background-image: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%238fa4d9' stroke-width='2' stroke-linecap='round'%3E%3Ccircle cx='11' cy='11' r='6.5'/%3E%3Cpath d='m16 16 4.5 4.5'/%3E%3C/svg%3E");
}
.st-key-topbar button, .st-key-topbar a[data-testid="stPageLink-NavLink"] {
  width: 44px; height: 44px; min-height: 44px; padding: 0; justify-content: center; border-radius: 50%;
  background: rgba(255, 255, 255, .06); border: 1px solid var(--au-stroke); color: #cfdcff;
}
.st-key-topbar .st-key-avatar button {
  background: linear-gradient(135deg, #3b82ff, #7c5cff); color: #fff; font-weight: 700; border-color: rgba(255, 255, 255, .35);
}
.st-key-bell_on button::after {
  content: ""; position: absolute; top: 7px; right: 9px; width: 9px; height: 9px; border-radius: 50%;
  background: #ff4d6a; box-shadow: 0 0 0 2px #0a1c70;
}
.st-key-bell_on, .st-key-bell_off { position: relative; }

/* ---------- inputs ---------- */
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div {
  background-color: rgba(255, 255, 255, .05) !important; border-radius: 12px !important;
  border: 1px solid var(--au-stroke) !important;
}
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within, [data-baseweb="select"] > div:focus-within {
  border-color: #5b8dff !important; box-shadow: 0 0 0 3px rgba(47, 107, 255, .25);
}
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea { color: var(--au-text) !important; }
[data-testid="stWidgetLabel"] p { color: #c4d2fa; font-weight: 500; }
[data-testid="stFileUploader"] section { border-style: dashed !important; padding: 1rem; }
[data-testid="stFileUploader"] button { border-radius: 10px; }

/* ---------- buttons ---------- */
.stApp [data-testid^="stBaseButton-secondary"], .stApp button[kind="secondary"] {
  background: rgba(255, 255, 255, .06); border: 1px solid var(--au-stroke); color: #dbe6ff; border-radius: 12px;
  transition: all .15s ease;
}
.stApp [data-testid^="stBaseButton-secondary"]:hover, .stApp button[kind="secondary"]:hover {
  background: rgba(80, 120, 255, .18); border-color: #5b8dff; color: #fff;
}
.stApp [data-testid^="stBaseButton-primary"], .stApp button[kind="primary"],
.stApp [data-testid^="stBaseButton-primaryFormSubmit"] {
  background: linear-gradient(135deg, #2f6bff, #1b8cff); border: 0; color: #fff; border-radius: 12px; font-weight: 600;
  box-shadow: 0 8px 22px rgba(47, 107, 255, .42);
}
.stApp [data-testid^="stBaseButton-primary"]:hover, .stApp button[kind="primary"]:hover {
  filter: brightness(1.12); transform: translateY(-1px);
}
.stApp [data-testid="stFormSubmitButton"] button { width: 100%; }
.stApp [data-testid^="stBaseButton"][disabled], .stApp button:disabled { opacity: .45; box-shadow: none; }

/* ---------- tabs / radio / misc ---------- */
[data-baseweb="tab-list"] { gap: .4rem; border-bottom: 1px solid var(--au-stroke-soft); }
[data-baseweb="tab"] { color: var(--au-muted); border-radius: 10px 10px 0 0; }
[data-baseweb="tab"][aria-selected="true"] { color: #fff; }
[data-baseweb="tab-highlight"] { background: linear-gradient(90deg, #2f6bff, #38bdf8) !important; height: 3px !important; border-radius: 3px; }
[data-testid="stDataFrame"] { border: 1px solid var(--au-stroke-soft); border-radius: 14px; overflow: hidden; }
.stApp .stRadio [role="radiogroup"][aria-orientation="horizontal"], .stApp div[role="radiogroup"] { gap: .5rem; }

/* ---------- page headers ---------- */
.au-page-title { font-size: 1.9rem; font-weight: 700; margin: 0; letter-spacing: -.02em; }
.au-page-title span { color: var(--au-cyan); }
.au-page-sub { color: var(--au-muted); margin: .25rem 0 1.1rem; }
.au-welcome h1 { font-size: 2.1rem; font-weight: 700; margin: 0; padding: 0; letter-spacing: -.02em; line-height: 1.2; }
.au-welcome h1 span { color: var(--au-cyan); }
.au-welcome h1 i { font-style: normal; }
.au-welcome p { color: var(--au-muted); margin: .3rem 0 1.2rem; font-size: 1.02rem; }

/* ---------- dashboard cards ---------- */
.au-card-head { display: flex; gap: .85rem; align-items: center; margin-bottom: .9rem; }
.au-ico-box { width: 44px; height: 44px; border-radius: 13px; display: grid; place-items: center; flex: none;
  box-shadow: 0 6px 18px rgba(30, 60, 220, .45), inset 0 1px 0 rgba(255, 255, 255, .25); }
.au-ico-box.purple { background: linear-gradient(135deg, #5a3df0, #7d5cff); }
.au-ico-box.blue { background: linear-gradient(135deg, #1c64ff, #2aa4ff); }
.au-ico-box.violet { background: linear-gradient(135deg, #5b3ff2, #9a5cf6); }
.au-card-title { font-weight: 700; font-size: 1.05rem; color: #fff; }
.au-card-sub { color: var(--au-muted); font-size: .8rem; margin-top: .1rem; }
.st-key-card_upload button, .st-key-card_quiz button, .st-key-card_summary button { width: 100%; height: 44px; }
.st-key-card_summary button[kind="primary"], .st-key-card_summary [data-testid^="stBaseButton-primary"] {
  background: linear-gradient(135deg, #5b3ff2, #8a5cf6); box-shadow: 0 8px 22px rgba(109, 74, 255, .45);
}
.au-panel-title { font-weight: 700; font-size: 1.05rem; margin-bottom: .7rem; color: #fff; }

/* ---------- activity list ---------- */
.au-act { display: flex; align-items: center; gap: .85rem; padding: .6rem .85rem; border-radius: 14px;
  background: rgba(255, 255, 255, .04); border: 1px solid var(--au-stroke-soft); }
.au-act-text { min-width: 0; }
.au-act .t { font-weight: 600; font-size: .92rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.au-act .s { color: var(--au-muted); font-size: .78rem; }
.au-file { width: 36px; height: 40px; border-radius: 9px; display: grid; place-items: center; flex: none;
  font-size: .6rem; font-weight: 800; letter-spacing: .04em; }
.au-file.pdf { background: rgba(255, 70, 95, .16); color: #ff6479; border: 1px solid rgba(255, 90, 115, .4); }
.au-file.quiz { background: rgba(47, 107, 255, .2); border: 1px solid rgba(110, 160, 255, .45); }
.au-empty { color: var(--au-muted); padding: 1.1rem .4rem; text-align: center; font-size: .92rem; }
.st-key-panel_recent a[data-testid="stPageLink-NavLink"] {
  flex-direction: row-reverse; justify-content: flex-end; color: #6fa3ff; font-weight: 600; padding: .3rem 0;
}
.st-key-panel_recent a[data-testid="stPageLink-NavLink"]:hover { color: #fff; }

/* ---------- progress ---------- */
.au-progress { display: flex; align-items: center; gap: 1.4rem; min-height: 170px; }
.au-ring { width: 150px; height: 150px; flex: none; filter: drop-shadow(0 0 18px rgba(47, 140, 255, .45)); }
.au-bars { flex: 1; display: flex; align-items: flex-end; justify-content: space-between; gap: .55rem; height: 150px; }
.au-bar { flex: 1; height: 100%; display: flex; flex-direction: column; justify-content: flex-end; align-items: center; gap: .4rem; }
.au-bar .b { width: 100%; max-width: 30px; border-radius: 7px 7px 3px 3px;
  background: linear-gradient(180deg, #38bdf8, #2f6bff); box-shadow: 0 0 14px rgba(47, 130, 255, .45); }
.au-bar .b.off { background: rgba(120, 160, 255, .22); box-shadow: none; }
.au-bar span { font-size: .72rem; color: var(--au-muted); }

/* ---------- landing hero ---------- */
.au-hero { padding: .6rem 0 0; }
.au-hero-brand { display: flex; align-items: center; gap: 1.1rem; margin-bottom: 1.8rem; }
.au-logo-lg { border-radius: 26px; box-shadow: 0 0 46px rgba(47, 107, 255, .7); }
.au-hero-name { font-size: 3.6rem; font-weight: 800; line-height: 1; letter-spacing: -.03em; color: #fff; }
.au-hero-name b { font-weight: 800; color: var(--au-cyan); }
.au-hero-tag { color: #c9d8ff; font-size: 1.1rem; margin-top: .55rem; }
.au-feats { display: grid; gap: .8rem; margin-bottom: .6rem; }
.au-feat { display: flex; align-items: center; gap: .9rem; font-size: 1.12rem; font-weight: 600; color: #f2f6ff; }
.au-feat-ico { width: 40px; height: 40px; border-radius: 11px; display: grid; place-items: center;
  background: rgba(47, 107, 255, .2); border: 1px solid rgba(110, 160, 255, .45); }
.au-hero-art { width: 100%; max-width: 560px; display: block; margin-top: .4rem; }
.au-note { color: var(--au-muted); font-size: .8rem; margin-top: .9rem; line-height: 1.5; }
.au-auth-title { font-size: 1.35rem; font-weight: 700; color: #fff; margin-bottom: .15rem; }
.au-auth-sub { color: var(--au-muted); font-size: .9rem; margin-bottom: .6rem; }

@media (max-width: 900px) {
  .au-hero-name { font-size: 2.6rem; }
  .au-progress { flex-direction: column; align-items: stretch; }
  .block-container { padding: 1rem; }
}
