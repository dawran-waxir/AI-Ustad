/* =========================================================
   AI Ustad — Mobile-First Topbar, Brand Header & Hero Fixes
   ========================================================= */

.au-topbar-mobile {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  width: 100%;
}

.au-topbar-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.au-icon-pill {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 38px;
  height: 38px;
  padding: 0 10px;
  border-radius: 11px;
  background: rgba(10, 25, 61, 0.9);
  border: 1px solid rgba(56, 189, 248, 0.28);
  color: #f3f7ff;
  white-space: nowrap;
  flex-shrink: 0;
}

/* Keep notification dot anchored to its own bell button */
.au-icon-pill .au-dot {
  position: absolute;
  top: 7px;
  right: 7px;
  width: 7px;
  height: 7px;
  border-radius: 999px;
  background: #ff4d6d;
  box-shadow: 0 0 8px rgba(255, 77, 109, 0.9);
}

/* Brand block */
.au-hero-brand {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px;
  border-radius: 18px;
  background: linear-gradient(135deg, rgba(13, 36, 94, 0.9), rgba(4, 13, 36, 0.95));
  border: 1px solid rgba(56, 189, 248, 0.28);
}

.au-hero-logo {
  width: 56px;
  height: 56px;
  border-radius: 14px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  background: linear-gradient(135deg, #2563eb, #38bdf8);
  box-shadow: 0 0 22px rgba(37, 99, 235, 0.55);
}

.au-hero-title {
  margin: 0;
  font-size: clamp(1.5rem, 6vw, 2.25rem);
  font-weight: 800;
  line-height: 1.1;
  color: #f3f7ff;
}

.au-hero-title span {
  color: #38bdf8;
}

.au-hero-sub {
  margin: 4px 0 0;
  font-size: 0.9rem;
  line-height: 1.35;
  color: #9fb3d9;
}

@media (max-width: 768px) {
  /* Give Streamlit's collapsed sidebar button breathing room */
  .block-container {
    padding-top: 3.75rem !important;
    padding-left: 0.9rem !important;
    padding-right: 0.9rem !important;
  }

  /* Prevent horizontal-column wrapping that turns icon rows into vertical stacks */
  [data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important;
    gap: 8px !important;
    align-items: center !important;
  }

  /* Allow multi-card grids (like feature cards) to stack cleanly when marked */
  [data-testid="stHorizontalBlock"].au-stack-mobile {
    flex-wrap: wrap !important;
  }
  [data-testid="stHorizontalBlock"].au-stack-mobile > [data-testid="stColumn"] {
    flex: 1 1 100% !important;
    width: 100% !important;
  }

  /* Keep Streamlit select/popover triggers inside action pills compact */
  .au-topbar-actions [data-testid="stPopover"] > button,
  .au-topbar-actions .stButton > button {
    min-width: 38px !important;
    width: 38px !important;
    height: 38px !important;
    padding: 0 !important;
    border-radius: 11px !important;
  }

  /* Compact search input */
  .stTextInput > div > div > input {
    height: 40px !important;
    font-size: 14px !important;
  }

  /* Hero card polish on phones */
  .au-hero-brand {
    padding: 14px;
    gap: 12px;
    border-radius: 16px;
  }

  .au-hero-logo {
    width: 48px;
    height: 48px;
    border-radius: 12px;
  }

  .au-hero-sub {
    font-size: 0.82rem;
  }
}
