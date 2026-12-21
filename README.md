<div align="center">
  <a href="https://apexml.streamlit.app" target="_blank">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/apexml_hero_dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="assets/apexml_hero.svg" />
      <img src="assets/apexml_hero.svg" alt="ApexML — Elevating Data. Maximizing Metrics." width="240" />
    </picture>
  </a>

  <p><strong>Elevating Data. Maximizing Metrics.</strong></p>
  <p>
    Enterprise-grade, end-to-end Machine Learning workspace built with Streamlit, Scikit-Learn, XGBoost, LightGBM, and Gemini AI — featuring leakage-safe pipelines, Competition Boost ensembles, interactive EDA, and live inference.
  </p>

  <p>
    <a href="https://apexml.streamlit.app" target="_blank">
      <img src="https://img.shields.io/badge/Live_App-apexml.streamlit.app-10B981?style=for-the-badge&logo=streamlit&logoColor=white" alt="Live App" />
    </a>
    <a href="https://www.python.org/">
      <img src="https://img.shields.io/badge/Python-3.10%2B-0F172A?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+" />
    </a>
    <a href="https://streamlit.io/">
      <img src="https://img.shields.io/badge/Streamlit-1.55%2B-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit 1.55+" />
    </a>
    <a href="https://ai.google.dev/">
      <img src="https://img.shields.io/badge/Gemini_AI-Integrated-10B981?style=for-the-badge&logo=googlegemini&logoColor=white" alt="Gemini AI" />
    </a>
    <a href="#license">
      <img src="https://img.shields.io/badge/License-MIT-334155?style=for-the-badge" alt="MIT License" />
    </a>
  </p>

  <p>
    <a href="https://apexml.streamlit.app">Launch Live App</a>
    &nbsp;·&nbsp;
    <a href="#end-to-end-pipeline">Workflow</a>
    &nbsp;·&nbsp;
    <a href="#supported-algorithms">Algorithms</a>
    &nbsp;·&nbsp;
    <a href="#quick-start">Quick Start</a>
    &nbsp;·&nbsp;
    <a href="https://github.com/yousefelgohary/ApexML/issues">Report Issue</a>
  </p>
</div>

---

## Overview

**ApexML** unifies the entire tabular Machine Learning lifecycle inside a fast, responsive workspace with full **Light & Dark Mode** support, a collapsible **Mini Icon-Rail Sidebar** (Desktop, Tablet, and Mobile), and **context-aware Gemini AI** guidance embedded at each step.

Unlike toy notebooks that leak validation statistics during preprocessing, ApexML separates interactive **Column-by-Column exploration** from its **Leakage-Safe Model Pipeline**, fitting imputers, scalers, encoders, and samplers strictly inside training folds before refitting the locked winner on all labeled data for unseen test cases.

---

## End-to-End Pipeline

```mermaid
flowchart LR
    A["01 · Dataset Overview<br/>Upload · Quality Scan"] --> B["02 · Smart Preprocessing<br/>Column-by-Column · Safe Pipeline"]
    B --> C["03 · Feature Eng. & EDA<br/>Interactive Plotly · Recipes"]
    C --> D["04 · ML Studio<br/>Benchmarks · Competition Boost"]
    D --> E["05 · Evaluation<br/>Holdout + CV · ROC · NN Loss"]
    E --> F["06 · Inference<br/>Single · Batch · 10-Case Test"]
```

| Stage | Module | Key Capabilities |
| :--- | :--- | :--- |
| **01** | **Dataset Overview & Validation** | Automatic CSV/Excel encoding & delimiter sniffing, dataset metadata snapshot, missing-value breakdown & heatmap, column-level statistics, and Gemini AI column insights. |
| **02** | **Smart Preprocessing & Cleaning** | Strict **Column-by-Column** imputation (`mean`, `median`, `mode`, `constant`, `knn`, drop), duplicate inspection, IQR outlier treatment, encoding (`One-Hot`, `Label`, `Ordinal`), and **Leakage-Safe Model Pipeline** configuration. |
| **03** | **Feature Engineering & EDA** | Univariate, Bivariate, and Multivariate interactive Plotly charts (histograms, violin/box plots, correlation heatmaps, pair plots, PCA variance), scaling/log transforms, and replayable **Feature Recipes** (interactions, polynomials, binning, datetime). |
| **04** | **Machine Learning Studio** | Auto-detected task type, automated **Target Leakage Scanner**, full hyperparameter controls (including Auto/Custom **Neural Network** hidden layers), **Standard Benchmark** (holdout + K-fold CV), **Competition Boost** (repeated CV, tuning, voting/stacking ensembles, full-data refit), plus Unsupervised Learning. |
| **05** | **Model Evaluation & Leaderboard** | Ranked holdout & repeated-CV leaderboards, no-skill baseline comparison, train-test generalization gap analysis, confusion matrices, regression residuals, ROC curves, feature importance, neural network architecture & loss curves, and `.pkl` bundle / CSV export. |
| **06** | **Inference / Prediction** | Uses the locked final pipeline bundle for **Single Prediction** (with class probability breakdown), **General Batch CSV/Excel Scoring**, and a dedicated **Doctor's 10 Cases** unseen-test workflow with ground-truth score grading. |

---

## Key Engineering Highlights

- **Leakage-Safe Modeling (`core/engine.py`)** — All learned preprocessing statistics (imputers, IQR clippers, encoders, scalers, `SelectKBest`, `RandomOverSampler` / `SMOTE`) fit exclusively inside CV/training splits.
- **Competition Boost (`core/competition.py`)** — Runs repeated cross-validation, tunes top candidate families, evaluates voting/stacking ensembles, estimates expected accuracy out of 10 unseen cases, and refits the winner on 100% of labeled data.
- **Gemini AI Co-Pilot (`utils/llm_utils.py`)** — Grounded recommendations for missing-value imputation, outlier handling, categorical encoding, scaler selection, and column-level anomaly analysis.
- **Responsive Enterprise UI (`components/sidebar.py`, `utils/ui_helpers.py`)** — Client-side collapsible **Mini Icon-Rail Sidebar** (0ms collapse/expand across Desktop, Tablet, and Mobile), clickable SVG brand lockup, crisp Lucide & Material Symbols iconography, lazy tab rendering, and unified Light/Dark theming across every Plotly chart, DataFrame, Data Editor, and widget.

---

## Supported Algorithms

| Category | Count | Included Algorithms |
| :--- | :---: | :--- |
| **Classification** | 13 | `Logistic Regression`, `Naive Bayes`, `Decision Tree`, `Random Forest`, `Extra Trees`, `Gradient Boosting`, `Hist Gradient Boosting`, `AdaBoost`, `KNN`, `SVM`, `XGBoost`, `LightGBM`, `Neural Network (MLP)` |
| **Regression** | 16 | `Linear Regression`, `Polynomial Regression`, `Ridge`, `Lasso`, `ElasticNet`, `Decision Tree`, `Random Forest`, `Extra Trees`, `Gradient Boosting`, `Hist Gradient Boosting`, `AdaBoost`, `KNN`, `SVM`, `XGBoost`, `LightGBM`, `Neural Network (MLP)` |
| **Clustering** | 3 | `K-Means` (Elbow + Silhouette), `Hierarchical Clustering` (Dendrogram), `DBSCAN` |
| **Dim. Reduction & Mining** | 3 | `PCA`, `t-SNE`, `Apriori Association Rules` |

---

## Quick Start

### Prerequisites

- **Python 3.10+** recommended
- *(Optional)* A **Google Gemini API key** for AI-powered recommendations

### Local Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yousefelgohary/ApexML.git
   cd ApexML
   ```

2. **Create and activate an isolated virtual environment**
   ```bash
   python -m venv .venv
   ```
   - **Windows (PowerShell):** `.\.venv\Scripts\Activate.ps1`
   - **Windows (CMD):** `.\.venv\Scripts\activate.bat`
   - **macOS / Linux:** `source .venv/bin/activate`

   *(Alternative with [uv](https://github.com/astral-sh/uv): `uv venv .venv && uv pip install -r requirements.txt`)*

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables (optional, enables Gemini AI)**
   ```bash
   cp .env.example .env
   ```
   Add your key to `.env`:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

5. **Run ApexML**
   ```bash
   streamlit run app.py
   ```
   Open `http://localhost:8501` in your browser.

---

## Running Tests

ApexML includes automated unit, regression, and end-to-end ML smoke tests in `tests/`:

```bash
python tests/column_by_column_test.py
python tests/stable_v2_regression_test.py
python tests/final_smoke_test.py
```

---

## Project Structure

```text
ApexML/
├── .streamlit/
│   └── config.toml                # Theme tokens, Inter typography & minimal chrome
├── assets/
│   ├── apexml_mark.svg            # Light-mode geometric brand mark (sidebar)
│   ├── apexml_mark_dark.svg       # Dark-mode geometric brand mark (sidebar)
│   ├── apexml_hero.svg            # Light-mode hero lockup (Home & README)
│   ├── apexml_hero_dark.svg       # Dark-mode hero lockup (Home & README)
│   └── ApexML_Logo.png            # Favicon asset
├── components/
│   ├── sidebar.py                 # Collapsible icon-rail sidebar & Light/Dark theme CSS
│   ├── ai_suggestion.py           # Cached Gemini AI recommendation component
│   └── metrics_card.py            # Styled metric cards, gauges & leaderboards
├── core/
│   ├── engine.py                  # Leakage-safe pipelines, CV, leakage scan & export
│   └── competition.py             # Competition Boost repeated CV, tuning & ensembles
├── ml_models/
│   ├── supervised.py              # Supervised estimator registry
│   ├── unsupervised.py            # K-Means, Hierarchical, DBSCAN, PCA, t-SNE, Apriori
│   └── model_store.py             # Model serialization helpers
├── pages/
│   ├── p1_dataset_overview.py     # Upload, preview, stats & data quality report
│   ├── p2_preprocessing.py        # Column-by-column cleaning & safe pipeline settings
│   ├── p3_feature_engineering.py  # Interactive EDA, scaling & replayable feature recipes
│   ├── p4_ml_studio.py            # Setup, algorithm selection, tuning & training
│   ├── p5_evaluation.py           # Leaderboards, diagnostics, ROC, SHAP/FI, NN & export
│   └── p6_inference.py            # Single prediction, Doctor's 10 Cases & batch scoring
├── ui/
│   └── model_controls.py          # Hyperparameter & Neural Network architecture controls
├── utils/
│   ├── data_loader.py             # Encoding/delimiter-aware CSV & Excel loader
│   ├── eda_utils.py               # Outlier detection & Plotly chart builders
│   ├── feature_engineering_utils.py
│   ├── preprocessing_utils.py
│   ├── llm_utils.py               # Gemini AI prompt builders & client wrapper
│   └── ui_helpers.py              # Lucide SVG icons, lazy tabs & Plotly theme adapter
├── datasets_tests/                # Sample benchmark datasets (Titanic, House Prices, etc.)
├── tests/                         # Automated unit, regression & smoke test suites
├── app.py                         # Main entry point, guided Home journey & router
├── requirements.txt
└── .env.example
```

---

## Deployment (Streamlit Community Cloud)

1. Push your branch to GitHub.
2. Open [share.streamlit.io](https://share.streamlit.io/) and click **Create app**.
3. Select repository `yousefelgohary/ApexML`, branch `main`, and entry file `app.py`.
4. Add `GEMINI_API_KEY` under **Settings → Secrets**:
   ```toml
   GEMINI_API_KEY = "your_gemini_api_key_here"
   ```
5. Click **Deploy**.

### Troubleshooting

- **`ImportError: cannot import name 'DEFAULT_EXCLUDED_CONTENT_TYPES' from 'starlette.middleware.gzip'`**  
  Occurs when running Streamlit in a global Python environment that pins an older `starlette < 0.40`. Always run ApexML inside a clean `.venv` or run `pip install --upgrade starlette`.

---

## License

Distributed under the **MIT License**.

<div align="center">
  <sub>Built by <a href="https://github.com/yousefelgohary">Yousef Elgohary</a> · Powered by Streamlit, Scikit-Learn &amp; Gemini AI</sub>
</div>
