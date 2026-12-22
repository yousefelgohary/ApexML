"""
pages/p1_dataset_overview.py
Page 1: Dataset Upload, Overview, Validation, and Column Statistics.
"""

import hashlib
import streamlit as st
import pandas as pd
from utils.data_loader import load_dataset, get_dataset_metadata, get_column_statistics
from utils.eda_utils import plot_missing_heatmap
from utils.llm_utils import build_eda_context
from utils.ui_helpers import lazy_tabs, apply_chart_theme
from components.ai_suggestion import render_ai_suggestion


def _reset_pipeline_state(df: pd.DataFrame, file_name: str, signature: str):
    """Reset all downstream pipeline and model state when a new dataset is loaded."""
    st.session_state["df"] = df
    st.session_state["df_original"] = df.copy()
    st.session_state["file_name"] = file_name
    st.session_state["file_signature"] = signature

    reset_values = {
        "preprocessing_log": [],
        "trained_models": {},
        "train_test_data": None,
        "label_encoders": {},
        "ordinal_encoders": {},
        "fitted_scalers": {},
        "dataset_setup": None,
        "pipeline_config": None,
        "feature_recipe": [],
        "model_params": {},
        "selected_models": [],
        "model_results": None,
        "model_bundles": {},
        "model_details": {},
        "split_data_safe": None,
        "final_bundle": None,
        "competition_run": None,
        "predictions_10": None,
        "last_doctor_score": None,
        "best_model_name": None,
        "eval_results": [],
    }
    for _key, _value in reset_values.items():
        st.session_state[_key] = _value


def render():
    st.title(":material/folder_open: Dataset Overview & Validation")
    st.markdown("Upload your dataset to begin. All subsequent pages will reflect this data.")

    if st.session_state.get("_just_loaded_file"):
        loaded_name = st.session_state.pop("_just_loaded_file")
        st.success(f"**{loaded_name}** loaded successfully.", icon=":material/check_circle:")

    # ── Lazy Tabs ──────────────────────────────────────────────────────────────
    (
        (tab_upload, upload_open),
        (tab_preview, preview_open),
        (tab_stats, stats_open),
        (tab_validation, val_open),
    ) = lazy_tabs(
        [
            ":material/upload_file: Upload",
            ":material/table_view: Data Preview",
            ":material/query_stats: Column Statistics",
            ":material/verified: Validation Report",
        ],
        key="p1_tabs",
    )

    with tab_upload:
        if upload_open:
            uploaded_file = st.file_uploader(
                "Upload your dataset (CSV or Excel)",
                type=["csv", "xlsx", "xls"],
                help="Maximum file size: 500 MB",
            )

            if uploaded_file is not None:
                file_bytes = uploaded_file.getvalue()
                signature = hashlib.sha256(file_bytes).hexdigest()

                if st.session_state.get("file_signature") != signature:
                    with st.spinner("Loading dataset..."):
                        df = load_dataset(file_bytes, uploaded_file.name)

                    if df is None or df.empty:
                        st.error("The uploaded file contains no data rows.", icon=":material/error:")
                        st.stop()

                    _reset_pipeline_state(df, uploaded_file.name, signature)
                    st.session_state["_just_loaded_file"] = uploaded_file.name
                    st.rerun()

            # Show metadata if dataset is loaded
            if "df" in st.session_state and st.session_state["df"] is not None:
                df = st.session_state["df"]
                meta = get_dataset_metadata(df)

                st.markdown("---")
                st.subheader(
                    f":material/description: Dataset Snapshot — {st.session_state.get('file_name', 'Loaded Dataset')}"
                )

                c1, c2, c3, c4, c5 = st.columns(5)
                c1.metric("Rows", f"{meta['rows']:,}")
                c2.metric("Columns", meta["columns"])
                c3.metric("Missing Cells", f"{meta['missing_cells']:,}", f"{meta['missing_pct']}%")
                c4.metric("Duplicates", meta["duplicates"])
                c5.metric("Memory", f"{meta['memory_mb']} MB")

                st.markdown("---")
                col_left, col_right = st.columns(2)
                with col_left:
                    st.markdown(f"**:material/pin: Numerical columns ({len(meta['num_cols'])}):**")
                    if meta["num_cols"]:
                        st.code(", ".join(meta["num_cols"]))
                    else:
                        st.caption("None detected")
                with col_right:
                    st.markdown(f"**:material/category: Categorical columns ({len(meta['cat_cols'])}):**")
                    if meta["cat_cols"]:
                        st.code(", ".join(meta["cat_cols"]))
                    else:
                        st.caption("None detected")
            else:
                st.info("Upload a CSV or Excel file above to get started.", icon=":material/upload_file:")

    # ── Preview ────────────────────────────────────────────────────────────────
    with tab_preview:
        if preview_open:
            if "df" not in st.session_state or st.session_state["df"] is None:
                st.info("Upload a dataset first to see the data preview.", icon=":material/info:")
            else:
                df = st.session_state["df"]
                col1, col2 = st.columns([3, 1])
                with col1:
                    max_preview = max(1, min(500, len(df)))
                    default_preview = min(10, max_preview)
                    n_rows = st.slider(
                        "Rows to display",
                        min_value=1,
                        max_value=max_preview,
                        value=default_preview,
                    )
                with col2:
                    view_mode = st.radio("View", ["Head", "Tail", "Sample"], horizontal=True)

                if view_mode == "Head":
                    st.dataframe(df.head(n_rows), width="stretch")
                elif view_mode == "Tail":
                    st.dataframe(df.tail(n_rows), width="stretch")
                else:
                    st.dataframe(df.sample(n=min(n_rows, len(df)), random_state=42), width="stretch")

                st.markdown("---")
                st.subheader(":material/bar_chart: Quick Distribution Overview")
                num_cols = df.select_dtypes(include="number").columns.tolist()
                if num_cols:
                    import plotly.express as px
                    selected_num = st.selectbox("Select numerical column", num_cols, key="ov_num")
                    fig = px.histogram(
                        df, x=selected_num, nbins=30, marginal="box",
                        color_discrete_sequence=["#10B981"],
                        template="plotly_white",
                        title=f"Distribution of {selected_num}",
                    )
                    st.plotly_chart(apply_chart_theme(fig), width="stretch", theme=None)

    # ── Column Statistics ──────────────────────────────────────────────────────
    with tab_stats:
        if stats_open:
            if "df" not in st.session_state or st.session_state["df"] is None:
                st.info("Upload a dataset first to view column statistics.", icon=":material/info:")
            else:
                df = st.session_state["df"]
                st.subheader(":material/analytics: Per-Column Statistics")

                col_stats = get_column_statistics(df)
                st.dataframe(col_stats, width="stretch", hide_index=True)

                st.markdown("---")
                st.subheader(":material/auto_awesome: AI Column Insight")
                all_cols = df.columns.tolist()
                selected_col = st.selectbox("Choose a column for AI insight", all_cols, key="ai_col_ov")

                if st.button("Get AI Insight", key="btn_ai_ov", icon=":material/auto_awesome:"):
                    col_row = col_stats[col_stats["Column"] == selected_col].to_dict("records")
                    stats_dict = col_row[0] if col_row else {}
                    context = build_eda_context(
                        col_name=selected_col,
                        dtype=str(df[selected_col].dtype),
                        stats=stats_dict,
                    )
                    render_ai_suggestion(
                        context,
                        title=f"AI Insight — {selected_col}",
                        key=f"ai_ov_{selected_col}",
                        auto_load=True,
                    )

    # ── Validation Report ──────────────────────────────────────────────────────
    with tab_validation:
        if val_open:
            if "df" not in st.session_state or st.session_state["df"] is None:
                st.info("Upload a dataset first to view the data quality report.", icon=":material/info:")
            else:
                df = st.session_state["df"]
                meta = get_dataset_metadata(df)

                st.subheader(":material/verified: Data Quality Report")

                # Issues detection
                issues = []
                if meta["missing_cells"] > 0:
                    issues.append(("warning", f"**{meta['missing_cells']:,} missing values** ({meta['missing_pct']}% of all cells)"))
                if meta["duplicates"] > 0:
                    issues.append(("warning", f"**{meta['duplicates']} duplicate rows** detected"))

                high_missing_cols = [
                    col for col in df.columns
                    if df[col].isnull().mean() > 0.4
                ]
                if high_missing_cols:
                    issues.append(("error", f"**High missing ratio (>40%)**: {', '.join(high_missing_cols)}"))

                high_cardinality = [
                    col for col in df.select_dtypes(exclude="number").columns
                    if df[col].nunique() > 50
                ]
                if high_cardinality:
                    issues.append(("info", f"**High-cardinality categoricals** (>50 unique): {', '.join(high_cardinality)}"))

                if not issues:
                    st.success("**Excellent!** No critical data quality issues detected.", icon=":material/check_circle:")
                else:
                    for sev, msg in issues:
                        if sev == "error":
                            st.error(msg, icon=":material/report:")
                        elif sev == "warning":
                            st.warning(msg, icon=":material/warning:")
                        else:
                            st.info(msg, icon=":material/info:")

                st.markdown("---")

                # Missing value breakdown
                st.subheader(":material/bar_chart: Missing Value Breakdown")
                missing_series = df.isnull().sum()
                missing_pct = (missing_series / len(df) * 100).round(2)
                missing_df = pd.DataFrame({
                    "Column": missing_series.index,
                    "Missing Count": missing_series.values,
                    "Missing %": missing_pct.values,
                }).query("`Missing Count` > 0").sort_values("Missing %", ascending=False)

                if missing_df.empty:
                    st.success("No missing values found.", icon=":material/check_circle:")
                else:
                    import plotly.express as px
                    fig_miss = px.bar(
                        missing_df, x="Column", y="Missing %",
                        color="Missing %",
                        color_continuous_scale="RdYlGn_r",
                        title="Missing Value % by Column",
                        template="plotly_white",
                    )
                    fig_miss.add_hline(y=40, line_dash="dash", line_color="red",
                                       annotation_text="40% threshold")
                    st.plotly_chart(apply_chart_theme(fig_miss), width="stretch", theme=None)
                    st.dataframe(missing_df, width="stretch", hide_index=True)

                st.markdown("---")
                st.subheader(":material/grid_on: Missing Value Map")
                if df.isnull().any().any():
                    fig_map = plot_missing_heatmap(df)
                    st.plotly_chart(apply_chart_theme(fig_map), width="stretch", theme=None)
                else:
                    st.success("Dataset is complete — no missing values to map.", icon=":material/check_circle:")
