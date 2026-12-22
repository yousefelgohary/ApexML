"""
pages/p3_feature_engineering.py
Page 3: Feature Engineering & EDA — Univariate, Bivariate, Multivariate analysis
plus scaling, transformation, replayable feature recipes, and AI suggestions.
"""

from html import escape
import streamlit as st
import pandas as pd
import numpy as np
from utils.eda_utils import (
    plot_histogram, plot_box, plot_bar_counts, plot_pie,
    plot_scatter, plot_box_grouped, plot_violin,
    plot_correlation_heatmap, plot_pairplot,
    compute_extended_stats, get_feature_target_correlation,
    detect_outliers_iqr,
)
from utils.feature_engineering_utils import (
    apply_scaler, apply_log_transform, create_interaction_feature,
    create_polynomial_features, bin_column, extract_datetime_features,
    plot_pca_variance,
)
from utils.llm_utils import build_scaler_context
from utils.ui_helpers import lazy_tabs, apply_chart_theme
from components.ai_suggestion import render_ai_suggestion


def _add_feature_recipe(recipe: dict):
    """Store deterministic feature engineering so final training can replay it safely."""
    recipes = st.session_state.get("feature_recipe")
    if not isinstance(recipes, list):
        recipes = []
    if recipe not in recipes:
        recipes.append(recipe)
    st.session_state["feature_recipe"] = recipes


def _require_df():
    if "df" not in st.session_state or st.session_state["df"] is None:
        st.warning("Please upload a dataset first.", icon=":material/warning:")
        st.stop()
    return st.session_state["df"]


def render():
    st.title(":material/insights: Feature Engineering & EDA")
    st.markdown("Explore your data and engineer powerful features to maximise model performance.")
    st.caption("Features created here are also saved as a replayable recipe so ML Studio applies them cleanly inside the final training workflow.")

    df = _require_df()
    num_cols = df.select_dtypes(include="number").columns.tolist()
    cat_cols = df.select_dtypes(exclude="number").columns.tolist()
    all_cols = df.columns.tolist()

    (
        (tab_uni, uni_open),
        (tab_bi, bi_open),
        (tab_multi, multi_open),
        (tab_scale, scale_open),
        (tab_create, create_open),
    ) = lazy_tabs(
        [
            ":material/bar_chart: Univariate",
            ":material/scatter_plot: Bivariate",
            ":material/hub: Multivariate",
            ":material/tune: Scaling & Transform",
            ":material/build: Feature Creation",
        ],
        key="p3_tabs",
    )

    # ── Univariate ─────────────────────────────────────────────────────────────
    with tab_uni:
        if uni_open:
            st.subheader(":material/bar_chart: Univariate Analysis")
            if not all_cols:
                st.info("No columns available.", icon=":material/info:")
            else:
                selected = st.selectbox("Select column", all_cols, key="uni_col")
                is_num = pd.api.types.is_numeric_dtype(df[selected])

                col1, col2 = st.columns([2, 1])
                with col1:
                    if is_num:
                        plot_type = st.radio("Plot type", ["Histogram", "Box Plot"], horizontal=True, key="uni_pt")
                        if plot_type == "Histogram":
                            st.plotly_chart(apply_chart_theme(plot_histogram(df, selected)), width="stretch", theme=None, key="hist_uni")
                        else:
                            st.plotly_chart(apply_chart_theme(plot_box(df, selected)), width="stretch", theme=None, key="box_uni")
                    else:
                        plot_type = st.radio("Plot type", ["Bar Chart", "Pie Chart"], horizontal=True, key="uni_pt_cat")
                        if plot_type == "Bar Chart":
                            st.plotly_chart(apply_chart_theme(plot_bar_counts(df, selected)), width="stretch", theme=None, key="bar_uni")
                        else:
                            st.plotly_chart(apply_chart_theme(plot_pie(df, selected)), width="stretch", theme=None, key="pie_uni")

                with col2:
                    st.markdown("**:material/analytics: Statistics**")
                    if is_num:
                        stats = compute_extended_stats(df[selected])
                        tiles = "".join(
                            f'<div class="apex-stat-tile">'
                            f'  <div class="apex-stat-label">{escape(k.upper())}</div>'
                            f'  <div class="apex-stat-value">{escape(str(v))}</div>'
                            f'</div>'
                            for k, v in stats.items()
                        )
                        st.markdown(f'<div class="apex-stat-grid">{tiles}</div>', unsafe_allow_html=True)
                    else:
                        mode_series = df[selected].mode()
                        most_freq = str(mode_series.iloc[0]) if not mode_series.empty else "—"
                        cat_stats = [
                            ("Unique Values", f"{df[selected].nunique():,}"),
                            ("Missing %", f"{df[selected].isnull().mean()*100:.1f}%"),
                            ("Non-Null", f"{df[selected].notna().sum():,}"),
                            ("Most Frequent", most_freq[:22] + ("…" if len(most_freq) > 22 else "")),
                        ]
                        tiles = "".join(
                            f'<div class="apex-stat-tile">'
                            f'  <div class="apex-stat-label">{escape(k)}</div>'
                            f'  <div class="apex-stat-value">{escape(v)}</div>'
                            f'</div>'
                            for k, v in cat_stats
                        )
                        st.markdown(f'<div class="apex-stat-grid">{tiles}</div>', unsafe_allow_html=True)

    # ── Bivariate ──────────────────────────────────────────────────────────────
    with tab_bi:
        if bi_open:
            st.subheader(":material/scatter_plot: Bivariate Analysis")

            if len(all_cols) < 2:
                st.info("Need at least 2 columns for bivariate analysis.", icon=":material/info:")
            else:
                col_a = st.selectbox("First variable (X)", all_cols, key="bi_a")
                col_b = st.selectbox("Second variable (Y)", [c for c in all_cols if c != col_a], key="bi_b")

                is_a_num = pd.api.types.is_numeric_dtype(df[col_a])
                is_b_num = pd.api.types.is_numeric_dtype(df[col_b])

                if is_a_num and is_b_num:
                    color_col = st.selectbox("Color by (optional)", ["None"] + cat_cols, key="bi_color")
                    color = None if color_col == "None" else color_col
                    st.plotly_chart(apply_chart_theme(plot_scatter(df, col_a, col_b, color)), width="stretch", theme=None, key="scatter_biv")

                    corr_val = df[[col_a, col_b]].corr().iloc[0, 1]
                    strength = "strong" if abs(corr_val) > 0.7 else "moderate" if abs(corr_val) > 0.4 else "weak"
                    direction = "positive" if corr_val > 0 else "negative"
                    st.info(
                        f"**Pearson Correlation:** `{corr_val:.4f}` — {strength} {direction} correlation",
                        icon=":material/analytics:",
                    )

                elif not is_a_num and is_b_num:
                    plot_choice = st.radio("Plot type", ["Box Plot", "Violin Plot"], horizontal=True, key="bi_type")
                    if plot_choice == "Box Plot":
                        st.plotly_chart(apply_chart_theme(plot_box_grouped(df, col_a, col_b)), width="stretch", theme=None)
                    else:
                        st.plotly_chart(apply_chart_theme(plot_violin(df, col_a, col_b)), width="stretch", theme=None)

                elif is_a_num and not is_b_num:
                    plot_choice = st.radio("Plot type", ["Box Plot", "Violin Plot"], horizontal=True, key="bi_type2")
                    if plot_choice == "Box Plot":
                        st.plotly_chart(apply_chart_theme(plot_box_grouped(df, col_b, col_a)), width="stretch", theme=None)
                    else:
                        st.plotly_chart(apply_chart_theme(plot_violin(df, col_b, col_a)), width="stretch", theme=None)

                else:
                    import plotly.express as px
                    ct = pd.crosstab(df[col_a], df[col_b])
                    fig = px.imshow(
                        ct, text_auto=True, color_continuous_scale="Teal",
                        title=f"Cross-tabulation: {col_a} × {col_b}",
                        template="plotly_white",
                    )
                    st.plotly_chart(apply_chart_theme(fig), width="stretch", theme=None)

    # ── Multivariate ───────────────────────────────────────────────────────────
    with tab_multi:
        if multi_open:
            st.subheader(":material/hub: Multivariate Analysis")

            (
                (mv_tab1, mv1_open),
                (mv_tab2, mv2_open),
                (mv_tab3, mv3_open),
            ) = lazy_tabs(
                [
                    ":material/grid_view: Correlation Heatmap",
                    ":material/scatter_plot: Pair Plot",
                    ":material/track_changes: Target Correlations",
                ],
                key="p3_mv_tabs",
            )

            with mv_tab1:
                if mv1_open:
                    if len(num_cols) < 2:
                        st.info("Need at least 2 numerical columns.", icon=":material/info:")
                    else:
                        st.plotly_chart(apply_chart_theme(plot_correlation_heatmap(df)), width="stretch", theme=None)

            with mv_tab2:
                if mv2_open:
                    if len(num_cols) < 2:
                        st.info("Need at least 2 numerical columns.", icon=":material/info:")
                    else:
                        max_cols = st.multiselect(
                            "Select columns for pair plot (2-8 recommended)",
                            num_cols,
                            default=num_cols[:min(5, len(num_cols))],
                            key="pair_cols",
                        )
                        color_pair = st.selectbox("Color by (optional)", ["None"] + cat_cols, key="pair_color")
                        color_p = None if color_pair == "None" else color_pair
                        if max_cols and len(max_cols) >= 2:
                            st.plotly_chart(apply_chart_theme(plot_pairplot(df, max_cols, color_p)), width="stretch", theme=None)

            with mv_tab3:
                if mv3_open:
                    if not num_cols:
                        st.info("Target column must be numerical.", icon=":material/info:")
                    else:
                        target_col = st.selectbox("Select target variable", num_cols, key="mv_target")
                        if target_col:
                            corr_df = get_feature_target_correlation(df, target_col)
                            if not corr_df.empty:
                                import plotly.express as px
                                fig_corr = px.bar(
                                    corr_df.head(20), x="Correlation", y="Feature",
                                    orientation="h",
                                    color="Correlation",
                                    color_continuous_scale="RdYlGn",
                                    range_color=[-1, 1],
                                    title=f"Feature Correlations with '{target_col}'",
                                    template="plotly_white",
                                )
                                st.plotly_chart(apply_chart_theme(fig_corr), width="stretch", theme=None)
                            else:
                                st.info("Target column must be numerical.", icon=":material/info:")

            if len(num_cols) >= 2:
                st.markdown("---")
                st.subheader(":material/grain: PCA Explained Variance")
                try:
                    fig_pca = plot_pca_variance(df, num_cols)
                    st.plotly_chart(apply_chart_theme(fig_pca), width="stretch", theme=None)
                except Exception as exc:
                    st.info(f"PCA preview is unavailable for the current numeric data: {exc}", icon=":material/info:")

    # ── Scaling & Transform ────────────────────────────────────────────────────
    with tab_scale:
        if scale_open:
            st.subheader(":material/tune: Scaling & Transformation")
            if not num_cols:
                st.info("No numerical columns available.", icon=":material/info:")
            else:
                scale_cols = st.multiselect(
                    "Select columns to scale",
                    num_cols,
                    default=num_cols[:min(3, len(num_cols))],
                    key="scale_cols",
                )

                col1, col2 = st.columns([2, 1])
                with col1:
                    scaler_choice = st.selectbox(
                        "Scaling method",
                        ["StandardScaler", "MinMaxScaler", "RobustScaler", "Log Transform (log1p)"],
                        key="scaler_choice",
                    )

                    if scale_cols:
                        if st.button("Apply Scaling", key="btn_scale", icon=":material/check:", type="primary"):
                            df_work = st.session_state["df"]
                            if scaler_choice == "Log Transform (log1p)":
                                st.session_state["df"] = apply_log_transform(df_work, scale_cols)
                                for _col in scale_cols:
                                    _add_feature_recipe({"type": "log", "column": _col})
                                from utils.preprocessing_utils import log_step
                                log_step(f"Applied Log Transform (log1p) to: {scale_cols}")
                            else:
                                scaled_df, _ = apply_scaler(df_work, scale_cols, scaler_choice)
                                st.session_state["df"] = scaled_df
                                from utils.preprocessing_utils import log_step
                                log_step(f"Applied {scaler_choice} to: {scale_cols}")
                            st.success(
                                f"{scaler_choice} applied to {len(scale_cols)} column(s).",
                                icon=":material/check_circle:",
                            )
                            st.rerun()

                        with st.expander("Before/After Distribution Preview", icon=":material/bar_chart:"):
                            prev_col = st.selectbox("Column to preview", scale_cols, key="prev_col")
                            st.plotly_chart(
                                apply_chart_theme(plot_histogram(df, prev_col)),
                                width="stretch", theme=None,
                                key="hist_scaler_prev",
                            )

                with col2:
                    if scale_cols:
                        sample_col = scale_cols[0]
                        skew = round(df[sample_col].skew(), 3) if sample_col in df.columns else 0
                        outlier_info = detect_outliers_iqr(df[sample_col].dropna())
                        has_outliers = outlier_info["outlier_pct"] > 5
                        context = build_scaler_context(
                            col_name=sample_col,
                            skewness=skew,
                            has_outliers=has_outliers,
                            target_models=st.session_state.get("selected_models", []),
                        )
                        render_ai_suggestion(
                            context, title="AI Scaler Suggestion",
                            key=f"ai_scale_{sample_col}",
                        )

    # ── Feature Creation ───────────────────────────────────────────────────────
    with tab_create:
        if create_open:
            st.subheader(":material/build: Feature Creation")

            (
                (fc_tab1, fc1_open),
                (fc_tab2, fc2_open),
                (fc_tab3, fc3_open),
                (fc_tab4, fc4_open),
            ) = lazy_tabs(
                [
                    ":material/calculate: Interaction",
                    ":material/functions: Polynomial",
                    ":material/view_column: Binning",
                    ":material/calendar_today: DateTime",
                ],
                key="p3_fc_tabs",
            )

            with fc_tab1:
                if fc1_open:
                    if len(num_cols) >= 2:
                        c1 = st.selectbox("Column A", num_cols, key="int_a")
                        c2 = st.selectbox("Column B", [c for c in num_cols if c != c1], key="int_b")
                        op = st.selectbox("Operation", ["multiply", "divide", "add", "subtract"], key="int_op")
                        if st.button("Create Feature", key="btn_int", icon=":material/add:", type="primary"):
                            st.session_state["df"] = create_interaction_feature(st.session_state["df"], c1, c2, op)
                            _add_feature_recipe({"type": "interaction", "col1": c1, "col2": c2, "operation": op})
                            from utils.preprocessing_utils import log_step
                            log_step(f"Created interaction feature: {c1}__{op}__{c2}")
                            st.success(f"Created `{c1}__{op}__{c2}`", icon=":material/check_circle:")
                            st.rerun()
                    else:
                        st.info("Need at least 2 numerical columns.", icon=":material/info:")

            with fc_tab2:
                if fc2_open:
                    if num_cols:
                        poly_col = st.selectbox("Column", num_cols, key="poly_col")
                        poly_deg = st.slider("Degree", 2, 4, 2, key="poly_deg")
                        if st.button("Add Polynomial Features", key="btn_poly", icon=":material/functions:", type="primary"):
                            st.session_state["df"] = create_polynomial_features(
                                st.session_state["df"], poly_col, poly_deg
                            )
                            _add_feature_recipe({"type": "polynomial", "column": poly_col, "degree": int(poly_deg)})
                            from utils.preprocessing_utils import log_step
                            log_step(f"Added polynomial features for '{poly_col}' up to degree {poly_deg}")
                            st.success(f"Added polynomial features for `{poly_col}`", icon=":material/check_circle:")
                            st.rerun()

            with fc_tab3:
                if fc3_open:
                    if num_cols:
                        bin_col_sel = st.selectbox("Column", num_cols, key="bin_col")
                        n_bins = st.slider("Number of bins", 2, 20, 5, key="n_bins")
                        if st.button("Create Bins", key="btn_bin", icon=":material/view_column:", type="primary"):
                            st.session_state["df"] = bin_column(st.session_state["df"], bin_col_sel, n_bins)
                            _add_feature_recipe({"type": "bin", "column": bin_col_sel, "n_bins": int(n_bins)})
                            from utils.preprocessing_utils import log_step
                            log_step(f"Binned '{bin_col_sel}' into {n_bins} bins")
                            st.success(f"Created `{bin_col_sel}_binned`", icon=":material/check_circle:")
                            st.rerun()

            with fc_tab4:
                if fc4_open:
                    possible_dt = [
                        c for c in all_cols
                        if "date" in c.lower() or "time" in c.lower() or "year" in c.lower()
                    ]
                    dt_col = st.selectbox(
                        "Date/Time column",
                        possible_dt if possible_dt else all_cols,
                        key="dt_col",
                    )
                    if st.button("Extract DateTime Features", key="btn_dt", icon=":material/calendar_today:", type="primary"):
                        st.session_state["df"] = extract_datetime_features(st.session_state["df"], dt_col)
                        _add_feature_recipe({"type": "datetime", "column": dt_col, "drop_original": True})
                        from utils.preprocessing_utils import log_step
                        log_step(f"Extracted datetime features from '{dt_col}'")
                        st.success(f"Extracted year, month, day, weekday from `{dt_col}`", icon=":material/check_circle:")
                        st.rerun()

            st.markdown("---")
            recipes = st.session_state.get("feature_recipe", [])
            if recipes:
                st.subheader(":material/receipt_long: Final-Training Feature Recipe")
                st.dataframe(pd.DataFrame(recipes), width="stretch", hide_index=True)
                if st.button("Clear Feature Recipe", key="clear_feature_recipe", icon=":material/delete_outline:"):
                    st.session_state["feature_recipe"] = []
                    st.success(
                        "Feature recipe cleared. The working preview dataset is unchanged until you reset it from Preprocessing.",
                        icon=":material/check_circle:",
                    )
                    st.rerun()
