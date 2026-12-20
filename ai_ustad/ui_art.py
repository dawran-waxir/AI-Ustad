
"""Pure-Python HTML/SVG builders for the AI Ustad premium interface.

No Streamlit imports. All SVG images are embedded as base64 data URIs
to keep rendering consistent across Streamlit Markdown containers.
"""

import base64
import html as _html
import math
import re
from functools import lru_cache


# ============================================================
# HELPERS
# ============================================================

def esc(value):
    """Safely escape text before inserting it into HTML."""
    return _html.escape(str(value), quote=True)


def compact(markup):
    """Remove unnecessary whitespace from generated HTML."""
    return re.sub(r">\s+<", "><", re.sub(r"\s*\n\s*", " ", markup)).strip()


def _uri(svg):
    """Convert SVG markup into a base64 data URI."""
    encoded = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


# ============================================================
# PREMIUM ICON SYSTEM
# ============================================================

_ICONS = {
    "upload": """
        <path d="M12 16V4"/>
        <path d="m7 9 5-5 5 5"/>
        <path d="M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3"/>
    """,

    "doc": """
        <path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/>
        <path d="M14 3v5h5"/>
        <path d="M9 13h6M9 17h6"/>
    """,

    "quiz": """
        <circle cx="12" cy="12" r="9"/>
        <path d="M9.5 9a2.6 2.6 0 1 1 4.2 2c-1 .7-1.7 1.1-1.7 2.5"/>
        <circle cx="12" cy="17" r=".8" fill="currentColor"/>
    """,

    "summary": """
        <path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/>
        <path d="M14 3v5h5"/>
        <path d="M9 13h6M9 17h4"/>
        <path d="m17 12 .7 1.5 1.5.7-1.5.7L17 16.4l-.7-1.5-1.5-.7 1.5-.7z"/>
    """,

    "chart": """
        <path d="M4 19V5"/>
        <path d="M4 19h17"/>
        <rect x="7" y="11" width="3" height="6" rx="1"/>
        <rect x="13" y="7" width="3" height="10" rx="1"/>
        <rect x="19" y="3" width="2" height="14" rx="1"/>
    """,

    "atom": """
        <circle cx="12" cy="12" r="1.8"/>
        <ellipse cx="12" cy="12" rx="9" ry="3.8"/>
        <ellipse cx="12" cy="12" rx="9" ry="3.8" transform="rotate(60 12 12)"/>
        <ellipse cx="12" cy="12" rx="9" ry="3.8" transform="rotate(120 12 12)"/>
    """,

    "check": """
        <path d="m5 12.5 4.5 4.5L19 7.5"/>
    """,

    "search": """
        <circle cx="11" cy="11" r="6.5"/>
        <path d="m16 16 4.5 4.5"/>
    """,
}


@lru_cache(maxsize=128)
def icon_uri(name, color="#ffffff", stroke=1.8):
    """Return a cached SVG icon data URI."""
    if name not in _ICONS:
        raise ValueError(f"Unknown AI Ustad icon: {name}")

    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg"
         viewBox="0 0 24 24"
         fill="none"
         stroke="{color}"
         stroke-width="{stroke}"
         stroke-linecap="round"
         stroke-linejoin="round"
         color="{color}">
        {_ICONS[name]}
    </svg>
    """

    return _uri(svg)


def icon_img(name, size=22, color="#ffffff"):
    """Return an HTML image element for an icon."""
    return (
        f'<img src="{icon_uri(name, color)}" '
        f'width="{size}" height="{size}" '
        'alt="" aria-hidden="true" '
        'style="display:block;flex-shrink:0;">'
    )


# ============================================================
# AI USTAD BRAND LOGO
# ============================================================

@lru_cache(maxsize=1)
def logo_uri():
    svg = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96">

      <defs>
        <linearGradient id="logo-bg" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stop-color="#57a4ff"/>
          <stop offset="1" stop-color="#2859db"/>
        </linearGradient>

        <linearGradient id="logo-book" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stop-color="#ffffff"/>
          <stop offset="1" stop-color="#bcd8ff"/>
        </linearGradient>
      </defs>

      <rect x="3" y="3" width="90" height="90"
            rx="25" fill="#111827"/>

      <rect x="5" y="5" width="86" height="86"
            rx="23" fill="url(#logo-bg)"/>

      <rect x="5" y="5" width="86" height="86"
            rx="23" fill="none"
            stroke="#a9ccff" stroke-opacity=".5"/>

      <path d="M48 17 77 31 48 45 19 31Z"
            fill="#ffffff"/>

      <path d="M30 39v10c0 7 36 7 36 0V39L48 48Z"
            fill="#d7e9ff"/>

      <path d="M74 34v14"
            stroke="#ffffff" stroke-width="3"
            stroke-linecap="round"/>

      <circle cx="74" cy="52" r="3" fill="#ffffff"/>

      <path d="M23 66c9-5 17-5 25 1
               8-6 16-6 25-1v14
               c-9-5-17-5-25 1
               -8-6-16-6-25-1Z"
            fill="url(#logo-book)"/>

      <path d="M48 67v14"
            stroke="#4788ff" stroke-width="1.8"/>

    </svg>
    """

    return _uri(svg)


def logo_img(size=44, cls="au-logo"):
    return (
        f'<img class="{esc(cls)}" src="{logo_uri()}" '
        f'width="{size}" height="{size}" '
        'alt="AI Ustad logo">'
    )


# ============================================================
# HERO ILLUSTRATION
# ============================================================

@lru_cache(maxsize=1)
def hero_art_uri():
    svg = """
    <svg xmlns="http://www.w3.org/2000/svg"
         viewBox="0 0 560 340">

      <defs>
        <radialGradient id="hero-glow">
          <stop offset="0" stop-color="#398fff" stop-opacity=".45"/>
          <stop offset="1" stop-color="#398fff" stop-opacity="0"/>
        </radialGradient>

        <linearGradient id="hero-book" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stop-color="#ffffff"/>
          <stop offset="1" stop-color="#8ebcff"/>
        </linearGradient>

        <linearGradient id="hero-blue" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stop-color="#63caff"/>
          <stop offset="1" stop-color="#3267ef"/>
        </linearGradient>

        <filter id="hero-blur">
          <feGaussianBlur stdDeviation="12"/>
        </filter>
      </defs>

      <ellipse cx="280" cy="175" rx="250" ry="140"
               fill="url(#hero-glow)"/>

      <ellipse cx="280" cy="290" rx="170" ry="20"
               fill="#286aff" opacity=".25"
               filter="url(#hero-blur)"/>

      <!-- Floating educational symbols -->

      <g fill="none" stroke="#65caff"
         stroke-width="2" opacity=".8">

        <circle cx="95" cy="115" r="20"/>
        <path d="M95 104v22M84 115h22"/>

        <rect x="440" y="100" width="48" height="48" rx="12"/>
        <path d="m453 124 8 8 15-17"/>

        <circle cx="455" cy="225" r="13"/>
        <path d="M455 217v16M447 225h16"/>

        <path d="M105 230h42m-21-21v42"/>

      </g>

      <!-- Book pages -->

      <path d="M280 185
               C225 165 150 170 75 205
               L90 285
               C160 253 225 252 280 275Z"
            fill="url(#hero-book)"/>

      <path d="M280 185
               C335 165 410 170 485 205
               L470 285
               C400 253 335 252 280 275Z"
            fill="#d6e6ff"/>

      <path d="M280 185v90"
            stroke="#6799ed" stroke-width="2"/>

      <g fill="none" stroke="#7399db"
         stroke-width="2" stroke-linecap="round">

        <path d="M110 216c48-15 100-15 145 0"/>
        <path d="M115 233c45-13 95-13 140 1"/>
        <path d="M120 250c40-10 85-10 130 2"/>

        <path d="M450 216c-48-15-100-15-145 0"/>
        <path d="M445 233c-45-13-95-13-140 1"/>
        <path d="M440 250c-40-10-85-10-130 2"/>

      </g>

      <!-- AI brain symbol -->

      <circle cx="280" cy="100" r="64"
              fill="#347bff" opacity=".12"/>

      <circle cx="280" cy="100" r="43"
              fill="#111d32"
              stroke="#65caff" stroke-width="2"/>

      <g fill="none" stroke="url(#hero-blue)"
         stroke-width="3" stroke-linecap="round">

        <path d="M280 72v56"/>
        <path d="M256 86h15m18 0h15"/>
        <path d="M255 110h15m20 0h15"/>
        <path d="M264 75l-8 11 8 11"/>
        <path d="M296 75l8 11-8 11"/>
        <path d="M264 106l-8 10 8 10"/>
        <path d="M296 106l8 10-8 10"/>

      </g>

      <g fill="#8bdcff">
        <circle cx="230" cy="65" r="3"/>
        <circle cx="330" cy="65" r="3"/>
        <circle cx="350" cy="145" r="3"/>
        <circle cx="210" cy="145" r="3"/>
      </g>

    </svg>
    """

    return _uri(svg)


def hero_art_img(cls="au-hero-art"):
    return (
        f'<img class="{esc(cls)}" '
        f'src="{hero_art_uri()}" '
        'alt="AI-powered learning illustration">'
    )


# ============================================================
# LEARNING PROGRESS RING
# ============================================================

def ring_uri(percent, label="Avg score"):
    """Generate a circular learning progress indicator."""

    circumference = 2 * math.pi * 50

    pct = (
        0 if percent is None
        else max(0, min(100, float(percent)))
    )

    dash = circumference * pct / 100

    display_text = (
        "—" if percent is None
        else f"{pct:.0f}%"
    )

    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg"
         viewBox="0 0 130 130">

      <defs>
        <linearGradient id="ring-gradient"
                        x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stop-color="#54c8ff"/>
          <stop offset="1" stop-color="#4788ff"/>
        </linearGradient>
      </defs>

      <circle cx="65" cy="65" r="50"
              fill="none"
              stroke="#293548"
              stroke-width="11"/>

      <circle cx="65" cy="65" r="50"
              fill="none"
              stroke="url(#ring-gradient)"
              stroke-width="11"
              stroke-linecap="round"
              stroke-dasharray="{dash:.2f} {circumference:.2f}"
              transform="rotate(-90 65 65)"/>

      <text x="65" y="68"
            text-anchor="middle"
            font-family="Inter,Arial,sans-serif"
            font-size="25"
            font-weight="700"
            fill="#ffffff">
        {display_text}
      </text>

      <text x="65" y="86"
            text-anchor="middle"
            font-family="Inter,Arial,sans-serif"
            font-size="11"
            fill="#9aaac0">
        {esc(label)}
      </text>

    </svg>
    """

    return _uri(svg)


# ============================================================
# DASHBOARD HTML COMPONENTS
# ============================================================

def welcome_html(username):
    return compact(f"""
    <div class="au-welcome">
        <h1>
            Welcome back,
            <span>{esc(username)}</span>
            <i>👋</i>
        </h1>
        <p>Your learning journey continues. What will you explore today?</p>
    </div>
    """)


def card_head_html(icon, tone, title, subtitle):
    return compact(f"""
    <div class="au-card-head">
        <div class="au-ico-box {esc(tone)}">
            {icon_img(icon, 22, "#78baff")}
        </div>

        <div>
            <div class="au-card-title">{esc(title)}</div>
            <div class="au-card-sub">{esc(subtitle)}</div>
        </div>
    </div>
    """)


def panel_title_html(text):
    return compact(f"""
    <div class="au-panel-title">{esc(text)}</div>
    """)


def activity_row_html(kind, title, detail):
    if kind == "document":
        badge = """
        <div class="au-file pdf">
            PDF
        </div>
        """
    else:
        badge = f"""
        <div class="au-file quiz">
            {icon_img("check", 17, "#78baff")}
        </div>
        """

    return compact(f"""
    <div class="au-act">
        {badge}

        <div class="au-act-text">
            <div class="t">{esc(title)}</div>
            <div class="s">{esc(detail)}</div>
        </div>
    </div>
    """)


def empty_html(text):
    return compact(f"""
    <div class="au-empty">
        {esc(text)}
    </div>
    """)


# ============================================================
# WEEKLY PROGRESS CHART
# ============================================================

def progress_html(overall, bars):
    columns = []

    for label, value in bars:

        if value is None:
            height = 6
            css_class = "b off"
            tooltip = "No quiz"
        else:
            safe_value = max(0, min(100, float(value)))
            height = max(8, safe_value)
            css_class = "b"
            tooltip = f"{safe_value:.0f}%"

        columns.append(
            f'<div class="au-bar">'
            f'<div class="{css_class}" '
            f'style="height:{height:.0f}%" '
            f'title="{esc(tooltip)}"></div>'
            f'<span>{esc(label)}</span>'
            f'</div>'
        )

    return compact(f"""
    <div class="au-progress">

        <img class="au-ring"
             src="{ring_uri(overall)}"
             alt="Average quiz score">

        <div class="au-bars">
            {''.join(columns)}
        </div>

    </div>
    """)


# ============================================================
# SIDEBAR BRAND
# ============================================================

def brand_html():
    return compact(f"""
    <div class="au-brand">
        {logo_img(40, "au-logo-sm")}
        <span>AI Ustad</span>
    </div>
    """)


# ============================================================
# LANDING PAGE FEATURES
# ============================================================

FEATURES = [
    ("doc", "AI Document Analysis"),
    ("quiz", "Smart Quiz Generation"),
    ("chart", "AI-Powered Summaries"),
    ("atom", "Learning Analytics"),
]


def hero_html():
    rows = "".join(
        f"""
        <div class="au-feat">
            <div class="au-feat-ico">
                {icon_img(icon, 20, "#78baff")}
            </div>
            <span>{esc(label)}</span>
        </div>
        """
        for icon, label in FEATURES
    )

    return compact(f"""
    <div class="au-hero">

        <div class="au-hero-brand">

            {logo_img(96, "au-logo-lg")}

            <div>
                <div class="au-hero-name">
                    AI <b>Ustad</b>
                </div>

                <div class="au-hero-tag">
                    Your Intelligent Learning Companion
                </div>
            </div>

        </div>

        <div class="au-feats">
            {rows}
        </div>

        {hero_art_img()}

    </div>
    """)
