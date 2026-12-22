"""
utils/ui_helpers.py
Lightweight UI helpers for fast lazy tab rendering, cached asset loading,
unified Light/Dark Plotly chart theming, and crisp Lucide-style inline SVG icons
(Vercel / Supabase / LangSmith aesthetic).
"""

import base64
import inspect
from pathlib import Path
import streamlit as st

# Detect once at import time whether installed Streamlit supports dynamic tabs (1.55+)
_TABS_SUPPORTS_ON_CHANGE = "on_change" in inspect.signature(st.tabs).parameters


# ─── Crisp Lucide-style SVG Icons (stroke=currentColor, 1.85px stroke) ───────

_SVG_ICONS = {
    "database": (
        '<ellipse cx="12" cy="5" rx="9" ry="3"/>'
        '<path d="M3 5v14a9 3 0 0 0 18 0V5"/>'
        '<path d="M3 12a9 3 0 0 0 18 0"/>'
    ),
    "sliders": (
        '<line x1="21" x2="14" y1="4" y2="4"/><line x1="10" x2="3" y1="4" y2="4"/>'
        '<line x1="21" x2="12" y1="12" y2="12"/><line x1="8" x2="3" y1="12" y2="12"/>'
        '<line x1="21" x2="16" y1="20" y2="20"/><line x1="12" x2="3" y1="20" y2="20"/>'
        '<line x1="14" x2="14" y1="2" y2="6"/><line x1="8" x2="8" y1="10" y2="14"/>'
        '<line x1="16" x2="16" y1="18" y2="22"/>'
    ),
    "activity": (
        '<path d="M3 3v18h18"/>'
        '<path d="m19 9-5 5-4-4-3 3"/>'
    ),
    "cpu": (
        '<rect width="16" height="16" x="4" y="4" rx="2"/>'
        '<rect width="6" height="6" x="9" y="9" rx="1"/>'
        '<path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/>'
        '<path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/>'
    ),
    "award": (
        '<path d="m15.477 12.89 1.515 8.526a.5.5 0 0 1-.81.47l-3.58-2.687a1 1 0 0 0-1.197 0l-3.586 2.686a.5.5 0 0 1-.81-.469l1.514-8.526"/>'
        '<circle cx="12" cy="8" r="6"/>'
    ),
    "zap": (
        '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/>'
    ),
    "compass": (
        '<circle cx="12" cy="12" r="10"/>'
        '<polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>'
    ),
    "sparkles": (
        '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>'
        '<path d="M20 3v4"/><path d="M22 5h-4"/>'
    ),
    "layers": (
        '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/>'
        '<path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/>'
        '<path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>'
    ),
    "check": (
        '<path d="M20 6 9 17l-5-5"/>'
    ),
    "shield": (
        '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>'
        '<path d="m9 12 2 2 4-4"/>'
    ),
    "git_branch": (
        '<line x1="6" x2="6" y1="3" y2="15"/>'
        '<circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/>'
        '<path d="M18 9a9 9 0 0 1-9 9"/>'
    ),
}


_SVG_ICON_STROKE_WIDTHS = {
    "check": 2.5,
}


@st.cache_data(show_spinner=False)
def get_svg_icon_css() -> str:
    """
    Build CSS mask-image rules for all Lucide icons so icons render via pure HTML
    <span> elements (100% compatible with st.html / DOMPurify) while inheriting
    currentColor cleanly across Light and Dark themes.
    """
    rules = [
        ".apex-ico {"
        " display: inline-block;"
        " flex-shrink: 0;"
        " background-color: currentColor;"
        " -webkit-mask-repeat: no-repeat;"
        " mask-repeat: no-repeat;"
        " -webkit-mask-position: center;"
        " mask-position: center;"
        " -webkit-mask-size: contain;"
        " mask-size: contain;"
        "}"
    ]
    for icon_name, body in _SVG_ICONS.items():
        sw = _SVG_ICON_STROKE_WIDTHS.get(icon_name, 1.95)
        svg_doc = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
            f'fill="none" stroke="#000" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{body}</svg>'
        )
        b64 = base64.b64encode(svg_doc.encode("utf-8")).decode("ascii")
        uri = f'url("data:image/svg+xml;base64,{b64}")'
        rules.append(
            f".apex-ico-{icon_name} {{"
            f" -webkit-mask-image: {uri};"
            f" mask-image: {uri};"
            f"}}"
        )
    return "\n".join(rules)


def svg_icon(name: str, size: int = 18, stroke_width: float = 1.9) -> str:
    """Return a crisp, DOMPurify-safe Lucide-style icon span inheriting currentColor."""
    safe_name = name if name in _SVG_ICONS else "sparkles"
    return (
        f'<span class="apex-ico apex-ico-{safe_name}" '
        f'style="width:{size}px;height:{size}px;" aria-hidden="true"></span>'
    )


def is_dark_mode() -> bool:
    """Return True if the active ApexML theme is Dark."""
    return st.session_state.get("theme", "Light") == "Dark"


def lazy_tabs(labels: list[str], key: str):
    """
    Create Streamlit tabs that only execute the active tab's body on Streamlit >= 1.55.
    Falls back cleanly to standard tabs on older Streamlit versions.

    Returns:
        list[tuple[TabContainer, bool]]: Pairs of (tab_container, is_open).
    """
    if _TABS_SUPPORTS_ON_CHANGE:
        tabs = st.tabs(labels, on_change="rerun", key=key)
        return [(tab, bool(tab.open)) for tab in tabs]

    tabs = st.tabs(labels)
    return [(tab, True) for tab in tabs]


@st.cache_data(show_spinner=False)
def _read_image_b64(path_str: str, mtime_ns: int) -> str:
    return base64.b64encode(Path(path_str).read_bytes()).decode("ascii")


def get_image_base64(path_str: str) -> str:
    """Read an image file and cache its base64 string, auto-invalidating on file updates."""
    p = Path(path_str)
    if not p.exists():
        return ""
    return _read_image_b64(path_str, p.stat().st_mtime_ns)


def apply_chart_theme(fig):
    """
    Apply unified Light/Dark Plotly styling to any go.Figure so charts blend
    natively into the active ApexML theme without harsh white boxes, invisible
    annotations, or light hover tooltips in Dark Mode.
    """
    if fig is None:
        return fig

    dark = is_dark_mode()
    if dark:
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#151F32",
            plot_bgcolor="#151F32",
            font=dict(color="#E2E8F0", family="Inter, -apple-system, sans-serif"),
            title=dict(font=dict(color="#F8FAFC")),
            legend=dict(
                font=dict(color="#CBD5E1"),
                title=dict(font=dict(color="#E2E8F0")),
                bgcolor="rgba(0,0,0,0)",
            ),
            hoverlabel=dict(
                bgcolor="#1E293B",
                bordercolor="rgba(148,163,184,0.35)",
                font=dict(color="#F8FAFC", family="Inter, -apple-system, sans-serif"),
            ),
            modebar=dict(
                bgcolor="rgba(15,23,42,0.72)",
                color="#94A3B8",
                activecolor="#34D399",
            ),
            coloraxis_colorbar=dict(
                tickfont=dict(color="#CBD5E1"),
                title_font=dict(color="#E2E8F0"),
            ),
        )
        fig.update_xaxes(
            gridcolor="rgba(148,163,184,0.14)",
            zerolinecolor="rgba(148,163,184,0.22)",
            tickfont=dict(color="#CBD5E1"),
            title_font=dict(color="#E2E8F0"),
        )
        fig.update_yaxes(
            gridcolor="rgba(148,163,184,0.14)",
            zerolinecolor="rgba(148,163,184,0.22)",
            tickfont=dict(color="#CBD5E1"),
            title_font=dict(color="#E2E8F0"),
        )
        if fig.layout.annotations:
            for ann in fig.layout.annotations:
                ann.font = dict(color="#E2E8F0", size=getattr(ann.font, "size", None) or 13)
        for trace in fig.data:
            t_type = getattr(trace, "type", "")
            if t_type == "indicator":
                if getattr(trace, "number", None) is not None:
                    trace.number.font = dict(size=26, color="#F8FAFC")
                if getattr(trace, "title", None) is not None:
                    trace.title.font = dict(size=13, color="#CBD5E1")
                if getattr(trace, "gauge", None) is not None:
                    trace.gauge.bgcolor = "#1E293B"
                    trace.gauge.bordercolor = "rgba(148,163,184,0.22)"
                    if trace.gauge.threshold and trace.gauge.threshold.line:
                        trace.gauge.threshold.line.color = "#F8FAFC"
                    if trace.gauge.axis:
                        trace.gauge.axis.tickfont = dict(color="#94A3B8")
            elif t_type == "scatter":
                if getattr(trace, "line", None) is not None and trace.line.color in ("#0F172A", "black"):
                    trace.line.color = "#38BDF8"
                if getattr(trace, "marker", None) is not None and trace.marker.color in ("#0F172A", "black"):
                    trace.marker.color = "#38BDF8"
            elif t_type == "bar":
                if getattr(trace, "text", None) is not None:
                    trace.textfont = dict(color="#E2E8F0")
            elif t_type == "pie":
                trace.textfont = dict(color="#F8FAFC")
            elif t_type == "heatmap":
                if getattr(trace, "colorbar", None) is not None:
                    trace.colorbar.tickfont = dict(color="#CBD5E1")
                    trace.colorbar.title = dict(font=dict(color="#E2E8F0"))
    else:
        fig.update_layout(
            template="plotly_white",
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(color="#0F172A", family="Inter, -apple-system, sans-serif"),
            title=dict(font=dict(color="#0F172A")),
            hoverlabel=dict(
                bgcolor="#FFFFFF",
                bordercolor="#CBD5E1",
                font=dict(color="#0F172A", family="Inter, -apple-system, sans-serif"),
            ),
            modebar=dict(
                bgcolor="rgba(255,255,255,0.85)",
                color="#64748B",
                activecolor="#10B981",
            ),
        )
        fig.update_xaxes(
            gridcolor="rgba(15,23,42,0.08)",
            zerolinecolor="rgba(15,23,42,0.14)",
            tickfont=dict(color="#334155"),
            title_font=dict(color="#0F172A"),
        )
        fig.update_yaxes(
            gridcolor="rgba(15,23,42,0.08)",
            zerolinecolor="rgba(15,23,42,0.14)",
            tickfont=dict(color="#334155"),
            title_font=dict(color="#0F172A"),
        )
        if fig.layout.annotations:
            for ann in fig.layout.annotations:
                ann.font = dict(color="#0F172A", size=getattr(ann.font, "size", None) or 13)

    return fig
