import html as _html
import re


def esc(value):
    """HTML-escape text safely for template interpolation."""
    return _html.escape("" if value is None else str(value), quote=True)


def compact(markup):
    """Collapse extra indentation/newlines so Markdown doesn't treat HTML as code blocks."""
    text = "" if markup is None else str(markup)
    text = re.sub(r">\s+<", "><", text)
    return text.strip()


def brand_html():
    """Render the sidebar AI Ustad brand badge."""
    return compact(
        """
        <div class="au-brand">
            <div class="au-brand-icon">🎓</div>
            <div class="au-brand-text">AI <span>Ustad</span></div>
        </div>
        """
    )


def hero_html(subtitle="AI-Powered Learning Platform"):
    """Render the hero card with feature list and artwork in normal mobile flow."""
    return compact(
        f"""
        <div class="au-hero">
            <div class="au-hero-brand">
                <div class="au-hero-logo">🎓</div>
                <div>
                    <h1 class="au-hero-title">AI <span>Ustad</span></h1>
                    <p class="au-hero-sub">{esc(subtitle)}</p>
                </div>
            </div>
            <ul class="au-features">
                <li>📄 AI Document Analysis</li>
                <li>❓ Quiz Generation</li>
                <li>📊 AI Summarization</li>
                <li>🧠 Learning Analytics</li>
            </ul>
            <div class="au-hero-art">
                <svg viewBox="0 0 320 150" width="100%" height="auto" role="img" aria-label="AI Ustad brain and book">
                    <defs>
                        <linearGradient id="auGlow" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.95"/>
                            <stop offset="100%" stop-color="#1d4ed8" stop-opacity="0.6"/>
                        </linearGradient>
                    </defs>
                    <rect x="45" y="96" width="230" height="34" rx="10" fill="url(#auGlow)" opacity="0.35"/>
                    <path d="M55 112 Q160 92 265 112 L265 130 Q160 114 55 130 Z" fill="#93c5fd" opacity="0.85"/>
                    <circle cx="160" cy="54" r="30" fill="#0ea5e9" opacity="0.28"/>
                    <text x="160" y="64" text-anchor="middle" font-size="34">🧠</text>
                </svg>
            </div>
        </div>
        """
    )
