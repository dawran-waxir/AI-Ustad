"""Pure-Python HTML/SVG builders for the AI Ustad look. No Streamlit imports.

Every SVG is delivered as a base64 <img> data-URI so it renders the same everywhere
(markdown sanitisers cannot strip it)."""
import base64
import html as _html
import math
import re
from functools import lru_cache


def esc(value):
    return _html.escape(str(value), quote=True)


def compact(markup):
    """Collapse indentation/newlines so Markdown never treats indented HTML as a code block."""
    return re.sub(r">\s+<", "><", re.sub(r"\s*\n\s*", " ", markup)).strip()


def _uri(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


# ---------------------------------------------------------------- icons
_ICONS = {
    "upload": '<path d="M7 18a4 4 0 0 1-.6-7.96A6 6 0 0 1 18 9.5a4.5 4.5 0 0 1-.5 8.5H7z"/><path d="M12 18v-6M9.5 14.5 12 12l2.5 2.5"/>',
    "doc": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
    "quiz": '<circle cx="12" cy="12" r="9"/><path d="M9.6 9.4a2.5 2.5 0 1 1 3.6 2.2c-.8.4-1.2 1-1.2 1.8"/><circle cx="12" cy="17.2" r=".7" fill="currentColor"/>',
    "summary": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="m10 12.5.7 1.6 1.6.7-1.6.7-.7 1.6-.7-1.6-1.6-.7 1.6-.7z"/>',
    "chart": '<path d="M5 20V11M12 20V4M19 20v-6"/>',
    "atom": '<circle cx="12" cy="12" r="1.8"/><ellipse cx="12" cy="12" rx="9" ry="3.8"/><ellipse cx="12" cy="12" rx="9" ry="3.8" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="9" ry="3.8" transform="rotate(120 12 12)"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/>',
}


@lru_cache(maxsize=None)
def icon_uri(name, color="#ffffff", stroke=1.8):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" '
           f'stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round" color="{color}">{_ICONS[name]}</svg>')
    return _uri(svg)


def icon_img(name, size=22, color="#ffffff"):
    return f'<img src="{icon_uri(name, color)}" width="{size}" height="{size}" alt="">'


# ---------------------------------------------------------------- logo
@lru_cache(maxsize=None)
def logo_uri():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4a8dff"/><stop offset="1" stop-color="#1b3fe0"/></linearGradient>
<linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".38"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
<rect x="4" y="4" width="88" height="88" rx="25" fill="url(#g)"/>
<rect x="4" y="4" width="88" height="46" rx="25" fill="url(#s)"/>
<rect x="4.7" y="4.7" width="86.6" height="86.6" rx="24.3" fill="none" stroke="#a9c8ff" stroke-opacity=".65" stroke-width="1.4"/>
<path d="M48 19 76 32 48 45 20 32Z" fill="#fff"/>
<path d="M33 41v10c0 6 30 6 30 0V41L48 48Z" fill="#d6e6ff"/>
<path d="M74 34v15" stroke="#fff" stroke-width="3" stroke-linecap="round"/><circle cx="74" cy="52" r="3.2" fill="#fff"/>
<path d="M25 66c8-4 16-4 23 1 7-5 15-5 23-1v13c-8-4-16-4-23 1-7-5-15-5-23-1z" fill="#fff" fill-opacity=".94"/>
<path d="M48 67v13" stroke="#8fb4ff" stroke-width="1.6"/></svg>"""
    return _uri(svg)


def logo_img(size=44, cls="au-logo"):
    return f'<img class="{cls}" src="{logo_uri()}" width="{size}" height="{size}" alt="AI Ustad">'


# ---------------------------------------------------------------- hero illustration
@lru_cache(maxsize=None)
def hero_art_uri():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 340">
<defs>
<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#46b0ff" stop-opacity=".8"/><stop offset=".55" stop-color="#2058ff" stop-opacity=".28"/><stop offset="1" stop-color="#2058ff" stop-opacity="0"/></radialGradient>
<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#8fdcff" stop-opacity=".6"/><stop offset="1" stop-color="#8fdcff" stop-opacity="0"/></linearGradient>
<linearGradient id="pg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f4f9ff"/><stop offset="1" stop-color="#86b2ff"/></linearGradient>
<linearGradient id="br" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7fe0ff" stop-opacity=".6"/><stop offset="1" stop-color="#2f63ff" stop-opacity=".38"/></linearGradient>
<filter id="bl" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="7"/></filter>
<path id="left" d="M258 52C236 34 196 42 188 70 168 74 158 100 173 116 165 136 187 156 210 150 224 164 248 162 258 150Z"/>
<path id="page" d="M278 236C215 214 130 216 60 244L73 294C140 266 215 266 278 290Z"/>
</defs>
<ellipse cx="280" cy="190" rx="272" ry="150" fill="url(#glow)"/>
<polygon points="222,258 338,258 380,86 180,86" fill="url(#beam)"/>
<g transform="translate(20,6)">
<g filter="url(#bl)" opacity=".9"><use href="#left" fill="#5fd0ff"/><use href="#left" fill="#5fd0ff" transform="translate(520 0) scale(-1 1)"/></g>
<use href="#left" fill="url(#br)" stroke="#a6ecff" stroke-width="2.6" stroke-linejoin="round"/>
<use href="#left" fill="url(#br)" stroke="#a6ecff" stroke-width="2.6" stroke-linejoin="round" transform="translate(520 0) scale(-1 1)"/>
<g fill="none" stroke="#d3f6ff" stroke-width="2" stroke-linecap="round" opacity=".9">
<path d="M214 78c10-9 26-3 24 11-2 11-16 10-14 22"/><path d="M196 104c9-2 14 4 13 11"/><path d="M236 124c-4 10 4 20 14 16"/><path d="M226 56c8 4 14 2 20-5"/>
<g transform="translate(520 0) scale(-1 1)"><path d="M214 78c10-9 26-3 24 11-2 11-16 10-14 22"/><path d="M196 104c9-2 14 4 13 11"/><path d="M236 124c-4 10 4 20 14 16"/><path d="M226 56c8 4 14 2 20-5"/></g>
</g>
<g fill="#eafcff"><circle cx="214" cy="78" r="3.2"/><circle cx="238" cy="89" r="3"/><circle cx="196" cy="104" r="3"/><circle cx="250" cy="140" r="3"/><circle cx="306" cy="78" r="3.2"/><circle cx="282" cy="89" r="3"/><circle cx="324" cy="104" r="3"/><circle cx="270" cy="140" r="3"/></g>
<path d="M258 150v14M262 150v14" stroke="#a6ecff" stroke-width="3" stroke-linecap="round"/>
</g>
<ellipse cx="280" cy="300" rx="230" ry="20" fill="#0a2fb8" opacity=".55" filter="url(#bl)"/>
<path d="M73 294C140 266 215 266 278 290v11C215 280 140 282 76 308Z" fill="#4f7df0"/>
<path d="M73 294C140 266 215 266 278 290v11C215 280 140 282 76 308Z" fill="#4f7df0" transform="translate(560 0) scale(-1 1)"/>
<use href="#page" fill="url(#pg)"/>
<use href="#page" fill="url(#pg)" transform="translate(560 0) scale(-1 1)"/>
<g fill="none" stroke="#5f8df0" stroke-opacity=".55" stroke-width="2" stroke-linecap="round">
<path d="M92 252c52-17 110-17 168 2M96 266c50-15 106-15 160 3M100 280c48-12 100-12 152 4"/>
<g transform="translate(560 0) scale(-1 1)"><path d="M92 252c52-17 110-17 168 2M96 266c50-15 106-15 160 3M100 280c48-12 100-12 152 4"/></g>
</g>
<path d="M280 236v54" stroke="#6b97f2" stroke-width="2"/>
<g fill="#8fdcff"><circle cx="64" cy="170" r="3"/><circle cx="496" cy="150" r="3.5"/><circle cx="110" cy="120" r="2"/><circle cx="452" cy="92" r="2.4"/><circle cx="520" cy="230" r="2"/></g>
<g fill="none" stroke="#5aa4ff" stroke-width="2" opacity=".75"><rect x="30" y="200" width="68" height="44" rx="8" transform="rotate(-12 64 222)"/><rect x="462" y="196" width="60" height="40" rx="8" transform="rotate(10 492 216)"/></g>
</svg>"""
    return _uri(svg)


def hero_art_img(cls="au-hero-art"):
    return f'<img class="{cls}" src="{hero_art_uri()}" alt="">'


# ---------------------------------------------------------------- progress ring
def ring_uri(percent, label="Avg score"):
    circumference = 2 * math.pi * 50
    pct = 0 if percent is None else max(0, min(100, percent))
    dash = circumference * pct / 100
    text = "—" if percent is None else f"{pct:.0f}%"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 130 130">
<defs><linearGradient id="rg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1fb4ff"/><stop offset="1" stop-color="#2f6bff"/></linearGradient>
<filter id="gl" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3"/></filter></defs>
<circle cx="65" cy="65" r="50" fill="none" stroke="#7aa0ff" stroke-opacity=".18" stroke-width="12"/>
<circle cx="65" cy="65" r="50" fill="none" stroke="#2aa8ff" stroke-width="12" stroke-linecap="round" stroke-dasharray="{dash:.2f} {circumference:.2f}" transform="rotate(-90 65 65)" filter="url(#gl)" opacity=".7"/>
<circle cx="65" cy="65" r="50" fill="none" stroke="url(#rg)" stroke-width="12" stroke-linecap="round" stroke-dasharray="{dash:.2f} {circumference:.2f}" transform="rotate(-90 65 65)"/>
<text x="65" y="68" text-anchor="middle" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="26" font-weight="700" fill="#ffffff">{text}</text>
<text x="65" y="86" text-anchor="middle" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="11" fill="#9fb4ea">{esc(label)}</text></svg>"""
    return _uri(svg)


# ---------------------------------------------------------------- HTML blocks
def welcome_html(username):
    return compact(f"""<div class="au-welcome"><h1>Welcome back, <span>{esc(username)}</span> <i>👋</i></h1>
<p>What do you want to learn today?</p></div>""")


def card_head_html(icon, tone, title, subtitle):
    return compact(f"""<div class="au-card-head"><div class="au-ico-box {tone}">{icon_img(icon, 22)}</div>
<div><div class="au-card-title">{esc(title)}</div><div class="au-card-sub">{esc(subtitle)}</div></div></div>""")


def panel_title_html(text):
    return f'<div class="au-panel-title">{esc(text)}</div>'


def activity_row_html(kind, title, detail):
    if kind == "document":
        badge = '<div class="au-file pdf">PDF</div>'
    else:
        badge = f'<div class="au-file quiz">{icon_img("check", 16, "#7fb0ff")}</div>'
    return compact(f"""<div class="au-act">{badge}<div class="au-act-text"><div class="t">{esc(title)}</div>
<div class="s">{esc(detail)}</div></div></div>""")


def empty_html(text):
    return f'<div class="au-empty">{esc(text)}</div>'


def progress_html(overall, bars):
    cols = []
    for label, value in bars:
        height = 6 if value is None else max(8, min(100, value))
        cls = "b off" if value is None else "b"
        tip = "No quiz" if value is None else f"{value:.0f}%"
        cols.append(f'<div class="au-bar"><div class="{cls}" style="height:{height:.0f}%" title="{tip}"></div><span>{esc(label)}</span></div>')
    return compact(f"""<div class="au-progress"><img class="au-ring" src="{ring_uri(overall)}" alt="Average quiz score">
<div class="au-bars">{''.join(cols)}</div></div>""")


def brand_html():
    return compact(f"""<div class="au-brand">{logo_img(38, "au-logo-sm")}<span>AI Ustad</span></div>""")


FEATURES = [
    ("doc", "AI Document Analysis"),
    ("quiz", "Quiz Generation"),
    ("chart", "AI Summarization"),
    ("atom", "Learning Analytics"),
]


def hero_html():
    rows = "".join(
        f'<div class="au-feat"><div class="au-feat-ico">{icon_img(icon, 20, "#6fb0ff")}</div><span>{esc(label)}</span></div>'
        for icon, label in FEATURES)
    return compact(f"""<div class="au-hero">
<div class="au-hero-brand">{logo_img(96, "au-logo-lg")}<div><div class="au-hero-name">AI <b>Ustad</b></div>
<div class="au-hero-tag">AI-Powered Learning Platform</div></div></div>
<div class="au-feats">{rows}</div>{hero_art_img()}</div>""")
