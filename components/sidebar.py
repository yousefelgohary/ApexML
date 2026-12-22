"""
components/sidebar.py
Professional, responsive, collapsible icon-rail sidebar with unified Light/Dark theming.
- Collapsing/expanding is 100% client-side (zero Python rerun, smooth 60fps transition).
- When collapsed, switches cleanly to a sleek Icon Rail where every page icon stays visible,
  centered, and clickable, with crisp right-side hover tooltips that never occlude other icons.
- Fully responsive across Desktop, Tablet, and Mobile (compact 58px left icon rail with safe
  content offset + slide-over overlay drawer with dimmed backdrop on mobile).
- Uses on_click callbacks for single-pass navigation (eliminates double st.rerun()).
"""

from html import escape
from pathlib import Path
import streamlit as st
from utils.ui_helpers import get_image_base64, get_svg_icon_css

ASSETS_DIR = Path(__file__).parent.parent / "assets"
LOGO_PATH = str(ASSETS_DIR / "ApexML_Logo.png")
MARK_SVG_LIGHT = str(ASSETS_DIR / "apexml_mark.svg")
MARK_SVG_DARK = str(ASSETS_DIR / "apexml_mark_dark.svg")
HERO_SVG_LIGHT = str(ASSETS_DIR / "apexml_hero.svg")
HERO_SVG_DARK = str(ASSETS_DIR / "apexml_hero_dark.svg")

# Navigation: (slug, material_icon, short_label, tooltip, page_key)
NAV_ITEMS = [
    ("home",       ":material/home:",              "Home",                "Home",                          "Home"),
    ("overview",   ":material/folder_open:",       "Dataset Overview",    "Dataset Overview & Validation", "Dataset Overview & Validation"),
    ("preprocess", ":material/cleaning_services:", "Smart Preprocessing", "Smart Preprocessing",           "Smart Preprocessing & Cleaning"),
    ("eda",        ":material/insights:",          "Feature Eng. & EDA",  "Feature Engineering & EDA",     "Feature Engineering & EDA"),
    ("studio",     ":material/model_training:",    "ML Studio",           "Machine Learning Studio",       "Machine Learning Studio"),
    ("evaluation", ":material/leaderboard:",       "Evaluation",          "Evaluation & Leaderboard",      "Model Evaluation & Leaderboard"),
    ("inference",  ":material/bolt:",              "Inference",           "Inference / Prediction",        "Inference / Prediction"),
]

# Retained as fallback export for any caller referencing DARK_LOGO_SVG
DARK_LOGO_SVG = Path(HERO_SVG_DARK).read_text(encoding="utf-8") if Path(HERO_SVG_DARK).exists() else ""


# ─── Callbacks (single-pass state updates — zero extra st.rerun) ──────────────

def _select_page(page_key: str) -> None:
    st.session_state["current_page"] = page_key


def _toggle_theme() -> None:
    current = st.session_state.get("theme", "Light")
    st.session_state["theme"] = "Dark" if current == "Light" else "Light"


# ─── Unified Stylesheet Builder ───────────────────────────────────────────────

# Cross-version sidebar state selectors:
# - Streamlit <= 1.68 uses aria-expanded="true" / "false"
# - Streamlit >= 1.69 uses data-collapsed="false" / "true" (and omits aria-expanded)
_SB_OPEN = 'section[data-testid="stSidebar"]:not([aria-expanded="false"]):not([data-collapsed="true"])'
_SB_CLOSED = 'section[data-testid="stSidebar"]:is([aria-expanded="false"], [data-collapsed="true"])'


def _build_rail_tooltip_css(is_dark: bool) -> str:
    """
    Generate crisp right-side hover tooltips ONLY when the sidebar is collapsed
    into the icon rail (aria-expanded='false' or data-collapsed='true'). Uses
    pointer-events:none so tooltips never block clicks, never stick open, and
    never overlap neighboring icons.
    """
    theme_tip = "Switch to Light Mode" if is_dark else "Switch to Dark Mode"
    rules = []
    for slug, _icon, _label, tooltip, _page_key in NAV_ITEMS:
        safe_tip = tooltip.replace('"', '\\"')
        rules.append(
            f'{_SB_CLOSED} .st-key-nav_{slug} button::after {{ content: "{safe_tip}"; }}'
        )
    rules.append(
        f'{_SB_CLOSED} .st-key-sb_brand_home button::after {{ content: "ApexML — Home"; }}'
    )
    rules.append(
        f'{_SB_CLOSED} .st-key-sb_theme_toggle button::after {{ content: "{theme_tip}"; }}'
    )
    rules.append(
        f'{_SB_CLOSED} [data-testid="stSidebarCollapseButton"] button::after {{ content: "Expand sidebar"; }}'
    )
    rules.append(
        '.stApp:has(section[data-testid="stSidebar"][data-collapsed="true"]) [data-testid="stExpandSidebarButton"]::after { content: "Expand sidebar"; }'
    )
    return "\n".join(rules)


def _build_styles(is_dark: bool) -> str:
    mark_path = MARK_SVG_DARK if is_dark else MARK_SVG_LIGHT
    mark_b64 = get_image_base64(mark_path)
    return _build_styles_cached(is_dark, mark_b64, get_svg_icon_css())


@st.cache_data(show_spinner=False)
def _build_styles_cached(is_dark: bool, mark_b64: str, icon_css: str) -> str:
    rail_tooltips = _build_rail_tooltip_css(is_dark)
    mark_data_uri = f"data:image/svg+xml;base64,{mark_b64}" if mark_b64 else ""

    if is_dark:
        theme_vars = """
        :root {
            color-scheme: dark;
            --apex-bg: #0B1120;
            --apex-surface: #151F32;
            --apex-surface-elevated: #1E293B;
            --apex-sidebar-bg: #0F172A;
            --apex-sidebar-border: rgba(148, 163, 184, 0.16);
            --apex-text: #F1F5F9;
            --apex-text-muted: #94A3B8;
            --apex-text-subtle: #64748B;
            --apex-accent: #10B981;
            --apex-accent-strong: #34D399;
            --apex-accent-soft: rgba(16, 185, 129, 0.16);
            --apex-accent-border: rgba(16, 185, 129, 0.38);
            --apex-hover-bg: rgba(255, 255, 255, 0.055);
            --apex-card-border: rgba(148, 163, 184, 0.18);
            --apex-divider: rgba(148, 163, 184, 0.15);
            --apex-shadow: 0 4px 18px rgba(0, 0, 0, 0.34);
            --apex-peak-color: #F8FAFC;
            --apex-tooltip-bg: #1E293B;
            --apex-tooltip-text: #F8FAFC;
            --apex-tooltip-border: rgba(148, 163, 184, 0.28);
            --apex-chip-bg: rgba(148, 163, 184, 0.12);
            --apex-chip-border: rgba(148, 163, 184, 0.24);
            --apex-chip-text: #E2E8F0;
        }
        """
        dark_overrides = """
        /* ════ DARK MODE SURFACES & BASE TYPOGRAPHY ════ */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        section.main,
        header[data-testid="stHeader"] {
            background-color: var(--apex-bg) !important;
            color: var(--apex-text) !important;
        }

        [data-testid="stMain"] h1,
        [data-testid="stMain"] h2,
        [data-testid="stMain"] h3,
        [data-testid="stMain"] h4,
        [data-testid="stMain"] p,
        [data-testid="stMain"] li,
        [data-testid="stMain"] label,
        [data-testid="stMain"] .stMarkdown,
        [data-testid="stMain"] .stHtml {
            color: var(--apex-text) !important;
        }

        /* Preserve intentional semantic & muted text hierarchy over base p rule */
        [data-testid="stMain"] p.apex-slogan,
        [data-testid="stMain"] .apex-slogan,
        .sb-slogan {
            color: var(--apex-accent-strong) !important;
        }
        [data-testid="stMain"] p.apex-hero-subtitle,
        [data-testid="stMain"] .apex-hero-subtitle,
        [data-testid="stMain"] .apex-page-subtitle,
        [data-testid="stMain"] [data-testid="stCaptionContainer"],
        [data-testid="stMain"] [data-testid="stCaptionContainer"] p,
        [data-testid="stMain"] .stCaption,
        [data-testid="stMain"] .stCaption p,
        [data-testid="stMain"] small {
            color: var(--apex-text-muted) !important;
        }
        [data-testid="stMain"] a {
            color: var(--apex-accent-strong) !important;
        }
        [data-testid="stMain"] blockquote {
            border-left: 3px solid var(--apex-accent) !important;
            background: rgba(148, 163, 184, 0.08) !important;
            padding: 8px 14px !important;
            border-radius: 0 8px 8px 0 !important;
        }
        [data-testid="stMain"] blockquote p {
            color: var(--apex-text-muted) !important;
        }
        [data-testid="stMain"] table {
            border-color: var(--apex-card-border) !important;
        }
        [data-testid="stMain"] table th {
            background-color: var(--apex-surface-elevated) !important;
            color: var(--apex-text) !important;
            border-color: var(--apex-card-border) !important;
        }
        [data-testid="stMain"] table td {
            background-color: var(--apex-surface) !important;
            color: var(--apex-text) !important;
            border-color: var(--apex-divider) !important;
        }

        hr {
            border-color: var(--apex-divider) !important;
        }

        /* ════ METRIC CARDS & CUSTOM CARDS IN DARK MODE ════ */
        div[data-testid="stMetric"],
        div[data-testid="metric-container"],
        div[style*="background: white"],
        .apex-card {
            background-color: var(--apex-surface) !important;
            border-color: var(--apex-card-border) !important;
            color: var(--apex-text) !important;
        }
        [data-testid="stMain"] div[data-testid="stMetricLabel"],
        [data-testid="stMain"] div[data-testid="stMetricLabel"] p,
        [data-testid="stMain"] div[data-testid="stMetricLabel"] span {
            color: var(--apex-text-muted) !important;
        }
        [data-testid="stMain"] div[data-testid="stMetricLabel"] [data-testid="stIconMaterial"],
        [data-testid="stMain"] div[data-testid="stMetricLabel"] span[role="img"][aria-label$=" icon"] {
            color: var(--apex-accent-strong) !important;
        }
        [data-testid="stMain"] div[data-testid="stMetricValue"],
        [data-testid="stMain"] div[data-testid="stMetricValue"] div {
            color: #F8FAFC !important;
        }
        .apex-module-card:hover {
            border-color: rgba(16, 185, 129, 0.45) !important;
            box-shadow: 0 8px 26px rgba(16, 185, 129, 0.16) !important;
        }

        /* ════ MAIN AREA BUTTONS & SEGMENTED CONTROLS IN DARK MODE ════ */
        [data-testid="stMain"] .stButton > button p,
        [data-testid="stMain"] .stButton > button span,
        [data-testid="stMain"] .stButton > button [data-testid="stIconMaterial"],
        [data-testid="stMain"] .stDownloadButton > button p,
        [data-testid="stMain"] .stDownloadButton > button span,
        [data-testid="stMain"] .stDownloadButton > button [data-testid="stIconMaterial"],
        [data-testid="stMain"] [data-testid="stButtonGroup"] button p,
        [data-testid="stMain"] [data-testid="stButtonGroup"] button span,
        [data-testid="stMain"] [data-testid="stButtonGroup"] button [data-testid="stIconMaterial"] {
            color: inherit !important;
        }
        [data-testid="stMain"] .stButton > button[data-testid="stBaseButton-primary"],
        [data-testid="stMain"] .stButton > button[kind="primary"] {
            color: #FFFFFF !important;
        }
        [data-testid="stMain"] .stButton > button[data-testid="stBaseButton-secondary"],
        [data-testid="stMain"] .stButton > button[kind="secondary"],
        [data-testid="stMain"] .stDownloadButton > button,
        [data-testid="stButtonGroup"] button {
            background-color: var(--apex-surface) !important;
            color: var(--apex-text) !important;
            border: 1px solid var(--apex-card-border) !important;
        }
        [data-testid="stMain"] .stButton > button[data-testid="stBaseButton-secondary"]:hover,
        [data-testid="stMain"] .stButton > button[kind="secondary"]:hover,
        [data-testid="stMain"] .stDownloadButton > button:hover,
        [data-testid="stButtonGroup"] button:hover {
            background-color: var(--apex-surface-elevated) !important;
            border-color: var(--apex-accent-border) !important;
            color: var(--apex-accent-strong) !important;
        }
        [data-testid="stButtonGroup"] button[aria-checked="true"],
        [data-testid="stButtonGroup"] button[aria-pressed="true"],
        [data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"] {
            background-color: var(--apex-accent-soft) !important;
            border-color: var(--apex-accent-border) !important;
            color: var(--apex-accent-strong) !important;
        }
        [data-testid="stMain"] .stButton > button[data-testid="stBaseButton-tertiary"],
        [data-testid="stMain"] .stButton > button[kind="tertiary"] {
            background: transparent !important;
            color: var(--apex-text-muted) !important;
        }
        [data-testid="stMain"] .stButton > button[data-testid="stBaseButton-tertiary"]:hover,
        [data-testid="stMain"] .stButton > button[kind="tertiary"]:hover {
            background: var(--apex-hover-bg) !important;
            color: var(--apex-text) !important;
        }
        [data-testid="stMain"] .stButton > button:disabled,
        [data-testid="stMain"] .stDownloadButton > button:disabled {
            opacity: 0.45 !important;
        }

        /* ════ TABS IN DARK MODE (Streamlit 1.59+ React Aria & legacy BaseWeb) ════ */
        [data-testid="stMain"] [data-testid="stTabs"] [role="tablist"],
        [data-testid="stMain"] .stTabs [data-baseweb="tab-list"] {
            border-bottom: 1px solid var(--apex-divider) !important;
            box-shadow: none !important;
        }
        [data-testid="stMain"] [data-testid="stTabs"] [data-testid="stTab"],
        [data-testid="stMain"] [data-testid="stTabs"] [role="tab"],
        [data-testid="stMain"] .stTabs [data-baseweb="tab"] {
            background: rgba(255, 255, 255, 0.045) !important;
            border: 1px solid var(--apex-card-border) !important;
            color: var(--apex-text-muted) !important;
        }
        [data-testid="stMain"] [data-testid="stTabs"] [data-testid="stTab"]:hover,
        [data-testid="stMain"] [data-testid="stTabs"] [role="tab"]:hover,
        [data-testid="stMain"] .stTabs [data-baseweb="tab"]:hover {
            background: rgba(255, 255, 255, 0.09) !important;
            border-color: rgba(148, 163, 184, 0.30) !important;
            color: var(--apex-text) !important;
        }
        [data-testid="stMain"] [data-testid="stTabs"] [data-testid="stTab"]:is([aria-selected="true"], [data-selected="true"], [data-selected]),
        [data-testid="stMain"] [data-testid="stTabs"] [role="tab"]:is([aria-selected="true"], [data-selected="true"], [data-selected]),
        [data-testid="stMain"] .stTabs [data-baseweb="tab"][aria-selected="true"] {
            background: rgba(16, 185, 129, 0.20) !important;
            color: #34D399 !important;
            border-color: rgba(16, 185, 129, 0.52) !important;
            box-shadow: 0 2px 10px rgba(16, 185, 129, 0.16) !important;
        }
        [data-testid="stMain"] [data-testid="stTabs"] [data-testid="stTab"] p,
        [data-testid="stMain"] [data-testid="stTabs"] [data-testid="stTab"] span,
        [data-testid="stMain"] [data-testid="stTabs"] [data-testid="stTab"] [data-testid="stIconMaterial"],
        [data-testid="stMain"] [data-testid="stTabs"] [role="tab"] p,
        [data-testid="stMain"] [data-testid="stTabs"] [role="tab"] span,
        [data-testid="stMain"] [data-testid="stTabs"] [role="tab"] [data-testid="stIconMaterial"],
        [data-testid="stMain"] .stTabs [data-baseweb="tab"] p,
        [data-testid="stMain"] .stTabs [data-baseweb="tab"] span {
            color: inherit !important;
        }
        [data-testid="stTabsScrollLeft"],
        [data-testid="stTabsScrollRight"] {
            background: var(--apex-surface-elevated) !important;
            color: var(--apex-text) !important;
            border: 1px solid var(--apex-card-border) !important;
        }

        /* ════ ALERTS IN DARK MODE (st.info / st.success / st.warning / st.error) ════ */
        [data-testid="stMain"] [data-testid="stAlertContainer"],
        [data-testid="stMain"] .stAlertContainer,
        [data-testid="stMain"] [data-testid="stNotification"],
        [data-testid="stMain"] .stAlert > div[role="alert"] {
            background-color: #1E293B !important;
            border: 1px solid rgba(148, 163, 184, 0.30) !important;
            color: #F1F5F9 !important;
            border-radius: 10px !important;
        }
        [data-testid="stMain"] [data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) {
            background-color: rgba(59, 130, 246, 0.14) !important;
            border-color: rgba(96, 165, 250, 0.36) !important;
            color: #DBEAFE !important;
        }
        [data-testid="stMain"] [data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) [data-testid="stAlertDynamicIcon"],
        [data-testid="stMain"] [data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) [data-testid="stIconMaterial"],
        [data-testid="stMain"] [data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) svg {
            color: #60A5FA !important;
            fill: currentColor !important;
        }
        [data-testid="stMain"] [data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) {
            background-color: rgba(16, 185, 129, 0.14) !important;
            border-color: rgba(52, 211, 153, 0.38) !important;
            color: #D1FAE5 !important;
        }
        [data-testid="stMain"] [data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) [data-testid="stAlertDynamicIcon"],
        [data-testid="stMain"] [data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) [data-testid="stIconMaterial"],
        [data-testid="stMain"] [data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) svg {
            color: #34D399 !important;
            fill: currentColor !important;
        }
        [data-testid="stMain"] [data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) {
            background-color: rgba(245, 158, 11, 0.14) !important;
            border-color: rgba(251, 191, 36, 0.38) !important;
            color: #FEF3C7 !important;
        }
        [data-testid="stMain"] [data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) [data-testid="stAlertDynamicIcon"],
        [data-testid="stMain"] [data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) [data-testid="stIconMaterial"],
        [data-testid="stMain"] [data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) svg {
            color: #FBBF24 !important;
            fill: currentColor !important;
        }
        [data-testid="stMain"] [data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) {
            background-color: rgba(239, 68, 68, 0.15) !important;
            border-color: rgba(248, 113, 113, 0.40) !important;
            color: #FEE2E2 !important;
        }
        [data-testid="stMain"] [data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) [data-testid="stAlertDynamicIcon"],
        [data-testid="stMain"] [data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) [data-testid="stIconMaterial"],
        [data-testid="stMain"] [data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) svg {
            color: #F87171 !important;
            fill: currentColor !important;
        }
        [data-testid="stMain"] [data-testid="stAlertContainer"] p,
        [data-testid="stMain"] [data-testid="stAlertContainer"] li,
        [data-testid="stMain"] [data-testid="stAlertContainer"] span,
        [data-testid="stMain"] [data-testid="stAlertContainer"] strong,
        [data-testid="stMain"] [data-testid="stAlertContainer"] a,
        [data-testid="stMain"] [data-testid="stNotification"] p,
        [data-testid="stMain"] [data-testid="stNotification"] span,
        [data-testid="stMain"] [data-testid="stNotification"] strong {
            color: inherit !important;
        }
        [data-testid="stMain"] [data-testid="stAlertContainer"] code,
        [data-testid="stMain"] [data-testid="stNotification"] code {
            background-color: rgba(15, 23, 42, 0.52) !important;
            color: #FFFFFF !important;
            border: 1px solid rgba(255, 255, 255, 0.14) !important;
            border-radius: 5px !important;
            padding: 0.12em 0.42em !important;
        }

        /* ════ EXPANDERS IN DARK MODE (no white inner border or white header!) ════ */
        [data-testid="stExpander"] {
            background-color: var(--apex-surface) !important;
            border: 1px solid var(--apex-card-border) !important;
            border-radius: 12px !important;
            overflow: hidden !important;
        }
        [data-testid="stExpander"] details {
            border: none !important;
            background-color: transparent !important;
        }
        [data-testid="stExpander"] details summary {
            background-color: var(--apex-surface-elevated) !important;
            color: var(--apex-text) !important;
            border-bottom: 1px solid transparent !important;
        }
        [data-testid="stExpander"] details[open] > summary {
            border-bottom: 1px solid var(--apex-divider) !important;
        }
        [data-testid="stExpander"] summary:hover,
        [data-testid="stExpander"] summary:focus {
            background-color: #26354C !important;
            color: #FFFFFF !important;
        }
        [data-testid="stMain"] [data-testid="stExpander"] summary p,
        [data-testid="stMain"] [data-testid="stExpander"] summary span,
        [data-testid="stMain"] [data-testid="stExpander"] summary [data-testid="stIconMaterial"],
        [data-testid="stMain"] [data-testid="stExpander"] summary svg {
            color: inherit !important;
            fill: currentColor !important;
        }
        [data-testid="stExpanderDetails"] {
            background-color: var(--apex-surface) !important;
            color: var(--apex-text) !important;
        }

        /* ════ SELECTBOX, MULTISELECT, NUMBER/TEXT INPUTS & DROPDOWNS IN DARK MODE ════ */
        [data-baseweb="select"] > div,
        [data-baseweb="input"] > div,
        [data-baseweb="base-input"],
        [data-baseweb="textarea"] > div,
        [data-testid="stNumberInputContainer"],
        [data-testid="stTextInputRootElement"],
        .stNumberInput > div > div,
        .stTextInput > div > div,
        [data-testid="stSelectbox"] div:has(> input),
        [data-testid="stSelectbox"] [role="combobox"],
        [data-testid="stMultiSelect"] div:has(> [data-testid="stMultiSelectTagsContainer"]),
        [data-testid="stMultiSelect"] [role="combobox"] {
            background-color: var(--apex-surface) !important;
            color: var(--apex-text) !important;
            border-color: var(--apex-card-border) !important;
        }
        [data-testid="stNumberInputContainer"]:focus-within,
        [data-testid="stTextInputRootElement"]:focus-within,
        [data-testid="stSelectbox"] div:has(> input):focus-within,
        [data-testid="stMultiSelect"] div:has(> [data-testid="stMultiSelectTagsContainer"]):focus-within {
            border-color: var(--apex-accent) !important;
            box-shadow: 0 0 0 1px rgba(16, 185, 129, 0.35) !important;
        }
        [data-baseweb="select"] input,
        [data-baseweb="select"] span,
        [data-baseweb="select"] div,
        [data-testid="stSelectbox"] input,
        [data-testid="stSelectbox"] span,
        [data-testid="stMultiSelect"] input,
        [data-testid="stNumberInputField"],
        [data-testid="stTextInputField"],
        .stNumberInput input,
        .stTextInput input,
        textarea {
            background-color: transparent !important;
            color: var(--apex-text) !important;
            -webkit-text-fill-color: var(--apex-text) !important;
            caret-color: var(--apex-accent-strong) !important;
        }
        [data-testid="stSelectbox"] input::placeholder,
        [data-testid="stMultiSelect"] input::placeholder,
        [data-testid="stNumberInputField"]::placeholder,
        [data-testid="stTextInputField"]::placeholder,
        textarea::placeholder {
            color: var(--apex-text-subtle) !important;
            -webkit-text-fill-color: var(--apex-text-subtle) !important;
        }
        [data-testid="InputInstructions"] {
            color: var(--apex-text-muted) !important;
        }
        [data-baseweb="select"] svg,
        [data-testid="stSelectbox"] svg,
        [data-testid="stMultiSelect"] svg {
            fill: var(--apex-text-muted) !important;
            color: var(--apex-text-muted) !important;
        }
        [data-testid="stSelectbox"] button,
        [data-testid="stMultiSelect"] button,
        [data-testid="stNumberInputClearButton"],
        [data-testid="stTextInputClearButton"] {
            background: transparent !important;
            color: var(--apex-text-muted) !important;
        }
        [data-testid="stSelectbox"] button:hover,
        [data-testid="stMultiSelect"] button:hover,
        [data-testid="stNumberInputClearButton"]:hover,
        [data-testid="stTextInputClearButton"]:hover {
            color: var(--apex-text) !important;
        }

        /* Keep multiselect tags cleanly styled per-pill (React Aria [data-tag] & BaseWeb [data-baseweb="tag"]) */
        [data-testid="stMultiSelectTagsContainer"],
        [data-testid="stMultiSelectTagsContainer"] [role="group"] {
            background: transparent !important;
            border: none !important;
        }
        [data-baseweb="tag"],
        [data-testid="stMultiSelectTagsContainer"] [data-tag] {
            background-color: rgba(16, 185, 129, 0.20) !important;
            border: 1px solid rgba(16, 185, 129, 0.45) !important;
            color: #A7F3D0 !important;
            border-radius: 6px !important;
            margin: 0 !important;
        }
        [data-baseweb="tag"] span,
        [data-baseweb="tag"] svg,
        [data-testid="stMultiSelectTagsContainer"] [data-tag] span,
        [data-testid="stMultiSelectTagsContainer"] [data-tag] svg,
        [data-testid="stMultiSelectTagsContainer"] [data-tag] button {
            color: #A7F3D0 !important;
            fill: #A7F3D0 !important;
            -webkit-text-fill-color: #A7F3D0 !important;
        }
        [data-testid="stMultiSelectTagsContainer"] [data-tag] button:hover,
        [data-testid="stMultiSelectTagsContainer"] [data-tag] button:hover svg {
            color: #FFFFFF !important;
            fill: #FFFFFF !important;
        }

        /* Dropdown Popover Menus (portaled to body — React Aria + BaseWeb!) */
        [data-baseweb="popover"],
        [data-baseweb="popover"] > div,
        [data-baseweb="menu"],
        [data-testid="stSelectboxVirtualDropdown"],
        [data-testid="stSelectboxVirtualDropdown"] > div,
        [data-testid="stMultiSelectDropdown"],
        [data-testid="stMultiSelectDropdown"] > div,
        [role="listbox"] {
            background-color: var(--apex-surface-elevated) !important;
            border-color: var(--apex-card-border) !important;
            color: var(--apex-text) !important;
        }
        [data-testid="stSelectboxVirtualDropdown"],
        [data-testid="stMultiSelectDropdown"],
        [data-baseweb="popover"] {
            border: 1px solid rgba(148, 163, 184, 0.28) !important;
            border-radius: 10px !important;
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.55) !important;
        }
        [role="listbox"] [role="option"],
        [data-testid="stSelectboxVirtualDropdown"] [role="option"],
        [data-testid="stMultiSelectDropdown"] [role="option"],
        ul[role="listbox"] li,
        li[role="option"] {
            background-color: transparent !important;
            color: var(--apex-text) !important;
        }
        [role="listbox"] [role="option"] *,
        [data-testid="stSelectboxVirtualDropdown"] [role="option"] *,
        [data-testid="stMultiSelectDropdown"] [role="option"] * {
            color: var(--apex-text) !important;
        }
        [role="listbox"] [role="option"]:hover,
        [role="listbox"] [role="option"]:is([aria-selected="true"], [data-focused="true"], [data-focused], [data-hovered="true"], [data-hovered]),
        ul[role="listbox"] li:hover,
        li[role="option"]:hover,
        li[role="option"][aria-selected="true"] {
            background-color: rgba(16, 185, 129, 0.22) !important;
            color: #FFFFFF !important;
        }

        /* Number input +/- stepper buttons */
        [data-testid="stNumberInputStepDown"],
        [data-testid="stNumberInputStepUp"] {
            background-color: var(--apex-surface-elevated) !important;
            color: var(--apex-text) !important;
            border-left: 1px solid var(--apex-card-border) !important;
        }
        [data-testid="stNumberInputStepDown"]:hover:enabled,
        [data-testid="stNumberInputStepUp"]:hover:enabled {
            background-color: rgba(16, 185, 129, 0.24) !important;
            color: #34D399 !important;
        }
        [data-testid="stNumberInputStepDown"]:disabled,
        [data-testid="stNumberInputStepUp"]:disabled {
            opacity: 0.35 !important;
        }
        [data-testid="stNumberInputStepDown"] svg,
        [data-testid="stNumberInputStepUp"] svg {
            fill: currentColor !important;
            color: inherit !important;
        }

        /* ════ SLIDERS, RADIOS, CHECKBOXES, TOGGLES, PROGRESS & SPINNER IN DARK MODE ════ */
        [data-testid="stMain"] [data-testid="stSliderThumbValue"],
        [data-testid="stMain"] [data-testid="stSliderThumbValue"] p,
        [data-testid="stMain"] [data-testid="stSliderThumbValue"] span {
            color: var(--apex-accent-strong) !important;
            font-weight: 600 !important;
        }
        [data-testid="stMain"] [data-testid="stSliderTickBar"],
        [data-testid="stMain"] [data-testid="stSliderTickBar"] p,
        [data-testid="stMain"] [data-testid="stSliderTickBar"] span {
            color: var(--apex-text-muted) !important;
        }

        /* Radio buttons (React Aria [data-testid="stRadioOption"] + disabled states) */
        [data-testid="stRadioOption"] > div > div:first-child {
            background-color: var(--apex-surface-elevated) !important;
            border: 1.5px solid rgba(148, 163, 184, 0.52) !important;
        }
        [data-testid="stRadioOption"]:hover > div > div:first-child {
            border-color: var(--apex-accent) !important;
        }
        [data-testid="stRadioOption"]:is([data-selected], [data-selected="true"]) > div > div:first-child {
            background-color: #10B981 !important;
            border-color: #10B981 !important;
        }
        [data-testid="stRadioOption"]:is([data-disabled], [data-disabled="true"]) {
            opacity: 0.48 !important;
        }

        /* Checkboxes & Toggles (Streamlit 1.65+ React Aria div box/track + legacy BaseWeb span) */
        [data-testid="stCheckbox"] label > div:first-of-type,
        [data-testid="stCheckbox"] label > span:first-of-type {
            background-color: var(--apex-surface-elevated) !important;
            border: 1.5px solid rgba(148, 163, 184, 0.52) !important;
        }
        [data-testid="stCheckbox"] label:hover > div:first-of-type,
        [data-testid="stCheckbox"] label:hover > span:first-of-type {
            border-color: var(--apex-accent) !important;
        }
        [data-testid="stCheckbox"] label:is([data-selected], [data-selected="true"]) > div:first-of-type,
        [data-testid="stCheckbox"] label:has(input:checked) > div:first-of-type,
        [data-testid="stCheckbox"] input:checked + span,
        [data-testid="stCheckbox"] label:has(input:checked) > span:first-of-type {
            background-color: #10B981 !important;
            border-color: #10B981 !important;
        }
        [data-testid="stCheckbox"] label > div:first-of-type > div {
            background-color: #F8FAFC !important;
        }
        [data-testid="stCheckbox"] label:is([data-selected], [data-selected="true"]) > div:first-of-type svg,
        [data-testid="stCheckbox"] label:has(input:checked) > div:first-of-type svg {
            stroke: #FFFFFF !important;
            color: #FFFFFF !important;
        }
        [data-testid="stCheckbox"]:has([data-disabled]),
        [data-testid="stCheckbox"] label:is([data-disabled], [data-disabled="true"]),
        [data-testid="stCheckbox"]:has(input:disabled) {
            opacity: 0.48 !important;
        }

        /* Progress Bar & Spinner */
        [data-testid="stProgressBarTrack"],
        [data-testid="stProgress"] [role="progressbar"] > div {
            background-color: rgba(148, 163, 184, 0.20) !important;
        }
        [data-testid="stSpinner"] p,
        [data-testid="stSpinner"] div {
            color: var(--apex-text) !important;
        }

        /* ════ FILE UPLOADER & UPLOADED FILE CHIPS IN DARK MODE ════ */
        [data-testid="stFileUploader"] section,
        [data-testid="stFileUploaderDropzone"] {
            background-color: var(--apex-surface) !important;
            border: 1.5px dashed rgba(148, 163, 184, 0.34) !important;
            border-radius: 12px !important;
        }
        [data-testid="stFileUploaderDropzone"]:hover {
            border-color: rgba(16, 185, 129, 0.55) !important;
        }
        [data-testid="stFileUploaderDropzone"] *,
        [data-testid="stFileUploaderDropzoneInstructions"] span,
        [data-testid="stFileUploaderDropzoneInstructions"] small {
            color: #CBD5E1 !important;
        }
        /* Style ONLY the Upload/Browse button inside the dropzone — never the ? tooltip or chip X button! */
        [data-testid="stFileUploaderDropzone"] button:not([data-testid="stFileChipDeleteBtn"]) {
            background: linear-gradient(135deg, #10B981, #059669) !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
        }
        [data-testid="stFileUploaderDropzone"] button:not([data-testid="stFileChipDeleteBtn"]) * {
            color: #FFFFFF !important;
        }
        /* Uploaded file chips (Streamlit 1.65 stFileChip + legacy stFileUploaderFile) */
        [data-testid="stFileChip"],
        [data-testid="stFileUploaderFile"],
        [data-testid="stFileUploaderFile"] > div {
            background-color: var(--apex-surface-elevated) !important;
            border: 1px solid rgba(148, 163, 184, 0.28) !important;
            border-radius: 10px !important;
            color: #F8FAFC !important;
        }
        [data-testid="stFileChipName"],
        [data-testid="stFileUploaderFileName"] {
            color: #F8FAFC !important;
            font-weight: 600 !important;
        }
        [data-testid="stFileChip"] small,
        [data-testid="stFileUploaderFile"] small {
            color: #94A3B8 !important;
        }
        [data-testid="stFileUploaderDropzone"] [data-testid="stFileChipDeleteBtn"],
        [data-testid="stFileUploaderDropzone"] [data-testid="stFileChipDeleteBtn"] button,
        [data-testid="stFileUploaderDropzone"] [data-testid="stFileChip"] button,
        [data-testid="stFileChipDeleteBtn"],
        [data-testid="stFileChipDeleteBtn"] button,
        [data-testid="stFileChip"] button,
        [data-testid="stFileUploaderDeleteBtn"] button {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            color: #94A3B8 !important;
            border-radius: 6px !important;
        }
        [data-testid="stFileUploaderDropzone"] [data-testid="stFileChipDeleteBtn"] button *,
        [data-testid="stFileUploaderDropzone"] [data-testid="stFileChip"] button *,
        [data-testid="stFileChipDeleteBtn"] button *,
        [data-testid="stFileChip"] button * {
            color: inherit !important;
        }
        [data-testid="stFileUploaderDropzone"] [data-testid="stFileChipDeleteBtn"]:hover,
        [data-testid="stFileUploaderDropzone"] [data-testid="stFileChipDeleteBtn"] button:hover,
        [data-testid="stFileUploaderDropzone"] [data-testid="stFileChip"] button:hover,
        [data-testid="stFileChipDeleteBtn"]:hover,
        [data-testid="stFileChipDeleteBtn"] button:hover,
        [data-testid="stFileChip"] button:hover,
        [data-testid="stFileUploaderDeleteBtn"] button:hover {
            background: rgba(248, 113, 113, 0.14) !important;
            color: #F87171 !important;
        }

        /* ════ TOOLTIP ? ICONS & PORTALED TOOLTIP POPOVERS IN DARK MODE ════ */
        [data-testid="stTooltipIcon"] button,
        [data-testid="stTooltipHoverTarget"] button {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            color: #94A3B8 !important;
        }
        [data-testid="stTooltipIcon"] button:hover,
        [data-testid="stTooltipHoverTarget"] button:hover {
            background: rgba(255, 255, 255, 0.08) !important;
            color: #F1F5F9 !important;
        }
        [data-testid="stTooltipIcon"] svg {
            color: #94A3B8 !important;
            stroke: currentColor !important;
            fill: none !important;
        }
        [data-testid="stTooltipIcon"]:hover svg {
            color: #F1F5F9 !important;
        }
        [data-testid="stTooltipContent"],
        [data-testid="stDataFrameTooltipContent"],
        [data-baseweb="tooltip"] > div {
            background-color: #1E293B !important;
            color: #F1F5F9 !important;
            border: 1px solid rgba(148, 163, 184, 0.30) !important;
            box-shadow: 0 10px 28px rgba(0, 0, 0, 0.50) !important;
        }
        [data-testid="stTooltipContent"] *,
        [data-testid="stDataFrameTooltipContent"] *,
        [data-baseweb="tooltip"] * {
            color: #F1F5F9 !important;
        }
        [data-testid="stTooltipErrorContent"] {
            background-color: #2B151A !important;
            color: #FEE2E2 !important;
            border: 1px solid rgba(248, 113, 113, 0.45) !important;
        }
        [data-testid="stTooltipErrorContent"] * {
            color: #FEE2E2 !important;
        }

        /* ════ DATAFRAMES, DATA EDITORS, TOOLBARS, MENUS, FULLSCREEN & MODALS IN DARK MODE ════ */
        [data-testid="stDataFrame"],
        [data-testid="stDataEditor"] {
            border: 1px solid var(--apex-card-border) !important;
            border-radius: 10px !important;
            overflow: hidden !important;
            background-color: #151F32 !important;
        }
        [data-testid="stDataFrame"] .stDataFrameGlideDataEditor,
        [data-testid="stDataEditor"] .stDataFrameGlideDataEditor,
        [data-testid="stDataFrameGlideDataEditor"] {
            filter: invert(0.915) hue-rotate(180deg) contrast(0.96) !important;
        }
        [data-testid="stElementToolbar"] {
            background-color: #1E293B !important;
            border: 1px solid rgba(148, 163, 184, 0.28) !important;
            color: #E2E8F0 !important;
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.45) !important;
        }
        [data-testid="stElementToolbar"] button,
        [data-testid="stElementToolbarButton"] {
            background: transparent !important;
            color: #CBD5E1 !important;
        }
        [data-testid="stElementToolbar"] button:hover,
        [data-testid="stElementToolbarButton"]:hover {
            background: rgba(255, 255, 255, 0.08) !important;
            color: #34D399 !important;
        }
        [data-testid="stDataFrameColumnMenu"],
        [data-testid="stDataFrameColumnVisibilityMenu"],
        [data-testid="stDataFrameColumnFormattingMenu"],
        [data-testid="stDataFrameStatisticsMenu"],
        [data-testid="stDataFrameButtonActionMenu"],
        .gdg-search-bar {
            background-color: #1E293B !important;
            color: #F1F5F9 !important;
            border: 1px solid rgba(148, 163, 184, 0.28) !important;
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.55) !important;
        }
        [data-testid="stDataFrameColumnMenu"] *,
        [data-testid="stDataFrameColumnVisibilityMenu"] *,
        [data-testid="stDataFrameColumnFormattingMenu"] *,
        [data-testid="stDataFrameStatisticsMenu"] *,
        [data-testid="stDataFrameButtonActionMenu"] *,
        .gdg-search-bar * {
            color: #F1F5F9 !important;
        }
        .gdg-search-bar input {
            background-color: #0F172A !important;
            border: 1px solid rgba(148, 163, 184, 0.30) !important;
        }
        [data-testid="stFullScreenFrame"],
        [data-testid="StyledFullScreenFrame"] {
            background-color: var(--apex-bg) !important;
        }
        [data-testid="stModal"] [role="dialog"],
        [data-testid="stToast"] {
            background-color: var(--apex-surface-elevated) !important;
            border: 1px solid var(--apex-card-border) !important;
            color: var(--apex-text) !important;
        }
        [data-testid="stModal"] [role="dialog"] *,
        [data-testid="stToast"] * {
            color: var(--apex-text) !important;
        }

        /* ════ JSON VIEWER, CODE BLOCKS & INLINE CODE IN DARK MODE ════ */
        [data-testid="stJson"] {
            background-color: var(--apex-surface-elevated) !important;
            border: 1px solid var(--apex-card-border) !important;
            border-radius: 10px !important;
            padding: 10px !important;
        }
        [data-testid="stJson"] * {
            color: #E2E8F0 !important;
        }
        [data-testid="stCode"],
        .stCode {
            background-color: var(--apex-surface-elevated) !important;
            border: 1px solid var(--apex-card-border) !important;
            border-radius: 10px !important;
            color: #E2E8F0 !important;
        }
        [data-testid="stCode"] pre,
        [data-testid="stCode"] code,
        [data-testid="stCode"] span {
            background-color: transparent !important;
            color: #E2E8F0 !important;
        }
        [data-testid="stCode"] button {
            background-color: rgba(15, 23, 42, 0.72) !important;
            color: #CBD5E1 !important;
            border: 1px solid rgba(148, 163, 184, 0.24) !important;
        }
        [data-testid="stCode"] button:hover {
            color: #34D399 !important;
            border-color: var(--apex-accent-border) !important;
        }
        [data-testid="stMain"] [data-testid="stMarkdownContainer"] code,
        [data-testid="stMain"] [data-testid="stCaptionContainer"] code {
            background-color: rgba(148, 163, 184, 0.14) !important;
            color: #6EE7B7 !important;
            border: 1px solid rgba(148, 163, 184, 0.22) !important;
            border-radius: 5px !important;
            padding: 0.12em 0.42em !important;
        }
        .badge-green {
            background: rgba(16, 185, 129, 0.20) !important;
            border: 1px solid rgba(16, 185, 129, 0.50) !important;
            color: #34D399 !important;
        }
        [data-testid="stMain"] [data-testid="stMarkdownContainer"] pre {
            background-color: var(--apex-surface-elevated) !important;
            border: 1px solid var(--apex-card-border) !important;
            border-radius: 10px !important;
            color: #E2E8F0 !important;
        }
        [data-testid="stMain"] [data-testid="stMarkdownContainer"] pre code {
            background-color: transparent !important;
            border: none !important;
            padding: 0 !important;
            color: #E2E8F0 !important;
        }
        """
    else:
        theme_vars = """
        :root {
            color-scheme: light;
            --apex-bg: #F8FAFC;
            --apex-surface: #FFFFFF;
            --apex-surface-elevated: #F1F5F9;
            --apex-sidebar-bg: #FFFFFF;
            --apex-sidebar-border: rgba(15, 23, 42, 0.08);
            --apex-text: #0F172A;
            --apex-text-muted: #475569;
            --apex-text-subtle: #94A3B8;
            --apex-accent: #10B981;
            --apex-accent-strong: #059669;
            --apex-accent-soft: rgba(16, 185, 129, 0.11);
            --apex-accent-border: rgba(16, 185, 129, 0.28);
            --apex-hover-bg: rgba(15, 23, 42, 0.045);
            --apex-card-border: rgba(15, 23, 42, 0.08);
            --apex-divider: rgba(15, 23, 42, 0.08);
            --apex-shadow: 0 2px 8px rgba(15, 23, 42, 0.06);
            --apex-peak-color: #0F172A;
            --apex-tooltip-bg: #0F172A;
            --apex-tooltip-text: #F8FAFC;
            --apex-tooltip-border: rgba(255, 255, 255, 0.12);
            --apex-chip-bg: #F1F5F9;
            --apex-chip-border: rgba(15, 23, 42, 0.10);
            --apex-chip-text: #1E293B;
        }
        """
        dark_overrides = """
        .sb-brand-logo-img {
            mix-blend-mode: multiply;
        }
        """

    return f"""<style>
    {theme_vars}
    {icon_css}
    :root {{
        --apex-brand-font: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }}

    /* ════ CLEAN STREAMLIT CHROME (preserving sidebar collapse button) ════ */
    #MainMenu,
    footer,
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"],
    [data-testid="stAppDeployButton"],
    [data-testid="stMainMenu"],
    [data-testid="stToolbarActions"],
    .stDeployButton,
    [data-testid="stSidebarNav"],
    [data-testid="stExpandSidebarButton"],
    [data-testid="collapsedControl"] {{
        display: none !important;
    }}

    header[data-testid="stHeader"] {{
        background: transparent !important;
        height: 0 !important;
        min-height: 0 !important;
        overflow: visible !important;
        pointer-events: none !important;
        z-index: 999992 !important;
    }}
    header[data-testid="stHeader"] [data-testid="stToolbar"] {{
        overflow: visible !important;
        pointer-events: none !important;
    }}

    /* Streamlit 1.69+: when data-collapsed="true", stSidebarCollapseButton is unmounted,
       so reveal stExpandSidebarButton and dock it cleanly inside the collapsed rail header */
    .stApp:has(section[data-testid="stSidebar"][data-collapsed="true"]) [data-testid="stExpandSidebarButton"] {{
        display: inline-flex !important;
        visibility: visible !important;
        opacity: 1 !important;
        pointer-events: auto !important;
        position: fixed !important;
        top: 8px !important;
        left: 22px !important;
        z-index: 999998 !important;
        width: 30px !important;
        height: 30px !important;
        min-width: 30px !important;
        min-height: 30px !important;
        padding: 0 !important;
        margin: 0 !important;
        overflow: visible !important;
        border-radius: 8px !important;
        border: 1px solid transparent !important;
        background: transparent !important;
        color: var(--apex-text-subtle) !important;
        align-items: center !important;
        justify-content: center !important;
        cursor: pointer !important;
        transition: background-color 0.18s ease, border-color 0.18s ease, color 0.18s ease !important;
    }}
    .stApp:has(section[data-testid="stSidebar"][data-collapsed="true"]) [data-testid="stExpandSidebarButton"]:hover {{
        background: var(--apex-hover-bg) !important;
        border-color: var(--apex-sidebar-border) !important;
        color: var(--apex-text) !important;
    }}
    .stApp:has(section[data-testid="stSidebar"][data-collapsed="true"]) [data-testid="stExpandSidebarButton"] span,
    .stApp:has(section[data-testid="stSidebar"][data-collapsed="true"]) [data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"],
    .stApp:has(section[data-testid="stSidebar"][data-collapsed="true"]) [data-testid="stExpandSidebarButton"] svg {{
        color: inherit !important;
        fill: currentColor !important;
        font-size: 18px !important;
        line-height: 1 !important;
    }}

    /* ════ COLLAPSIBLE ICON-RAIL SIDEBAR ════ */
    section[data-testid="stSidebar"] {{
        background-color: var(--apex-sidebar-bg) !important;
        border-right: 1px solid var(--apex-sidebar-border) !important;
        display: flex !important;
        flex-direction: column !important;
        visibility: visible !important;
        opacity: 1 !important;
        transform: translateX(0) !important;
        margin-left: 0 !important;
        flex-shrink: 0 !important;
        z-index: 999990 !important;
        overflow: visible !important;
        transition:
            width 0.22s cubic-bezier(0.4, 0, 0.2, 1),
            min-width 0.22s cubic-bezier(0.4, 0, 0.2, 1),
            max-width 0.22s cubic-bezier(0.4, 0, 0.2, 1),
            flex-basis 0.22s cubic-bezier(0.4, 0, 0.2, 1),
            box-shadow 0.22s ease !important;
    }}

    {_SB_OPEN} {{
        width: 258px !important;
        min-width: 258px !important;
        max-width: 258px !important;
        flex-basis: 258px !important;
    }}

    {_SB_CLOSED} {{
        width: 74px !important;
        min-width: 74px !important;
        max-width: 74px !important;
        flex-basis: 74px !important;
        padding-left: 0 !important;
        padding-right: 0 !important;
        pointer-events: auto !important;
    }}

    {_SB_CLOSED} [data-testid="stSidebarResizeHandle"] {{
        display: none !important;
    }}

    section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {{
        padding: 0 12px 12px 12px !important;
        width: 100% !important;
        min-width: 0 !important;
        flex: 1 1 auto !important;
        min-height: 100% !important;
        display: flex !important;
        flex-direction: column !important;
        overflow-x: hidden !important;
        overflow-y: auto !important;
        scrollbar-width: thin;
        scrollbar-gutter: auto !important;
        visibility: visible !important;
        opacity: 1 !important;
    }}

    {_SB_CLOSED} [data-testid="stSidebarContent"] {{
        padding: 0 8px 12px 8px !important;
        width: 100% !important;
        min-width: 0 !important;
        min-height: 100% !important;
        display: flex !important;
        flex-direction: column !important;
        visibility: visible !important;
        opacity: 1 !important;
    }}

    @media (min-height: 520px) and (min-width: 769px) {{
        {_SB_CLOSED} [data-testid="stSidebarContent"] {{
            overflow: visible !important;
        }}
    }}

    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
        padding-top: 0 !important;
        padding-bottom: 2px !important;
        width: 100% !important;
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
        visibility: visible !important;
        opacity: 1 !important;
    }}

    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div,
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"] {{
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
        gap: 3px !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stElementContainer"] {{
        margin: 0 !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    section[data-testid="stSidebar"] [data-testid="stHtml"] {{
        margin-bottom: 0 !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stElementContainer"]:has(.sb-divider) {{
        line-height: 0 !important;
        font-size: 0 !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stElementContainer"]:has(.sb-divider-bottom) {{
        margin-top: auto !important;
        padding-top: 12px !important;
    }}

    /* ════ SIDEBAR HEADER & CALM GHOST COLLAPSE/EXPAND TOGGLE ════ */
    section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {{
        height: 50px !important;
        min-height: 50px !important;
        margin-bottom: 0 !important;
        padding: 10px 0 4px 0 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: flex-end !important;
        pointer-events: none !important;
    }}

    {_SB_CLOSED} [data-testid="stSidebarHeader"] {{
        height: 42px !important;
        min-height: 42px !important;
        justify-content: center !important;
        padding: 8px 0 2px 0 !important;
        pointer-events: auto !important;
    }}

    section[data-testid="stSidebar"] [data-testid="stLogoSpacer"] {{
        display: none !important;
    }}

    section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] {{
        visibility: visible !important;
        opacity: 1 !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        margin: 0 !important;
        pointer-events: auto !important;
        position: relative !important;
        z-index: 10 !important;
    }}

    section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button {{
        position: relative !important;
        width: 30px !important;
        height: 30px !important;
        min-width: 30px !important;
        min-height: 30px !important;
        padding: 0 !important;
        border-radius: 8px !important;
        border: 1px solid transparent !important;
        background: transparent !important;
        color: var(--apex-text-subtle) !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        cursor: pointer !important;
        transition: background-color 0.18s ease, border-color 0.18s ease, color 0.18s ease !important;
    }}

    section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button:hover {{
        background: var(--apex-hover-bg) !important;
        border-color: var(--apex-sidebar-border) !important;
        color: var(--apex-text) !important;
    }}

    section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button [data-testid="stIconMaterial"],
    section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button svg {{
        color: inherit !important;
        font-size: 18px !important;
        transition: transform 0.24s cubic-bezier(0.4, 0, 0.2, 1) !important;
        transform: rotate(0deg) !important;
    }}

    {_SB_CLOSED} [data-testid="stSidebarCollapseButton"] button {{
        background: transparent !important;
        border-color: transparent !important;
        color: var(--apex-text-subtle) !important;
    }}

    {_SB_CLOSED} [data-testid="stSidebarCollapseButton"] button:hover {{
        background: var(--apex-hover-bg) !important;
        border-color: var(--apex-sidebar-border) !important;
        color: var(--apex-text) !important;
    }}

    {_SB_CLOSED} [data-testid="stSidebarCollapseButton"] button [data-testid="stIconMaterial"],
    {_SB_CLOSED} [data-testid="stSidebarCollapseButton"] button svg {{
        transform: rotate(180deg) !important;
    }}

    /* ════ CLICKABLE SVG BRAND HEADER (UNIFIED TOP BAR IN EXPANDED · PURE MARK IN RAIL) ════ */
    {_SB_OPEN} .st-key-sb_brand_home {{
        margin-top: -45px !important;
        width: calc(100% - 36px) !important;
        position: relative !important;
        z-index: 6 !important;
    }}

    section[data-testid="stSidebar"] .st-key-sb_brand_home.st-key-sb_brand_home button {{
        width: 100% !important;
        height: 42px !important;
        min-height: 42px !important;
        padding: 4px 6px !important;
        border-radius: 10px !important;
        border: 1px solid transparent !important;
        background: transparent !important;
        box-shadow: none !important;
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        gap: 9px !important;
        cursor: pointer !important;
        transition: background-color 0.16s ease !important;
    }}

    section[data-testid="stSidebar"] .st-key-sb_brand_home.st-key-sb_brand_home button:hover {{
        background: var(--apex-hover-bg) !important;
        border-color: transparent !important;
    }}

    section[data-testid="stSidebar"] .st-key-sb_brand_home.st-key-sb_brand_home button::before {{
        content: "";
        width: 34px;
        height: 28px;
        flex-shrink: 0;
        display: block;
        background-image: url("{mark_data_uri}");
        background-size: contain;
        background-position: center;
        background-repeat: no-repeat;
        transition: transform 0.18s ease;
    }}

    section[data-testid="stSidebar"] .st-key-sb_brand_home.st-key-sb_brand_home button:hover::before {{
        transform: scale(1.05);
    }}

    section[data-testid="stSidebar"] .st-key-sb_brand_home.st-key-sb_brand_home button [data-testid="stMarkdownContainer"] {{
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        min-width: 0 !important;
        overflow: visible !important;
    }}

    section[data-testid="stSidebar"] .st-key-sb_brand_home.st-key-sb_brand_home button [data-testid="stMarkdownContainer"] p {{
        font-family: var(--apex-brand-font) !important;
        font-size: 1.24rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.04em !important;
        line-height: 1 !important;
        color: var(--apex-text) !important;
        margin: 0 !important;
    }}

    section[data-testid="stSidebar"] .st-key-sb_brand_home.st-key-sb_brand_home button [data-testid="stMarkdownContainer"] p span {{
        font-family: var(--apex-brand-font) !important;
        color: var(--apex-accent) !important;
    }}

    /* Unified Hero Wordmark (identical font & weight to Sidebar brand) */
    .apex-hero-wordmark {{
        font-family: var(--apex-brand-font);
        font-size: 2.55rem;
        font-weight: 800;
        letter-spacing: -0.04em;
        line-height: 1.05;
        color: var(--apex-text);
        margin: 4px 0 2px 0;
    }}
    .apex-hero-wordmark span {{
        color: var(--apex-accent);
    }}

    /* Collapsed Rail: pure borderless centered SVG mark (zero box/circle, clickable -> Home) */
    {_SB_CLOSED} .st-key-sb_brand_home {{
        margin-top: 0 !important;
        width: 100% !important;
        display: flex !important;
        justify-content: center !important;
    }}

    {_SB_CLOSED} .st-key-sb_brand_home.st-key-sb_brand_home button {{
        width: 44px !important;
        min-width: 44px !important;
        max-width: 44px !important;
        height: 40px !important;
        min-height: 40px !important;
        padding: 0 !important;
        gap: 0 !important;
        justify-content: center !important;
        align-items: center !important;
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        border-radius: 10px !important;
    }}

    {_SB_CLOSED} .st-key-sb_brand_home.st-key-sb_brand_home button:hover {{
        background: var(--apex-hover-bg) !important;
    }}

    {_SB_CLOSED} .st-key-sb_brand_home.st-key-sb_brand_home button::before {{
        width: 34px;
        height: 28px;
    }}

    {_SB_CLOSED} .st-key-sb_brand_home.st-key-sb_brand_home button:hover::before {{
        transform: scale(1.08);
    }}

    {_SB_CLOSED} .st-key-sb_brand_home.st-key-sb_brand_home button > div {{
        display: none !important;
    }}

    /* ════ DIVIDERS & SECTION LABELS ════ */
    section[data-testid="stSidebar"] hr.sb-divider {{
        border: none !important;
        border-top: 1px solid var(--apex-divider) !important;
        margin: 6px 2px !important;
        padding: 0 !important;
        height: 1px !important;
    }}
    section[data-testid="stSidebar"] hr.sb-divider-top {{
        margin: 6px 2px 8px 2px !important;
    }}
    section[data-testid="stSidebar"] hr.sb-divider-bottom {{
        margin: 0 2px 6px 2px !important;
    }}
    .sb-section-label {{
        display: block;
        font-size: 0.63rem;
        font-weight: 700;
        letter-spacing: 0.13em;
        text-transform: uppercase;
        color: var(--apex-text-subtle) !important;
        padding: 0 10px 3px 10px;
        margin: 0 !important;
        line-height: 1.2;
        white-space: nowrap;
    }}

    {_SB_CLOSED} .sb-section-label,
    {_SB_CLOSED} .sb-version {{
        display: none !important;
    }}

    /* ════ NAVIGATION & FOOTER BUTTONS — EXPANDED STATE ════ */
    section[data-testid="stSidebar"] .stButton {{
        width: 100% !important;
    }}

    section[data-testid="stSidebar"] .stButton button {{
        position: relative !important;
        width: 100% !important;
        min-height: 36px !important;
        height: 36px !important;
        padding: 0 11px !important;
        border-radius: 9px !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
        box-shadow: none !important;
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        gap: 10px !important;
        white-space: nowrap !important;
        overflow: visible !important;
        transition:
            background-color 0.16s ease,
            border-color 0.16s ease,
            color 0.16s ease,
            box-shadow 0.16s ease !important;
    }}

    {_SB_OPEN} .stButton button > div,
    {_SB_OPEN} .stButton button > div > div {{
        width: 100% !important;
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        gap: 10px !important;
        overflow: hidden !important;
    }}

    section[data-testid="stSidebar"] .stButton button [data-testid="stMarkdownContainer"] {{
        overflow: hidden !important;
        text-overflow: ellipsis !important;
        white-space: nowrap !important;
        text-align: left !important;
        flex: 1 1 auto !important;
    }}

    section[data-testid="stSidebar"] .stButton button [data-testid="stMarkdownContainer"] p {{
        margin: 0 !important;
        text-align: left !important;
        white-space: nowrap !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
        color: inherit !important;
        font-size: 0.86rem !important;
        line-height: 1.25 !important;
    }}

    section[data-testid="stSidebar"] .stButton button [data-testid="stIconMaterial"] {{
        font-size: 19px !important;
        flex-shrink: 0 !important;
        transition: color 0.16s ease !important;
    }}

    section[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-secondary"],
    section[data-testid="stSidebar"] .stButton button[kind="secondary"] {{
        background: transparent !important;
        border: 1px solid transparent !important;
        color: var(--apex-text-muted) !important;
    }}

    section[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-secondary"]:hover,
    section[data-testid="stSidebar"] .stButton button[kind="secondary"]:hover {{
        background: var(--apex-hover-bg) !important;
        border-color: var(--apex-sidebar-border) !important;
        color: var(--apex-text) !important;
    }}

    section[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-secondary"]:hover [data-testid="stIconMaterial"],
    section[data-testid="stSidebar"] .stButton button[kind="secondary"]:hover [data-testid="stIconMaterial"] {{
        color: var(--apex-accent) !important;
    }}

    section[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-primary"],
    section[data-testid="stSidebar"] .stButton button[kind="primary"] {{
        background: var(--apex-accent-soft) !important;
        border: 1px solid var(--apex-accent-border) !important;
        color: var(--apex-accent-strong) !important;
        font-weight: 700 !important;
        box-shadow: inset 3.5px 0 0 var(--apex-accent) !important;
    }}

    section[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-primary"] [data-testid="stIconMaterial"],
    section[data-testid="stSidebar"] .stButton button[kind="primary"] [data-testid="stIconMaterial"] {{
        color: var(--apex-accent) !important;
    }}

    section[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-tertiary"],
    section[data-testid="stSidebar"] .stButton button[kind="tertiary"] {{
        background: transparent !important;
        border: 1px solid transparent !important;
        color: var(--apex-text-muted) !important;
        font-weight: 500 !important;
    }}

    section[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-tertiary"]:hover,
    section[data-testid="stSidebar"] .stButton button[kind="tertiary"]:hover {{
        background: var(--apex-hover-bg) !important;
        border-color: transparent !important;
        color: var(--apex-text) !important;
    }}

    /* ════ COLLAPSED ICON RAIL — SINGLE DEAD-CENTER ICON PER ITEM ════ */
    {_SB_CLOSED} .stButton {{
        display: flex !important;
        justify-content: center !important;
    }}

    {_SB_CLOSED} .stButton button {{
        width: 44px !important;
        min-width: 44px !important;
        max-width: 44px !important;
        height: 38px !important;
        min-height: 38px !important;
        padding: 0 !important;
        gap: 0 !important;
        margin: 0 auto !important;
        justify-content: center !important;
        align-items: center !important;
        border-radius: 10px !important;
    }}

    {_SB_CLOSED} .stButton button [data-testid="stMarkdownContainer"] {{
        display: none !important;
    }}

    {_SB_CLOSED} .stButton button > div,
    {_SB_CLOSED} .stButton button > div > div {{
        width: auto !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }}

    {_SB_CLOSED} .stButton button [data-testid="stIconMaterial"] {{
        font-size: 20px !important;
        line-height: 1 !important;
        margin: 0 !important;
    }}

    {_SB_CLOSED} .stButton button[data-testid="stBaseButton-primary"],
    {_SB_CLOSED} .stButton button[kind="primary"] {{
        box-shadow: inset 3px 0 0 var(--apex-accent), 0 2px 8px rgba(16, 185, 129, 0.16) !important;
    }}

    /* ════ RIGHT-SIDE FLOATING TOOLTIPS (COLLAPSED RAIL ONLY, ZERO OCCLUSION) ════ */
    {_SB_CLOSED} .stButton button::after,
    {_SB_CLOSED} [data-testid="stSidebarCollapseButton"] button::after,
    .stApp:has(section[data-testid="stSidebar"][data-collapsed="true"]) [data-testid="stExpandSidebarButton"]::after {{
        position: absolute;
        left: calc(100% + 12px);
        top: 50%;
        transform: translateY(-50%) translateX(-4px);
        background: var(--apex-tooltip-bg);
        color: var(--apex-tooltip-text);
        border: 1px solid var(--apex-tooltip-border);
        padding: 6px 11px;
        border-radius: 8px;
        font-size: 0.78rem;
        font-weight: 600;
        line-height: 1.2;
        white-space: nowrap;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.22);
        opacity: 0;
        visibility: hidden;
        pointer-events: none;
        z-index: 999999;
        transition: opacity 0.15s ease, transform 0.15s ease, visibility 0.15s ease;
    }}

    {_SB_CLOSED} .stButton button:hover::after,
    {_SB_CLOSED} [data-testid="stSidebarCollapseButton"] button:hover::after,
    .stApp:has(section[data-testid="stSidebar"][data-collapsed="true"]) [data-testid="stExpandSidebarButton"]:hover::after {{
        opacity: 1;
        visibility: visible;
        transform: translateY(-50%) translateX(0);
    }}

    {rail_tooltips}

    /* ════ WORKSPACE STATUS BLOCK (CALM, LOW-KEY TELEMETRY) ════ */
    .sb-status-full {{
        background: transparent;
        border: none;
        border-radius: 8px;
        padding: 4px 10px 6px 10px;
        margin: 0 0 2px 0;
        display: flex;
        flex-direction: column;
        gap: 5px;
    }}
    .sb-status-row {{
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 0.73rem;
        color: var(--apex-text-subtle);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .sb-dot {{
        width: 7px;
        height: 7px;
        border-radius: 50%;
        flex-shrink: 0;
    }}
    .sb-dot-ready {{
        background: #10B981;
        box-shadow: 0 0 0 2.5px rgba(16, 185, 129, 0.20);
    }}
    .sb-dot-idle {{
        background: var(--apex-text-subtle);
        opacity: 0.45;
    }}
    .sb-status-val {{
        font-weight: 500;
        color: var(--apex-text-subtle);
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .sb-status-val.is-ready {{
        font-weight: 600;
        color: var(--apex-text-muted);
    }}
    .sb-status-mini {{
        display: none;
        flex-direction: column;
        align-items: center;
        gap: 4px;
        padding: 2px 0 4px 0;
        margin-bottom: 2px;
    }}
    .sb-mini-pill {{
        width: 36px;
        height: 20px;
        border-radius: 999px;
        background: transparent;
        border: 1px solid transparent;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 4px;
        font-size: 0.67rem;
        font-weight: 600;
        color: var(--apex-text-subtle);
    }}

    {_SB_CLOSED} .sb-status-full {{
        display: none !important;
    }}
    {_SB_CLOSED} .sb-status-mini {{
        display: flex !important;
    }}

    .sb-version {{
        text-align: center;
        font-size: 0.70rem;
        color: var(--apex-text-subtle) !important;
        margin: 4px 0 0 0 !important;
        white-space: nowrap;
    }}

    /* ════ HOME USER JOURNEY & SHOWCASE COMPONENTS ════ */
    .apex-journey-wrap {{
        background: var(--apex-surface);
        border: 1px solid var(--apex-card-border);
        border-radius: 16px;
        padding: 16px 20px;
        margin: 14px 0 22px 0;
        box-shadow: var(--apex-shadow);
    }}
    .apex-journey-header {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 8px;
        margin-bottom: 14px;
    }}
    .apex-journey-eyebrow {{
        font-size: 0.70rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: var(--apex-accent-strong);
    }}
    .apex-journey-progress-pill {{
        font-size: 0.74rem;
        font-weight: 600;
        padding: 3px 10px;
        border-radius: 999px;
        background: var(--apex-accent-soft);
        border: 1px solid var(--apex-accent-border);
        color: var(--apex-accent-strong);
    }}
    .apex-stepper {{
        display: grid;
        grid-template-columns: repeat(6, minmax(0, 1fr));
        gap: 8px;
    }}
    .apex-step-item {{
        display: flex;
        align-items: center;
        gap: 7px;
        padding: 7px 8px;
        border-radius: 11px;
        background: var(--apex-hover-bg);
        border: 1px solid var(--apex-card-border);
        min-width: 0;
    }}
    .apex-step-item.is-done {{
        background: var(--apex-accent-soft);
        border-color: var(--apex-accent-border);
    }}
    .apex-step-item.is-next {{
        border-color: var(--apex-accent);
        box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.14);
    }}
    .apex-step-num {{
        width: 22px;
        height: 22px;
        border-radius: 50%;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 0.68rem;
        font-weight: 800;
        flex-shrink: 0;
        background: var(--apex-chip-bg);
        color: var(--apex-text-muted);
        border: 1px solid var(--apex-card-border);
    }}
    .apex-step-item.is-done .apex-step-num {{
        background: #10B981;
        color: #FFFFFF;
        border-color: #10B981;
    }}
    .apex-step-item.is-next .apex-step-num {{
        background: var(--apex-accent-soft);
        color: var(--apex-accent-strong);
        border-color: #10B981;
    }}
    .apex-step-meta {{
        min-width: 0;
        display: flex;
        flex-direction: column;
    }}
    .apex-step-name {{
        font-size: 0.74rem;
        font-weight: 700;
        color: var(--apex-text);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        line-height: 1.2;
    }}
    .apex-step-sub {{
        font-size: 0.65rem;
        color: var(--apex-text-muted);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        line-height: 1.25;
    }}

    /* Home Primary CTA spacing */
    .st-key-home_primary_cta {{
        margin-bottom: 14px !important;
    }}

    /* Equal-Height Module Cards per Row (every card box AND Open Module button aligns at 0px delta) */
    [data-testid="stHorizontalBlock"]:has(.apex-module-card) {{
        align-items: stretch !important;
        margin-bottom: 10px !important;
    }}
    [data-testid="stHorizontalBlock"]:has(.apex-module-card) > [data-testid="stColumn"] {{
        display: flex !important;
        flex-direction: column !important;
    }}
    [data-testid="stHorizontalBlock"]:has(.apex-module-card) > [data-testid="stColumn"] > div,
    [data-testid="stHorizontalBlock"]:has(.apex-module-card) [data-testid="stVerticalBlock"] {{
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
        gap: 10px !important;
    }}
    [data-testid="stHorizontalBlock"]:has(.apex-module-card) [data-testid="stElementContainer"]:has(.apex-module-card) {{
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
    }}
    [data-testid="stHorizontalBlock"]:has(.apex-module-card) [data-testid="stElementContainer"]:has(.apex-module-card) div:has(.apex-module-card) {{
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
        height: 100% !important;
        margin-bottom: 0 !important;
    }}

    /* Module Card Step Pill */
    .apex-module-card {{
        background: var(--apex-surface);
        border: 1px solid var(--apex-card-border);
        border-top: 3px solid #10B981;
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 0 !important;
        box-shadow: var(--apex-shadow);
        min-height: 176px;
        height: 100% !important;
        flex: 1 1 auto !important;
        box-sizing: border-box;
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
    }}
    .apex-module-card:hover {{
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(16, 185, 129, 0.13);
    }}
    .apex-module-top {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 10px;
    }}
    .apex-module-icon {{
        width: 38px;
        height: 38px;
        border-radius: 10px;
        background: var(--apex-accent-soft);
        border: 1px solid var(--apex-accent-border);
        color: var(--apex-accent-strong);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }}
    .apex-module-badge {{
        font-size: 0.67rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        padding: 3px 9px;
        border-radius: 999px;
        background: var(--apex-chip-bg);
        color: var(--apex-text-muted);
        border: 1px solid var(--apex-chip-border);
    }}
    .apex-module-title {{
        font-weight: 700;
        color: var(--apex-text);
        font-size: 1rem;
        margin-bottom: 6px;
        line-height: 1.3;
    }}
    .apex-module-desc {{
        color: var(--apex-text-muted);
        font-size: 0.85rem;
        line-height: 1.5;
    }}

    /* Equal-Height Two-Column Showcase Pair (Getting Started + AI-Powered Features) */
    .apex-showcase-pair {{
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 16px;
        align-items: stretch;
        margin-top: 8px;
        margin-bottom: 16px;
    }}

    /* Showcase Bento Panels (Getting Started / AI Features / Supported Algorithms) */
    .apex-panel {{
        background: var(--apex-surface);
        border: 1px solid var(--apex-card-border);
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: var(--apex-shadow);
        display: flex;
        flex-direction: column;
        height: 100%;
        box-sizing: border-box;
        min-width: 0;
    }}
    .apex-panel-header {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        padding-bottom: 11px;
        margin-bottom: 12px;
        border-bottom: 1px solid var(--apex-divider);
        flex-shrink: 0;
    }}
    .apex-panel-title-wrap {{
        display: flex;
        align-items: center;
        gap: 11px;
        min-width: 0;
    }}
    .apex-panel-title-wrap > div {{
        min-width: 0;
    }}
    .apex-panel-icon {{
        width: 34px;
        height: 34px;
        border-radius: 9px;
        background: var(--apex-accent-soft);
        border: 1px solid var(--apex-accent-border);
        color: var(--apex-accent-strong);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }}
    .apex-panel-title {{
        font-size: 0.98rem;
        font-weight: 700;
        color: var(--apex-text);
        margin: 0;
        line-height: 1.2;
    }}
    .apex-panel-subtitle {{
        font-size: 0.75rem;
        color: var(--apex-text-muted);
        margin: 2px 0 0 0;
        line-height: 1.35;
    }}

    .apex-wf-list {{
        flex: 1 1 auto;
        display: grid;
        grid-template-columns: minmax(0, 1fr);
        grid-auto-rows: 1fr;
        gap: 7px;
    }}
    .apex-wf-row {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: nowrap;
        gap: 10px;
        padding: 8px 12px;
        border-radius: 10px;
        background: var(--apex-hover-bg);
        border: 1px solid var(--apex-card-border);
        box-sizing: border-box;
        min-width: 0;
        transition: border-color 0.15s ease, background-color 0.15s ease;
    }}
    .apex-wf-row:hover {{
        border-color: var(--apex-accent-border);
    }}
    .apex-wf-left {{
        display: flex;
        align-items: center;
        gap: 10px;
        flex: 1 1 auto;
        min-width: 0;
    }}
    .apex-wf-idx {{
        width: 24px;
        height: 24px;
        border-radius: 7px;
        background: var(--apex-accent-soft);
        border: 1px solid var(--apex-accent-border);
        color: var(--apex-accent-strong);
        font-size: 0.70rem;
        font-weight: 800;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }}
    .apex-wf-text-wrap {{
        min-width: 0;
        flex: 1 1 auto;
        display: flex;
        flex-direction: column;
    }}
    .apex-wf-text {{
        font-size: 0.83rem;
        font-weight: 700;
        color: var(--apex-text);
        line-height: 1.25;
        word-break: normal;
        overflow-wrap: break-word;
    }}
    .apex-wf-sub {{
        font-size: 0.72rem;
        color: var(--apex-text-muted);
        line-height: 1.3;
        margin-top: 1px;
        word-break: normal;
        overflow-wrap: break-word;
    }}
    .apex-wf-tag {{
        font-size: 0.69rem;
        font-weight: 600;
        color: var(--apex-text-muted);
        background: var(--apex-surface);
        border: 1px solid var(--apex-chip-border);
        border-radius: 999px;
        padding: 3px 9px;
        line-height: 1.2;
        white-space: nowrap;
        flex-shrink: 0;
    }}

    .apex-ai-list {{
        flex: 1 1 auto;
        display: grid;
        grid-template-columns: minmax(0, 1fr);
        grid-auto-rows: 1fr;
        gap: 7px;
    }}
    .apex-ai-item {{
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 8px 12px;
        border-radius: 10px;
        background: var(--apex-hover-bg);
        border: 1px solid var(--apex-card-border);
        box-sizing: border-box;
        min-width: 0;
        transition: border-color 0.15s ease, background-color 0.15s ease;
    }}
    .apex-ai-item:hover {{
        border-color: var(--apex-accent-border);
    }}
    .apex-ai-item > div {{
        min-width: 0;
        flex: 1 1 auto;
    }}
    .apex-ai-check {{
        width: 24px;
        height: 24px;
        border-radius: 7px;
        background: var(--apex-accent-soft);
        border: 1px solid var(--apex-accent-border);
        color: var(--apex-accent-strong);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }}
    .apex-ai-title {{
        font-size: 0.83rem;
        font-weight: 700;
        color: var(--apex-text);
        line-height: 1.25;
    }}
    .apex-ai-desc {{
        font-size: 0.73rem;
        color: var(--apex-text-muted);
        line-height: 1.35;
        margin-top: 1px;
    }}

    /* Supported Algorithms Matrix */
    .apex-algo-grid {{
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 12px;
    }}
    .apex-algo-group {{
        padding: 14px 16px;
        border-radius: 12px;
        background: var(--apex-hover-bg);
        border: 1px solid var(--apex-card-border);
    }}
    .apex-algo-group.span-2 {{
        grid-column: span 2;
    }}
    .apex-algo-group-head {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 10px;
    }}
    .apex-algo-cat {{
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        color: var(--apex-accent-strong);
    }}
    .apex-algo-count {{
        font-size: 0.71rem;
        font-weight: 600;
        color: var(--apex-text-muted);
    }}
    .apex-chip-wrap {{
        display: flex;
        flex-wrap: wrap;
        gap: 7px;
    }}
    .apex-chip {{
        font-size: 0.77rem;
        font-weight: 600;
        color: var(--apex-chip-text);
        background: var(--apex-chip-bg);
        border: 1px solid var(--apex-chip-border);
        border-radius: 8px;
        padding: 4px 10px;
        line-height: 1.25;
        white-space: nowrap;
    }}

    /* Compact 2-col stat grid (for EDA Univariate stats beside chart) */
    .apex-stat-grid {{
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 10px;
    }}
    .apex-stat-tile {{
        background: var(--apex-surface);
        border: 1px solid var(--apex-card-border);
        border-radius: 11px;
        padding: 11px 13px;
        box-shadow: var(--apex-shadow);
    }}
    .apex-stat-label {{
        font-size: 0.72rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: var(--apex-text-muted);
        margin-bottom: 3px;
    }}
    .apex-stat-value {{
        font-size: 1.05rem;
        font-weight: 700;
        color: var(--apex-text);
        font-variant-numeric: tabular-nums;
    }}

    /* ════ MAIN CONTENT LAYOUT, REFINED HEADINGS & CONTAINER QUERIES ════ */
    [data-testid="stMain"],
    section.main {{
        margin-left: 0 !important;
        flex: 1 1 auto !important;
        min-width: 0 !important;
    }}

    [data-testid="stMainBlockContainer"],
    .main .block-container {{
        padding-top: 1.25rem !important;
        padding-bottom: 2.2rem !important;
        max-width: 1400px !important;
        container-type: inline-size;
        container-name: apex-main;
    }}

    /* Refined Executive Heading Scale (Vercel / Supabase / LangSmith proportions) */
    [data-testid="stMain"] h1 {{
        font-family: var(--apex-brand-font) !important;
        font-size: 1.65rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.025em !important;
        line-height: 1.25 !important;
        padding: 0.15rem 0 0.35rem 0 !important;
        margin-bottom: 0.15rem !important;
    }}
    [data-testid="stMain"] h2 {{
        font-family: var(--apex-brand-font) !important;
        font-size: 1.20rem !important;
        font-weight: 700 !important;
        letter-spacing: -0.015em !important;
        line-height: 1.3 !important;
        padding: 0.25rem 0 0.3rem 0 !important;
    }}
    [data-testid="stMain"] h3 {{
        font-size: 1.04rem !important;
        font-weight: 600 !important;
        line-height: 1.35 !important;
    }}

    /* Allow multiselect pills to wrap cleanly inside the box while keeping X / chevron on the right */
    [data-testid="stMultiSelect"] div:has(> [data-testid="stMultiSelectTagsContainer"]) {{
        height: auto !important;
        min-height: 42px !important;
        max-height: 168px !important;
        align-items: center !important;
        padding: 4px 6px !important;
        box-sizing: border-box !important;
    }}
    [data-baseweb="select"] > div > div,
    [data-testid="stMultiSelectTagsContainer"] {{
        flex-wrap: wrap !important;
        align-items: center !important;
        gap: 6px !important;
        overflow-y: auto !important;
        overflow-x: hidden !important;
        padding: 2px 4px !important;
    }}
    [data-testid="stMultiSelectTagsContainer"] [data-tag] {{
        margin: 0 !important;
    }}

    /* Main Content Primary Action Buttons */
    [data-testid="stMain"] .stButton > button[data-testid="stBaseButton-primary"],
    [data-testid="stMain"] .stButton > button[kind="primary"],
    .main .stButton > button[kind="primary"] {{
        background: linear-gradient(135deg, #10B981, #059669) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 9px !important;
        font-weight: 600 !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease !important;
    }}
    [data-testid="stMain"] .stButton > button[data-testid="stBaseButton-primary"]:hover,
    [data-testid="stMain"] .stButton > button[kind="primary"]:hover,
    .main .stButton > button[kind="primary"]:hover {{
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 14px rgba(16, 185, 129, 0.36) !important;
    }}

    /* Tabs (Streamlit 1.59+ React Aria + legacy BaseWeb) */
    [data-testid="stTabs"] [role="tablist"],
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px !important;
        background: transparent !important;
        flex-wrap: wrap !important;
        border-bottom: 1px solid var(--apex-divider) !important;
        box-shadow: none !important;
        padding: 2px 0 10px 0 !important;
        margin-bottom: 6px !important;
    }}
    [data-testid="stTabs"] [data-testid="stTab"],
    [data-testid="stTabs"] [role="tab"],
    .stTabs [data-baseweb="tab"] {{
        background: rgba(15, 23, 42, 0.045) !important;
        color: #475569 !important;
        border-radius: 9px !important;
        border: 1px solid rgba(15, 23, 42, 0.09) !important;
        padding: 7px 16px !important;
        height: auto !important;
        min-height: 36px !important;
        font-weight: 600 !important;
        transition: background-color 0.16s ease, border-color 0.16s ease, color 0.16s ease, box-shadow 0.16s ease !important;
    }}
    [data-testid="stTabs"] [data-testid="stTab"]:hover,
    [data-testid="stTabs"] [role="tab"]:hover,
    .stTabs [data-baseweb="tab"]:hover {{
        background: rgba(15, 23, 42, 0.08) !important;
        color: #0F172A !important;
    }}
    [data-testid="stTabs"] [data-testid="stTab"]:is([aria-selected="true"], [data-selected="true"], [data-selected]),
    [data-testid="stTabs"] [role="tab"]:is([aria-selected="true"], [data-selected="true"], [data-selected]),
    .stTabs [data-baseweb="tab"][aria-selected="true"] {{
        background: #10B981 !important;
        color: #FFFFFF !important;
        border-color: #10B981 !important;
        box-shadow: 0 2px 8px rgba(16, 185, 129, 0.24) !important;
    }}
    [data-testid="stTabs"] [data-testid="stTab"] p,
    [data-testid="stTabs"] [data-testid="stTab"] span,
    [data-testid="stTabs"] [data-testid="stTab"] [data-testid="stIconMaterial"],
    [data-testid="stTabs"] [role="tab"] p,
    [data-testid="stTabs"] [role="tab"] span,
    [data-testid="stTabs"] [role="tab"] [data-testid="stIconMaterial"],
    .stTabs [data-baseweb="tab"] p,
    .stTabs [data-baseweb="tab"] span {{
        color: inherit !important;
    }}
    [data-testid="stTabs"] .react-aria-SelectionIndicator,
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] {{
        display: none !important;
    }}

    /* Metric Cards — uniform height & clean value sizing */
    div[data-testid="stMetric"],
    div[data-testid="metric-container"] {{
        background: var(--apex-surface);
        border: 1px solid var(--apex-card-border);
        border-radius: 12px;
        padding: 14px 16px;
        box-shadow: var(--apex-shadow);
        min-height: 102px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        transition: box-shadow 0.2s ease;
    }}
    div[data-testid="stMetricValue"] {{
        font-size: 1.55rem !important;
        line-height: 1.25 !important;
    }}
    div[data-testid="stMetric"]:hover,
    div[data-testid="metric-container"]:hover {{
        box-shadow: 0 4px 16px rgba(16, 185, 129, 0.14);
    }}

    /* DataFrames & Alerts */
    .stDataFrame {{ border-radius: 10px; overflow: hidden; }}
    .stAlert {{ border-radius: 10px; }}

    /* AI Suggestion Box (inline HTML & keyed Streamlit container) */
    .ai-suggestion-box,
    [class*="st-key-ai_box_"] {{
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.11), rgba(5, 150, 105, 0.04));
        border: 1px solid var(--apex-accent-border);
        border-left: 4px solid #10B981;
        border-radius: 10px;
        padding: 14px 18px;
        margin: 10px 0;
        color: var(--apex-text);
    }}
    .ai-suggestion-box .ai-header,
    [class*="st-key-ai_box_"] .ai-header {{
        font-weight: 700;
        color: var(--apex-accent-strong) !important;
        font-size: 0.9rem;
        margin-bottom: 6px;
    }}

    /* Badges */
    .badge-green {{
        background: #059669;
        color: #FFFFFF !important;
        border-radius: 20px;
        padding: 4px 12px;
        font-size: 0.76rem;
        font-weight: 600;
        display: inline-block;
    }}

    /* ════ CONTAINER-AWARE RESPONSIVE LAYOUTS (SPLIT-SCREEN, TABLET & MOBILE) ════ */
    @container apex-main (max-width: 900px) {{
        .apex-showcase-pair {{
            grid-template-columns: 1fr !important;
            align-items: start !important;
        }}
        .apex-showcase-pair > .apex-panel {{
            height: auto !important;
        }}
        .apex-stepper {{
            grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
        }}
    }}

    @container apex-main (max-width: 720px) {{
        .apex-algo-grid {{
            grid-template-columns: 1fr !important;
        }}
        .apex-algo-group.span-2 {{
            grid-column: span 1 !important;
        }}
    }}

    @container apex-main (max-width: 580px) {{
        [data-testid="stHorizontalBlock"]:has(.apex-module-card) {{
            flex-wrap: wrap !important;
            gap: 14px !important;
        }}
        [data-testid="stHorizontalBlock"]:has(.apex-module-card) > [data-testid="stColumn"] {{
            flex: 1 1 100% !important;
            min-width: 100% !important;
            width: 100% !important;
        }}
        .apex-module-card {{
            min-height: 0 !important;
            padding: 14px 16px !important;
        }}
        .apex-panel {{
            padding: 14px 15px !important;
            border-radius: 13px !important;
        }}
        .apex-panel-header {{
            padding-bottom: 10px !important;
            margin-bottom: 10px !important;
        }}
        .apex-algo-group {{
            padding: 11px 12px !important;
        }}
    }}

    @container apex-main (max-width: 440px) {{
        .apex-journey-wrap {{
            padding: 12px 14px !important;
        }}
        .apex-stepper {{
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
            gap: 6px !important;
        }}
        .apex-wf-list,
        .apex-ai-list {{
            gap: 6px !important;
        }}
        .apex-wf-row {{
            flex-direction: column !important;
            align-items: flex-start !important;
            justify-content: center !important;
            gap: 5px !important;
            padding: 8px 10px !important;
        }}
        .apex-wf-left {{
            flex: 0 0 auto !important;
            width: 100% !important;
            min-width: 0 !important;
            align-items: flex-start !important;
            gap: 9px !important;
        }}
        .apex-wf-idx {{
            margin-top: 1px !important;
        }}
        .apex-wf-tag {{
            margin-left: 33px !important;
            font-size: 0.66rem !important;
            padding: 2px 8px !important;
        }}
        .apex-ai-item {{
            align-items: flex-start !important;
            padding: 8px 10px !important;
            gap: 9px !important;
        }}
        .apex-ai-check {{
            margin-top: 1px !important;
        }}
        .apex-chip {{
            font-size: 0.72rem !important;
            padding: 3px 8px !important;
            white-space: normal !important;
        }}
    }}

    /* Viewport-level fallbacks & Sidebar responsive behavior */
    @media (max-width: 1180px) {{
        .apex-stepper {{
            grid-template-columns: repeat(3, minmax(0, 1fr));
        }}
    }}

    @media (max-width: 900px) {{
        .apex-showcase-pair {{
            grid-template-columns: 1fr;
            align-items: start;
        }}
        .apex-showcase-pair > .apex-panel {{
            height: auto;
        }}
    }}

    @media (max-width: 1024px) and (min-width: 769px) {{
        {_SB_OPEN} {{
            width: 244px !important;
            min-width: 244px !important;
            max-width: 244px !important;
            flex-basis: 244px !important;
        }}
        {_SB_CLOSED} {{
            width: 68px !important;
            min-width: 68px !important;
            max-width: 68px !important;
            flex-basis: 68px !important;
        }}
        .stApp:has(section[data-testid="stSidebar"][data-collapsed="true"]) [data-testid="stExpandSidebarButton"] {{
            left: 19px !important;
        }}
    }}

    @media (max-width: 768px) {{
        .apex-algo-grid {{
            grid-template-columns: 1fr;
        }}
        .apex-algo-group.span-2 {{
            grid-column: span 1;
        }}

        /* Compact mobile heading scale */
        [data-testid="stMain"] h1 {{
            font-size: 1.30rem !important;
            line-height: 1.28 !important;
        }}
        [data-testid="stMain"] h2 {{
            font-size: 1.06rem !important;
        }}
        [data-testid="stMain"] h3 {{
            font-size: 0.95rem !important;
        }}
        .apex-hero-wordmark {{
            font-size: 2.05rem !important;
        }}

        /* Collapsed on mobile: slim 54px fixed left icon rail */
        {_SB_CLOSED} {{
            position: fixed !important;
            top: 0 !important;
            left: 0 !important;
            bottom: 0 !important;
            height: 100vh !important;
            height: 100dvh !important;
            width: 54px !important;
            min-width: 54px !important;
            max-width: 54px !important;
            flex-basis: 54px !important;
            z-index: 999990 !important;
            box-shadow: 2px 0 10px rgba(15, 23, 42, 0.06) !important;
        }}
        {_SB_CLOSED} [data-testid="stSidebarContent"] {{
            padding: 0 4px 12px 4px !important;
            overflow-x: hidden !important;
            overflow-y: auto !important;
        }}
        {_SB_CLOSED} .stButton button {{
            width: 38px !important;
            min-width: 38px !important;
            max-width: 38px !important;
            height: 37px !important;
            min-height: 37px !important;
            border-radius: 10px !important;
        }}
        {_SB_CLOSED} .st-key-sb_brand_home.st-key-sb_brand_home button::before {{
            width: 28px;
            height: 23px;
        }}
        {_SB_CLOSED} .stButton button [data-testid="stIconMaterial"] {{
            font-size: 19px !important;
        }}
        {_SB_CLOSED} .stButton button::after,
        {_SB_CLOSED} [data-testid="stSidebarCollapseButton"] button::after,
        .stApp:has(section[data-testid="stSidebar"][data-collapsed="true"]) [data-testid="stExpandSidebarButton"]::after {{
            display: none !important;
        }}
        .stApp:has(section[data-testid="stSidebar"][data-collapsed="true"]) [data-testid="stExpandSidebarButton"] {{
            left: 12px !important;
        }}

        /* Expanded on mobile: smooth overlay drawer with dimmed backdrop */
        {_SB_OPEN} {{
            position: fixed !important;
            top: 0 !important;
            left: 0 !important;
            bottom: 0 !important;
            height: 100vh !important;
            height: 100dvh !important;
            width: min(268px, 82vw) !important;
            min-width: min(268px, 82vw) !important;
            max-width: min(268px, 82vw) !important;
            flex-basis: min(268px, 82vw) !important;
            z-index: 999995 !important;
            box-shadow: 0 0 0 100vmax rgba(15, 23, 42, 0.50), 6px 0 28px rgba(0, 0, 0, 0.28) !important;
        }}

        /* Tag-agnostic strict 54px left clearance for mobile main area (works on Streamlit 1.65 & 1.69+) */
        [data-testid="stMain"],
        section.main {{
            margin-left: 54px !important;
            padding-left: 0 !important;
            width: calc(100vw - 54px) !important;
            max-width: calc(100vw - 54px) !important;
            box-sizing: border-box !important;
            overflow-x: hidden !important;
        }}

        [data-testid="stMainBlockContainer"],
        .main .block-container,
        .block-container {{
            width: 100% !important;
            max-width: 100% !important;
            padding-left: 14px !important;
            padding-right: 14px !important;
            padding-top: 0.9rem !important;
            padding-bottom: 1.5rem !important;
            box-sizing: border-box !important;
        }}
    }}

    @media (max-width: 500px) {{
        .apex-stepper {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 6px;
        }}
        .apex-panel {{
            padding: 14px 15px;
            border-radius: 13px;
        }}
        .apex-panel-header {{
            padding-bottom: 10px;
            margin-bottom: 10px;
        }}
        .apex-wf-list,
        .apex-ai-list {{
            gap: 6px;
        }}
        .apex-wf-row {{
            flex-direction: column;
            align-items: flex-start;
            justify-content: center;
            gap: 5px;
            padding: 8px 10px;
        }}
        .apex-wf-left {{
            flex: 0 0 auto;
            width: 100%;
            min-width: 0;
            align-items: flex-start;
            gap: 9px;
        }}
        .apex-wf-idx {{
            margin-top: 1px;
        }}
        .apex-wf-tag {{
            margin-left: 33px;
            font-size: 0.66rem;
            padding: 2px 8px;
        }}
        .apex-ai-item {{
            align-items: flex-start;
            padding: 8px 10px;
            gap: 9px;
        }}
        .apex-ai-check {{
            margin-top: 1px;
        }}
    }}

    {dark_overrides}
    </style>
    """


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _render_brand_block(is_dark: bool) -> None:
    """
    Render the clickable SVG brand header (navigates to Home without losing session state).
    - Expanded: clean horizontal bar aligned with the calm collapse button (SVG mark + ApexML + tagline).
    - Collapsed: pure borderless SVG mark centered cleanly in the icon rail.
    """
    st.button(
        "**Apex**:primary[**ML**]",
        key="sb_brand_home",
        type="secondary",
        width="stretch",
        on_click=_select_page,
        args=("Home",),
    )


def _render_status_block() -> None:
    """Render live pipeline status (dataset + trained models) for both expanded and rail modes."""
    df = st.session_state.get("df")
    file_name = st.session_state.get("file_name") or "Dataset"
    bundles = st.session_state.get("model_bundles") or {}
    trained = st.session_state.get("trained_models") or {}
    if bundles:
        n_models = len(bundles)
    elif trained:
        n_models = len(trained)
    elif st.session_state.get("final_bundle") is not None:
        n_models = 1
    else:
        n_models = 0

    if df is not None:
        rows, cols = df.shape
        ds_dot = "sb-dot-ready"
        ds_val_cls = "sb-status-val is-ready"
        ds_label = f"{escape(str(file_name))} · {rows:,}×{cols}"
        ds_tooltip = f"Dataset loaded: {escape(str(file_name))} ({rows:,} rows × {cols} cols)"
        ds_short = "OK"
    else:
        ds_dot = "sb-dot-idle"
        ds_val_cls = "sb-status-val"
        ds_label = "No dataset loaded"
        ds_tooltip = "No dataset loaded yet"
        ds_short = "—"

    if n_models > 0:
        m_dot = "sb-dot-ready"
        m_val_cls = "sb-status-val is-ready"
        m_label = f"{n_models} model{'s' if n_models != 1 else ''} trained"
        m_tooltip = f"{n_models} trained model(s) ready"
    else:
        m_dot = "sb-dot-idle"
        m_val_cls = "sb-status-val"
        m_label = "No models trained"
        m_tooltip = "No models trained yet"

    st.html(
        f"""
        <div class="sb-status-full">
            <div class="sb-status-row" title="{ds_tooltip}">
                <span class="sb-dot {ds_dot}"></span>
                <span class="{ds_val_cls}">{ds_label}</span>
            </div>
            <div class="sb-status-row" title="{m_tooltip}">
                <span class="sb-dot {m_dot}"></span>
                <span class="{m_val_cls}">{m_label}</span>
            </div>
        </div>
        <div class="sb-status-mini">
            <div class="sb-mini-pill" title="{ds_tooltip}">
                <span class="sb-dot {ds_dot}"></span>
                <span>{ds_short}</span>
            </div>
            <div class="sb-mini-pill" title="{m_tooltip}">
                <span class="sb-dot {m_dot}"></span>
                <span>{n_models}</span>
            </div>
        </div>
        """
    )


# ─── Main Render ──────────────────────────────────────────────────────────────

def render_sidebar() -> str:
    """
    Render the responsive collapsible icon-rail sidebar and inject theme styles.
    Returns the currently active page key.
    """
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "Home"
    if "theme" not in st.session_state:
        st.session_state["theme"] = "Light"

    is_dark = st.session_state["theme"] == "Dark"
    st.html(_build_styles(is_dark))

    current = st.session_state["current_page"]

    with st.sidebar:
        _render_brand_block(is_dark)

        st.html('<hr class="sb-divider sb-divider-top">')
        st.html('<div class="sb-section-label">Workspace</div>')

        for slug, icon, label, _tooltip, page_key in NAV_ITEMS:
            is_active = page_key == current
            st.button(
                label,
                key=f"nav_{slug}",
                icon=icon,
                type="primary" if is_active else "secondary",
                width="stretch",
                on_click=_select_page,
                args=(page_key,),
            )

        st.html('<hr class="sb-divider sb-divider-bottom">')
        _render_status_block()

        theme_icon = ":material/light_mode:" if is_dark else ":material/dark_mode:"
        theme_label = "Light Mode" if is_dark else "Dark Mode"
        st.button(
            theme_label,
            key="sb_theme_toggle",
            icon=theme_icon,
            type="tertiary",
            width="stretch",
            on_click=_toggle_theme,
        )

    return st.session_state["current_page"]
