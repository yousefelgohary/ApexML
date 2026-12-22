"""
components/ai_suggestion.py
Reusable AI Suggestion panel that calls Gemini and renders a styled suggestion box
with crisp vector icons.
"""

import hashlib
import inspect
import streamlit as st
from utils.llm_utils import get_ai_suggestion
from utils.ui_helpers import svg_icon

_CONTAINER_SUPPORTS_KEY = "key" in inspect.signature(st.container).parameters


def render_ai_suggestion(context: str, title: str = "AI Smart Suggestion",
                          expanded: bool = True, key: str = None,
                          auto_load: bool = False):
    """
    Render a styled AI suggestion block.
    """
    ctx_hash = hashlib.md5(context.encode("utf-8")).hexdigest()[:12]
    cache_key = f"ai_cache_{ctx_hash}"
    btn_base = key or f"ai_btn_{ctx_hash}"

    clean_title = title.replace("🤖 ", "").replace("🤖", "").strip()

    with st.expander(clean_title, expanded=expanded, icon=":material/auto_awesome:"):
        has_cached = cache_key in st.session_state

        if not has_cached and not auto_load:
            st.caption("Generate tailored AI recommendations grounded in current column and dataset statistics.")
            if st.button("Generate AI Recommendation", key=f"gen_{btn_base}", icon=":material/auto_awesome:"):
                with st.spinner("Generating AI suggestion..."):
                    st.session_state[cache_key] = get_ai_suggestion(context)
                has_cached = True
        else:
            col1, col2 = st.columns([4, 2])
            with col2:
                refresh = st.button("Refresh", key=f"ref_{btn_base}", icon=":material/refresh:", help="Regenerate AI suggestion")
            if not has_cached or refresh:
                with st.spinner("Generating AI suggestion..."):
                    st.session_state[cache_key] = get_ai_suggestion(context)
                has_cached = True

        if has_cached:
            suggestion = st.session_state[cache_key]
            container_kwargs = {"key": f"ai_box_{btn_base}"} if _CONTAINER_SUPPORTS_KEY else {"border": True}
            with st.container(**container_kwargs):
                st.markdown(
                    f"""
                    <div class="ai-header" style="display:flex;align-items:center;gap:7px;">
                        {svg_icon("sparkles", size=16)}
                        <span>Gemini AI Recommendation</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.markdown(suggestion)


def render_inline_suggestion(text: str):
    """Render a compact inline AI suggestion (no expander)."""
    st.html(
        f"""
        <div class="ai-suggestion-box">
            <div class="ai-header" style="display:flex;align-items:center;gap:7px;">
                {svg_icon("sparkles", size=16)}
                <span>AI Suggestion</span>
            </div>
            <div style="font-size: 0.88rem; line-height: 1.55;">{text}</div>
        </div>
        """
    )
