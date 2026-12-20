  @media (max-width: 768px) {
    /* Slim header strip so the toggle does not leave a tall blank band */
    header[data-testid="stHeader"] {
      height: 3.1rem !important;
      min-height: 3.1rem !important;
    }

    [data-testid="stSidebarCollapsedControl"] {
      top: 0.45rem !important;
      left: 0.65rem !important;
      z-index: 50 !important;
    }

    .block-container {
      padding-top: 0.65rem !important;
      padding-left: 0.85rem !important;
      padding-right: 0.85rem !important;
    }

    .st-key-topbar {
      padding-left: 2.55rem !important;
    }

    .st-key-topbar [data-testid="stHorizontalBlock"] {
      gap: 0.35rem !important;
    }

    .st-key-bell_on [data-testid="stPopover"] > button,
    .st-key-bell_off [data-testid="stPopover"] > button,
    .st-key-topbar [data-testid="stPageLink"] > a,
    .st-key-avatar [data-testid="stPopover"] > button {
      min-width: 2.25rem !important;
      width: 2.25rem !important;
      height: 2.25rem !important;
    }

    /* Prevent hero book/brain artwork from overlapping feature text on mobile */
    .au-hero,
    .au-hero * {
      max-width: 100% !important;
      box-sizing: border-box !important;
    }

    .au-hero svg,
    .au-hero img,
    .au-hero canvas {
      position: relative !important;
      inset: auto !important;
      display: block !important;
      width: 100% !important;
      height: auto !important;
      margin-top: 1rem !important;
      z-index: 0 !important;
    }

    .au-hero .au-features,
    .au-hero [class*="feature"] {
      position: relative !important;
      z-index: 2 !important;
    }
  }
