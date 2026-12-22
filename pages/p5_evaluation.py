"""
pages/p5_evaluation.py
ApexML-style evaluation page for safe pipelines and competition model selection.
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from core.engine import feature_importance_table, binary_curve_data, evaluate_baseline, bundle_to_bytes
from utils.ui_helpers import lazy_tabs, apply_chart_theme


def _require_results():
    if st.session_state.get("model_results") is None or not st.session_state.get("model_bundles"):
        st.warning("No safe-model results yet. Train models from **ML Studio** first.", icon=":material/warning:")
        st.stop()


def _best_standard_row(results: pd.DataFrame, task: str, metric: str):
    if task == "clustering":
        return results.sort_values("Test_Silhouette", ascending=False).iloc[0], "Test_Silhouette"
    if task == "dimensionality_reduction":
        return results.sort_values("Explained_Variance_%", ascending=False).iloc[0], "Explained_Variance_%"

    mapping = {
        "Accuracy": ("Test_Accuracy", False),
        "Balanced Accuracy": ("Test_Balanced_Accuracy", False),
        "Weighted F1": ("Test_F1_Weighted", False),
        "Macro F1": ("Test_F1_Macro", False),
        "RMSE": ("Test_RMSE", True),
        "MAE": ("Test_MAE", True),
        "R²": ("Test_R2", False),
    }
    col, asc = mapping.get(metric, ("Test_F1_Weighted" if task == "classification" else "Test_RMSE", task == "regression"))
    return results.sort_values(col, ascending=asc).iloc[0], col


def render():
    st.title(":material/leaderboard: Model Evaluation & Leaderboard")
    st.markdown("Compare models, inspect stability and overfitting, and verify the predictor used for the final 10 cases.")
    _require_results()

    results = st.session_state["model_results"].copy()
    bundles = st.session_state["model_bundles"]
    details = st.session_state.get("model_details", {})
    split = st.session_state.get("split_data_safe")
    task = st.session_state.get("eval_task_type", "classification")
    metric = st.session_state.get("primary_metric") or ("Accuracy" if task == "classification" else "RMSE")
    competition = st.session_state.get("competition_run")
    final_bundle = st.session_state.get("final_bundle")
    best_name = st.session_state.get("best_model_name") or "Best Model"

    (
        (tab_lb, lb_open),
        (tab_diag, diag_open),
        (tab_curves, curves_open),
        (tab_feat, feat_open),
        (tab_nn, nn_open),
        (tab_export, export_open),
    ) = lazy_tabs(
        [
            ":material/emoji_events: Leaderboard",
            ":material/biotech: Diagnostics",
            ":material/show_chart: ROC / Errors",
            ":material/bar_chart: Feature Importance",
            ":material/psychology: Neural Network",
            ":material/download: Export",
        ],
        key="p5_tabs",
    )

    with tab_lb:
        if lb_open:
            st.subheader(":material/emoji_events: Final Model")
            a, b, c, d = st.columns(4)
            a.metric("Winner", best_name)
            b.metric("Primary Metric", metric)
            c.metric("Task", task.title())
            if competition is not None:
                top = competition["leaderboard"].iloc[0]
                d.metric("Repeated CV", f"{float(top['CV_Mean']):.4f}")
            else:
                best_row, metric_col = _best_standard_row(results, task, metric)
                d.metric("Test Score", f"{float(best_row[metric_col]):.4f}")

            if competition is not None:
                st.success(
                    "Competition Boost ranks candidates with repeated Cross Validation, then refits the winner on all labeled rows for the external 10-case test.",
                    icon=":material/verified:",
                )
                st.subheader(":material/track_changes: Competition Ranking")
                lb = competition["leaderboard"].copy()
                show_cols = [
                    c for c in ["Candidate", "Source", "Model_Family", "CV_Mean", "CV_Std", "Stability_Score", "Fit_Seconds"]
                    if c in lb.columns
                ]
                st.dataframe(lb[show_cols], width="stretch", hide_index=True)
                fig = px.bar(
                    lb.head(12), x="Candidate", y="CV_Mean",
                    error_y="CV_Std" if "CV_Std" in lb else None,
                    color="Source" if "Source" in lb else None,
                    title=f"Repeated CV — {competition['metric_label']}", template="plotly_white",
                )
                st.plotly_chart(apply_chart_theme(fig), width="stretch", theme=None)
                exp = competition.get("expected_correct_out_of_10")
                if exp is not None:
                    st.info(
                        f"Repeated-CV estimate: **≈ {exp:.1f}/10 correct** if the hidden cases follow the same distribution. This is an estimate, not a guarantee.",
                        icon=":material/analytics:",
                    )

            st.markdown("---")
            st.subheader(":material/bar_chart: Holdout Model Comparison")
            st.dataframe(results, width="stretch", hide_index=True)

            if split is not None:
                X_train, X_test, y_train, y_test = split
                try:
                    baseline = evaluate_baseline(X_train, X_test, y_train, y_test, task)
                    with st.expander("No-Skill Baseline", icon=":material/rule:"):
                        st.dataframe(pd.DataFrame([baseline]), width="stretch", hide_index=True)
                except Exception:
                    pass

            if task == "classification":
                cols = [
                    c for c in ["Test_Accuracy", "Test_Balanced_Accuracy", "Test_F1_Weighted", "Test_F1_Macro", "Test_ROC_AUC"]
                    if c in results.columns
                ]
                if cols:
                    melt = results.melt(id_vars="Model", value_vars=cols, var_name="Metric", value_name="Score")
                    fig_cmp = px.bar(melt, x="Model", y="Score", color="Metric", barmode="group", range_y=[0, 1], template="plotly_white")
                    st.plotly_chart(apply_chart_theme(fig_cmp), width="stretch", theme=None)
            elif "Test_RMSE" in results:
                fig_rmse = px.bar(results.sort_values("Test_RMSE"), x="Model", y="Test_RMSE", title="Test RMSE — Lower is Better", template="plotly_white")
                st.plotly_chart(apply_chart_theme(fig_rmse), width="stretch", theme=None)
            elif task in ["clustering", "dimensionality_reduction"]:
                cols = [c for c in results.columns if c not in ["Model", "Generalization_Gap", "Model_Size_KB", "Fit_Seconds"]]
                if cols:
                    melt = results.melt(id_vars="Model", value_vars=cols, var_name="Metric", value_name="Score")
                    fig_unsup = px.bar(melt, x="Model", y="Score", color="Metric", barmode="group", template="plotly_white")
                    st.plotly_chart(apply_chart_theme(fig_unsup), width="stretch", theme=None)

    with tab_diag:
        if diag_open:
            st.subheader(":material/biotech: Generalization, Cross Validation & Cost")
            useful = [c for c in [
                "Model", "Generalization_Gap", "CV_F1_Weighted_Mean", "CV_F1_Weighted_Std",
                "CV_RMSE_Mean", "CV_RMSE_Std", "Fit_Seconds", "Predict_ms_per_1000", "Model_Size_KB",
            ] if c in results.columns]
            st.dataframe(results[useful], width="stretch", hide_index=True)

            if "Generalization_Gap" in results:
                fig = px.bar(results, x="Model", y="Generalization_Gap", title="Train–Test Generalization Gap", template="plotly_white")
                fig.add_hline(y=0, line_dash="dash")
                st.plotly_chart(apply_chart_theme(fig), width="stretch", theme=None)
                st.caption("A large gap can indicate overfitting. Low train and test performance together can indicate underfitting.")

            failures = details.get("__failures__", []) if isinstance(details, dict) else []
            if failures:
                with st.expander(f"Models that could not train ({len(failures)})", icon=":material/warning:"):
                    st.dataframe(pd.DataFrame(failures), width="stretch", hide_index=True)

            if task == "classification":
                model_name = st.selectbox("Model for confusion matrix / report", list(bundles.keys()), key="diag_model")
                diag = details.get(model_name, {})
                if diag.get("confusion_matrix") is not None:
                    enc = bundles[model_name].get("target_encoder")
                    labels = [str(x) for x in enc.classes_] if enc is not None else None
                    fig = px.imshow(
                        diag["confusion_matrix"], text_auto=True, x=labels, y=labels,
                        labels={"x": "Predicted", "y": "Actual"}, color_continuous_scale="Teal",
                        title=f"Confusion Matrix — {model_name}",
                    )
                    st.plotly_chart(apply_chart_theme(fig), width="stretch", theme=None)
                if diag.get("classification_report") is not None:
                    st.dataframe(pd.DataFrame(diag["classification_report"]).T, width="stretch")
            elif task == "regression":
                model_name = st.selectbox("Model for regression errors", list(bundles.keys()), key="diag_reg_model")
                diag = details.get(model_name, {})
                if diag.get("y_test") is not None:
                    y_true = np.asarray(diag["y_test"])
                    pred = np.asarray(diag["test_pred"])
                    c1, c2 = st.columns(2)
                    with c1:
                        frame = pd.DataFrame({"Actual": y_true, "Predicted": pred})
                        fig = px.scatter(frame, x="Actual", y="Predicted", opacity=.5, title="Actual vs Predicted", template="plotly_white")
                        lo, hi = float(min(y_true.min(), pred.min())), float(max(y_true.max(), pred.max()))
                        fig.add_trace(go.Scatter(x=[lo, hi], y=[lo, hi], mode="lines", name="Ideal"))
                        st.plotly_chart(apply_chart_theme(fig), width="stretch", theme=None)
                    with c2:
                        frame = pd.DataFrame({"Predicted": pred, "Residual": y_true - pred})
                        fig = px.scatter(frame, x="Predicted", y="Residual", opacity=.5, title="Residuals", template="plotly_white")
                        fig.add_hline(y=0, line_dash="dash")
                        st.plotly_chart(apply_chart_theme(fig), width="stretch", theme=None)
            else:
                st.info("Detailed residual and confusion matrix diagnostics are not applicable for Unsupervised Learning.", icon=":material/info:")

    with tab_curves:
        if curves_open:
            if task == "classification" and split is not None:
                _, X_test, _, y_test = split
                if len(np.unique(y_test)) == 2:
                    st.subheader(":material/show_chart: ROC Curves")
                    fig_roc = go.Figure()
                    fig_roc.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(dash="dash", color="gray"), name="Random"))
                    for name, bundle in bundles.items():
                        try:
                            curves = binary_curve_data(bundle, X_test, y_test)
                            roc = curves.get("roc")
                            if roc is not None:
                                fig_roc.add_trace(go.Scatter(x=roc["FPR"], y=roc["TPR"], mode="lines", name=name))
                        except Exception:
                            pass
                    fig_roc.update_layout(template="plotly_white", xaxis_title="False Positive Rate", yaxis_title="True Positive Rate")
                    st.plotly_chart(apply_chart_theme(fig_roc), width="stretch", theme=None)
                else:
                    st.info("ROC comparison here is shown for binary classification.", icon=":material/info:")
            elif task == "regression":
                st.info("Regression error diagnostics are available in the Diagnostics tab.", icon=":material/info:")
            else:
                st.info("ROC Curves are not applicable for Unsupervised Learning.", icon=":material/info:")

    with tab_feat:
        if feat_open:
            st.subheader(":material/bar_chart: Feature Importance / Coefficients")
            name = st.selectbox("Select model", list(bundles.keys()), key="fi_safe")
            fi = feature_importance_table(bundles[name])
            if fi is None:
                st.info("This model does not expose direct feature importance or coefficients.", icon=":material/info:")
            else:
                top = fi.head(25)
                fig = px.bar(
                    top.sort_values("Importance"), x="Importance", y="Feature", orientation="h",
                    color="Importance", color_continuous_scale="Teal",
                    title=f"Top Features — {name}", template="plotly_white",
                )
                st.plotly_chart(apply_chart_theme(fig), width="stretch", theme=None)
                st.dataframe(top, width="stretch", hide_index=True)
                st.caption("Feature importance describes model association, not causation.")

    with tab_nn:
        if nn_open:
            if "Neural Network" not in bundles:
                st.info("Train Neural Network from ML Studio to inspect its architecture and loss curve.", icon=":material/info:")
            else:
                diag = details.get("Neural Network", {})
                nn = diag.get("nn_architecture")
                if nn:
                    st.subheader(":material/psychology: Neural Network Architecture")
                    c1, c2, c3, c4 = st.columns(4)
                    c1.metric("Input Neurons", nn.get("transformed_input_features", "—"))
                    c2.metric("Hidden Layers", len(nn.get("hidden_layer_sizes", ())))
                    c3.metric("Output Neurons", nn.get("output_neurons", "—"))
                    c4.metric("Trainable Params", f"{nn.get('trainable_parameters', 0):,}")
                    if nn.get("all_layers"):
                        st.code("Input → " + " → ".join(map(str, nn["all_layers"][1:-1])) + " → Output")
                    st.caption(f"Architecture mode: {nn.get('mode')}")
                loss = diag.get("loss_curve")
                if loss is not None:
                    frame = pd.DataFrame({"Iteration": np.arange(1, len(loss) + 1), "Loss": loss})
                    fig_loss = px.line(frame, x="Iteration", y="Loss", title="Training Loss", template="plotly_white")
                    st.plotly_chart(apply_chart_theme(fig_loss), width="stretch", theme=None)
                    st.metric("Iterations Used", diag.get("n_iter", "—"))

    with tab_export:
        if export_open:
            st.subheader(":material/download: Export Final Model")
            if final_bundle is not None:
                st.success(f"Locked final model: **{best_name}**", icon=":material/emoji_events:")
                st.download_button(
                    "Download Final Pipeline Bundle",
                    data=bundle_to_bytes(final_bundle),
                    file_name="ApexML_final_model_bundle.pkl",
                    mime="application/octet-stream",
                    icon=":material/download:",
                    width="stretch",
                )
            st.download_button(
                "Download Leaderboard CSV",
                data=results.to_csv(index=False).encode("utf-8"),
                file_name="ApexML_leaderboard.csv",
                mime="text/csv",
                icon=":material/table_view:",
                width="stretch",
            )
            if competition is not None:
                st.download_button(
                    "Download Competition CV Ranking",
                    data=competition["leaderboard"].to_csv(index=False).encode("utf-8"),
                    file_name="ApexML_competition_cv_ranking.csv",
                    mime="text/csv",
                    icon=":material/leaderboard:",
                    width="stretch",
                )
