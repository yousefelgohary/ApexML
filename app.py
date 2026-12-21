"""
app.py — ApexML Main Entry Point
Renders the responsive collapsible sidebar, guided Home user journey with
crisp Lucide-style vector icons, equal-height showcase panels, and routes cleanly
to each pipeline page while preserving the full leakage-safe & competition ML state.
"""

import copy
from pathlib import Path
import threading
import streamlit as st

_LOGO_PATH = str(Path(__file__).parent / "assets" / "ApexML_Logo.png")

# ── Page Config (must be the FIRST Streamlit command) ─────────────────────────
st.set_page_config(
    page_title="ApexML — Elevating Data. Maximizing Metrics.",
    page_icon=_LOGO_PATH if Path(_LOGO_PATH).exists() else ":material/analytics:",
    layout="wide",
    initial_sidebar_state="auto",
    menu_items={
        "About": "**ApexML** v1.0 | Enterprise-Grade ML Dashboard | Powered by Gemini AI",
    },
)

# ── Imports ───────────────────────────────────────────────────────────────────
from components.sidebar import render_sidebar, DARK_LOGO_SVG
from utils.ui_helpers import get_image_base64, svg_icon


@st.cache_resource(show_spinner=False)
def _prewarm_core_libraries() -> bool:
    """Silently pre-import core data libraries once per server boot."""
    def _warm():
        for mod in ("pandas", "numpy"):
            try:
                __import__(mod)
            except Exception:
                pass
    threading.Thread(target=_warm, daemon=True).start()
    return True


# ── Session State Initialization ──────────────────────────────────────────────
def init_session_state():
    defaults = {
        "df": None,
        "df_original": None,
        "file_name": None,
        "file_signature": None,
        "preprocessing_log": [],
        "label_encoders": {},
        "ordinal_encoders": {},
        "fitted_scalers": {},
        "trained_models": {},
        "train_test_data": None,
        "eval_results": [],
        "eval_task_type": "classification",
        "selected_models": [],
        "task_type": "Classification",
        "target_col": None,
        "sidebar_open": True,
        "theme": "Light",
        "current_page": "Home",
        # Final-project leakage-safe & competition ML state
        "dataset_setup": None,
        "pipeline_config": None,
        "feature_recipe": [],
        "model_params": {},
        "training_mode": "Standard Benchmark",
        "primary_metric": None,
        "model_results": None,
        "model_bundles": {},
        "model_details": {},
        "split_data_safe": None,
        "final_bundle": None,
        "competition_run": None,
        "predictions_10": None,
        "last_doctor_score": None,
        "best_model_name": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = copy.deepcopy(val)


def _go_to(page_key: str) -> None:
    st.session_state["current_page"] = page_key


def _render_live_journey_bar() -> tuple[str, str]:
    """
    Render a live 6-step ML pipeline progress bar reflecting actual session state.
    Returns (next_step_cta_label, next_step_page_key).
    """
    has_df = st.session_state.get("df") is not None
    has_prep = bool(st.session_state.get("preprocessing_log")) or st.session_state.get("pipeline_config") is not None
    has_setup = st.session_state.get("dataset_setup") is not None
    has_models = bool(st.session_state.get("model_bundles")) or st.session_state.get("final_bundle") is not None
    has_eval = st.session_state.get("model_results") is not None
    has_pred = st.session_state.get("predictions_10") is not None

    steps = [
        ("01", "Upload",     "CSV / Excel",   has_df,                                                            "Dataset Overview & Validation"),
        ("02", "Preprocess", "Clean Data",    has_df and (has_prep or has_setup or has_models),                  "Smart Preprocessing & Cleaning"),
        ("03", "Explore",    "EDA & Scale",   has_df and (bool(st.session_state.get("feature_recipe")) or has_setup or has_models), "Feature Engineering & EDA"),
        ("04", "Train",      "ML Studio",     has_models,                                                        "Machine Learning Studio"),
        ("05", "Evaluate",   "Holdout & CV",  has_eval,                                                          "Model Evaluation & Leaderboard"),
        ("06", "Predict",    "Predictions",   has_pred,                                                          "Inference / Prediction"),
    ]

    completed_count = sum(1 for s in steps if s[3])
    next_idx = next((idx for idx, s in enumerate(steps) if not s[3]), 5)
    check_svg = svg_icon("check", size=13, stroke_width=2.6)

    step_cards_html = []
    for idx, (num, name, sub, done, _page) in enumerate(steps):
        cls = "is-done" if done else ("is-next" if idx == next_idx else "")
        badge_inner = check_svg if done else num
        step_cards_html.append(
            f'<div class="apex-step-item {cls}">'
            f'  <span class="apex-step-num">{badge_inner}</span>'
            f'  <div class="apex-step-meta">'
            f'    <span class="apex-step-name">{name}</span>'
            f'    <span class="apex-step-sub">{sub}</span>'
            f'  </div>'
            f'</div>'
        )

    progress_text = f"{completed_count}/6 stages completed" if completed_count > 0 else "Ready to start · Step 01"
    st.markdown(
        f"""
        <div class="apex-journey-wrap">
            <div class="apex-journey-header">
                <span class="apex-journey-eyebrow">End-to-End ML User Journey</span>
                <span class="apex-journey-progress-pill">{progress_text}</span>
            </div>
            <div class="apex-stepper">
                {''.join(step_cards_html)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    next_label_map = {
        0: "Start: Upload Dataset",
        1: "Continue: Smart Preprocessing",
        2: "Continue: Feature Eng. & EDA",
        3: "Continue: Train in ML Studio",
        4: "Continue: View Evaluation",
        5: "Continue: Run Live Inference",
    }
    return next_label_map[next_idx], steps[next_idx][4]


def _render_showcase_sections() -> None:
    """
    Render the professionally divided bottom showcase:
    1) Equal-height 2-column CSS Grid (Getting Started + AI-Powered Features)
    2) Full-width categorized Supported Algorithms Matrix
    All icons use crisp Lucide-style inline SVGs (Vercel / Supabase / LangSmith style).
    """
    workflow_steps = [
        ("01", "Upload your dataset",  "CSV or Excel schema & quality scan",       "Dataset Overview"),
        ("02", "Clean & configure",    "Column-by-column cleaning & safe pipeline","Smart Preprocessing"),
        ("03", "Explore & engineer",   "Interactive EDA charts & feature recipes", "Feature Eng. & EDA"),
        ("04", "Train ML models",      "Standard benchmarks & Competition Boost",  "ML Studio"),
        ("05", "Compare & lock winner","Holdout + CV metrics, ROC & NN loss",      "Evaluation"),
        ("06", "Predict new data",     "Single, batch CSV & 10-case final test",   "Inference"),
    ]
    wf_rows = "".join(
        f'<div class="apex-wf-row">'
        f'  <div class="apex-wf-left">'
        f'    <span class="apex-wf-idx">{num}</span>'
        f'    <div class="apex-wf-text-wrap">'
        f'      <span class="apex-wf-text">{title}</span>'
        f'      <span class="apex-wf-sub">{sub}</span>'
        f'    </div>'
        f'  </div>'
        f'  <span class="apex-wf-tag">{module}</span>'
        f'</div>'
        for num, title, sub, module in workflow_steps
    )

    ai_capabilities = [
        ("Smart Imputation Strategy",    "Tailored missing-value strategies driven by skewness, dtype, and missing ratio."),
        ("Encoding Recommendations",     "Optimal One-Hot, Label, or Ordinal encoding guidance based on cardinality."),
        ("Scaler & Transform Advice",    "Outlier-aware Standard, MinMax, Robust scaling, and log1p guidance."),
        ("Leakage & Algorithm Guidance", "Automated target-leakage scanner plus data-backed starting model sets."),
        ("Column-Level Data Insights",   "Instant Gemini AI summaries highlighting anomalies, skew, and quality risks."),
    ]
    spark_sm = svg_icon("sparkles", size=14, stroke_width=2.0)
    ai_rows = "".join(
        f'<div class="apex-ai-item">'
        f'  <span class="apex-ai-check">{spark_sm}</span>'
        f'  <div>'
        f'    <div class="apex-ai-title">{title}</div>'
        f'    <div class="apex-ai-desc">{desc}</div>'
        f'  </div>'
        f'</div>'
        for title, desc in ai_capabilities
    )

    # Single CSS Grid container guarantees mathematically identical height for both panels
    st.markdown(
        f"""
        <div class="apex-showcase-pair">
            <div class="apex-panel">
                <div class="apex-panel-header">
                    <div class="apex-panel-title-wrap">
                        <div class="apex-panel-icon">{svg_icon("compass", size=19)}</div>
                        <div>
                            <div class="apex-panel-title">Getting Started</div>
                            <div class="apex-panel-subtitle">Follow the 6-stage pipeline from raw data to predictions</div>
                        </div>
                    </div>
                </div>
                <div class="apex-wf-list">{wf_rows}</div>
            </div>
            <div class="apex-panel">
                <div class="apex-panel-header">
                    <div class="apex-panel-title-wrap">
                        <div class="apex-panel-icon">{svg_icon("sparkles", size=19)}</div>
                        <div>
                            <div class="apex-panel-title">AI-Powered Features</div>
                            <div class="apex-panel-subtitle">Context-aware Gemini AI guidance embedded at every stage</div>
                        </div>
                    </div>
                </div>
                <div class="apex-ai-list">{ai_rows}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Full-width categorized Supported Algorithms Matrix
    algo_groups = [
        ("Classification",         ["Logistic Regression", "Naive Bayes", "Decision Tree", "Random Forest", "Extra Trees", "Gradient Boosting", "Hist Gradient Boosting", "AdaBoost", "KNN", "SVM", "XGBoost", "LightGBM", "Neural Network"]),
        ("Regression",             ["Linear Regression", "Polynomial", "Ridge", "Lasso", "ElasticNet", "Decision Tree", "Random Forest", "Extra Trees", "Gradient Boosting", "Hist Gradient Boosting", "AdaBoost", "KNN", "SVM", "XGBoost", "LightGBM", "Neural Network"]),
        ("Clustering",             ["K-Means", "Hierarchical", "DBSCAN"]),
        ("Dim. Reduction & Rules", ["PCA", "t-SNE", "Apriori Association Rules"]),
    ]
    groups_html = []
    for cat, algos in algo_groups:
        chips = "".join(f'<span class="apex-chip">{a}</span>' for a in algos)
        groups_html.append(
            f'<div class="apex-algo-group">'
            f'  <div class="apex-algo-group-head">'
            f'    <span class="apex-algo-cat">{cat}</span>'
            f'    <span class="apex-algo-count">{len(algos)} algorithms</span>'
            f'  </div>'
            f'  <div class="apex-chip-wrap">{chips}</div>'
            f'</div>'
        )

    st.markdown(
        f"""
        <div class="apex-panel">
            <div class="apex-panel-header">
                <div class="apex-panel-title-wrap">
                    <div class="apex-panel-icon">{svg_icon("layers", size=19)}</div>
                    <div>
                        <div class="apex-panel-title">Supported Algorithms</div>
                        <div class="apex-panel-subtitle">Leakage-safe supervised pipelines, Competition Boost ensembles, clustering &amp; dimensionality reduction</div>
                    </div>
                </div>
            </div>
            <div class="apex-algo-grid">{''.join(groups_html)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_home():
    """Home / landing page structured as a guided ML User Journey."""
    is_dark = st.session_state.get("theme") == "Dark"

    # ── Hero Header ──────────────────────────────────────────────────────────
    if is_dark:
        hero_logo = DARK_LOGO_SVG.replace('width="136" height="82"', 'width="210" height="126"')
    else:
        logo_b64 = get_image_base64(_LOGO_PATH)
        if logo_b64:
            hero_logo = (
                f'<img src="data:image/png;base64,{logo_b64}" alt="ApexML" '
                f'style="width: 204px; max-width: 66vw; height: auto; display: block; mix-blend-mode: multiply;" />'
            )
        else:
            hero_logo = '<h1 style="font-size:2.4rem;font-weight:800;margin:0;">Apex<span style="color:#10B981;">ML</span></h1>'

    st.markdown(
        f"""
        <div style="display:flex; flex-direction:column; align-items:center; text-align:center; margin-bottom: 4px;">
            <div style="display:inline-flex; align-items:center; justify-content:center; padding: 2px 10px;">
                {hero_logo}
            </div>
            <p class="apex-slogan" style="color:#10B981; font-style:italic;
               font-weight:700; font-size:0.98rem; margin:6px 0 4px 0;">
                Elevating Data. Maximizing Metrics.
            </p>
            <p style="color: var(--apex-text-muted); font-size: 0.90rem; max-width: 660px; margin: 0;">
                Interactive end-to-end machine learning workspace — upload, clean, explore, train leakage-safe pipelines, evaluate, and predict in one unified workflow.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Live 6-Step User Journey Stepper + Primary Next-Step CTA ────────────
    cta_label, cta_page = _render_live_journey_bar()

    c_left, c_mid, c_right = st.columns([2, 2, 2])
    with c_mid:
        st.button(
            cta_label,
            key="home_primary_cta",
            icon=":material/play_arrow:",
            type="primary",
            width="stretch",
            on_click=_go_to,
            args=(cta_page,),
        )

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # ── 6 Pipeline Modules Bento Grid (crisp Lucide SVG icons) ──────────────
    features = [
        ("STEP 01", "database", "Dataset Overview",       "Upload any CSV/Excel for instant metadata, quality reports, and column statistics.",                "Dataset Overview & Validation"),
        ("STEP 02", "sliders",  "Smart Preprocessing",    "Handle missing values, duplicates, outliers, encoding, and leakage-safe model pipelines.",          "Smart Preprocessing & Cleaning"),
        ("STEP 03", "activity", "Feature Eng. & EDA",     "Univariate, bivariate, and multivariate Plotly EDA with replayable feature recipes.",              "Feature Engineering & EDA"),
        ("STEP 04", "cpu",      "ML Studio",              "Benchmark 13+ algorithms, tune hyperparameters, or run Competition Boost for the final winner.",   "Machine Learning Studio"),
        ("STEP 05", "award",    "Evaluation Leaderboard", "Compare holdout + CV, overfitting gap, speed, neural net loss, and export the locked winner.",     "Model Evaluation & Leaderboard"),
        ("STEP 06", "zap",      "Inference",              "Single prediction, batch CSV scoring, and a dedicated 10-case final-test workflow.",               "Inference / Prediction"),
    ]

    for row_start in (0, 3):
        cols = st.columns(3)
        for offset in range(3):
            i = row_start + offset
            step_tag, icon_name, title, desc, target_page = features[i]
            with cols[offset]:
                st.markdown(
                    f"""
                    <div class="apex-module-card">
                        <div class="apex-module-top">
                            <span class="apex-module-icon">{svg_icon(icon_name, size=19)}</span>
                            <span class="apex-module-badge">{step_tag}</span>
                        </div>
                        <div class="apex-module-title">{title}</div>
                        <div class="apex-module-desc">{desc}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.button(
                    "Open Module",
                    key=f"home_open_{i}",
                    icon=":material/arrow_forward:",
                    width="stretch",
                    on_click=_go_to,
                    args=(target_page,),
                )
        if row_start == 0:
            st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

    # ── Structured Showcase (Getting Started · AI Features · Supported Algos) ─
    _render_showcase_sections()

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)
    st.markdown(
        "<div style='text-align:center; color: var(--apex-text-subtle); font-size: 0.80rem; "
        "padding-top: 12px; border-top: 1px solid var(--apex-divider);'>"
        "ApexML v1.0 · Built for ML Excellence"
        "</div>",
        unsafe_allow_html=True,
    )


# ── Page Router ───────────────────────────────────────────────────────────────
def main():
    _prewarm_core_libraries()
    init_session_state()

    page = render_sidebar()

    if page == "Home":
        render_home()
    elif page == "Dataset Overview & Validation":
        import pages.p1_dataset_overview as p1
        p1.render()
    elif page == "Smart Preprocessing & Cleaning":
        import pages.p2_preprocessing as p2
        p2.render()
    elif page == "Feature Engineering & EDA":
        import pages.p3_feature_engineering as p3
        p3.render()
    elif page == "Machine Learning Studio":
        import pages.p4_ml_studio as p4
        p4.render()
    elif page == "Model Evaluation & Leaderboard":
        import pages.p5_evaluation as p5
        p5.render()
    elif page == "Inference / Prediction":
        import pages.p6_inference as p6
        p6.render()


if __name__ == "__main__":
    main()
