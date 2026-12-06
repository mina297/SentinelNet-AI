# SentinelNet AI

**Explainable network intrusion classification with NSL-KDD**

Digital Egypt Pioneers Initiative (DEPI) - Data Science graduation project.

SentinelNet classifies historical network-connection records into **Normal, DoS, Probe, R2L, and U2R**. It includes an analysis notebook, reusable data and ML modules, saved models, a Python prediction interface, MLflow experiment tracking, and a three-page Streamlit demonstration.

The current app uses manually supplied connection features and historical benchmark data. IP reputation, vulnerability context, risk prioritization, and live traffic capture remain planned work.

## Start here

- [Open the Streamlit app](https://sentinelnet-ai-alb7ksci9gbcmcbjcpswmp.streamlit.app/): prediction demo, Data Analysis, and Attack Insights.
- [Project guide](docs/PROJECT_GUIDE.md): repository layout and component boundaries.
- [Notebook](notebooks/01_Data_Collection_and_Understanding.ipynb): analysis, experiments, and historical outputs.
- [Reproduction guide](docs/NOTEBOOK_REPRODUCIBILITY.md): isolated execution and exact environment setup.
- [Verification receipt](docs/NOTEBOOK_VERIFICATION.json): recorded full-run scope and preservation checks.
- [Team handoff](docs/PROJECT_HANDOFF.md): completed work, unresolved decisions, and suggested role ownership.

## Current implementation

- **Data:** explicit raw schema, loaders, attack mapping, feature/target separation, and validation modules.
- **Preprocessing:** reusable one-hot encoding and numeric scaling for the 41-feature model path.
- **Modeling:** Random Forest, Extra Trees, XGBoost, logistic-regression, histogram-boosting, and neural-network experiments across scripts and the notebook. Saved artifacts do not exist for every experiment.
- **Prediction:** Python functions for single and batch XGBoost inference; no HTTP server is implemented.
- **Dashboard:** manual 32-feature histogram-model prediction, probability display, and SHAP explanations.
- **Verification:** notebook execution stages, a Windows/Python 3.13 dependency lock, and automated data/prediction/runner tests.

The dashboard and reusable predictor currently load different models. Their results and feature requirements must be identified separately.

## Setup on Windows

From the directory where you want the checkout:

```powershell
git clone https://github.com/mina297/SentinelNet-AI.git
Set-Location SentinelNet-AI
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-notebook-lock.txt
```

For an existing checkout, start at the repository root and reuse its `.venv`. The lock records the verified Windows/Python 3.13 environment; it is not a cross-platform lock or a guarantee of compatibility with every older model artifact. `requirements-notebook.txt` lists direct notebook/verification requirements; `requirements.txt` remains the application's unpinned dependency list.

## Run the notebook

In VS Code, open the notebook and select `.venv\Scripts\python.exe` as its kernel. It can find the repository from the root or a subdirectory. To use Jupyter from the repository root:

```powershell
.\.venv\Scripts\python.exe -m notebook
```

For isolated execution that preserves committed outputs:

```powershell
.\.venv\Scripts\python.exe tools/verify_notebook.py --stage data
.\.venv\Scripts\python.exe tools/verify_notebook.py --stage models
.\.venv\Scripts\python.exe tools/verify_notebook.py --stage full
```

`data` excludes model training. `models` excludes grid search and TensorFlow training. `full` executes every code cell, including the original **540-fit grid search**. Each run saves an executed notebook, HTML preview, generated exports, package versions, and a manifest under the ignored `reports/notebook-runs/` directory. Partial stages do not certify a full run.

Direct interactive execution writes the existing export cells to `data/processed/` unless `SENTINELNET_NOTEBOOK_OUTPUT_DIR` is set. The verification runner redirects those exports into its run directory.

## Run checks and the dashboard

From the repository root:

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -B -m pytest -p no:cacheprovider -q
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1
```

The recorded reproducibility check passed **29 tests and four output-safety subtests**. A separate dashboard AppTest smoke check on 3 December 2026 completed startup and the default Predict action without an application exception. This is not browser layout, all-input, or deployment validation. Existing artifact-version and dataframe-display warnings remain documented in the handoff.

## Use the Python predictor

Run this example from the repository root in the project environment. It uses one historical training record to demonstrate the interface; it is not a model-quality evaluation or live capture.

```python
from src.api.predictor import predict_attack
from src.data.loader import load_raw_data

train, _ = load_raw_data()
record = train.iloc[0].drop(labels=["label", "difficulty"]).to_dict()
result = predict_attack(record)
print(result)
```

The predictor loads `models/artifacts/xgboost_pipeline.joblib` and `xgboost_label_encoder.joblib` when imported. Input contains the 41 features defined in `src/data/schema.py`; output contains `predicted_attack`, `confidence`, and `probabilities`.

## Dataset and evaluation

The local NSL-KDD files contain **125,973 training records** and **22,544 test records**. Raw records have 41 features plus the original attack label and difficulty metadata. Labeled CSVs add `attack_type`. Never include `label`, `difficulty`, or `attack_type` as predictors.

Training support is Normal 67,343; DoS 45,927; Probe 11,656; R2L 995; U2R 52. Minority-class results are essential to interpreting overall metrics.

The notebook and source module both assign `worm` to DoS. XGBoost test reports have been refreshed under DoS; historical Random Forest reports still use R2L for two records; see [the mapping review](docs/WORM_MAPPING_REVIEW.md) before comparing their class counts or scores.

The isolated notebook run reproduced the histogram experiment's **85.04% accuracy, 83.97% weighted F1, and 85.90% weighted precision**. The saved [XGBoost test report](models/reports/xgboost_depth_4_test_report.csv) records **79.06% accuracy and 0.6127 macro F1**, with R2L recall about 14.52% and U2R recall about 23.88%. These describe separate models and feature sets. The XGBoost values come from the approved saved-model reevaluation with `worm=DoS`; see [the rerun report](docs/WORM_EVALUATION_RERUN.md). Notebook results remain unchanged.

Test results informed exploratory notebook choices, so its scores do not constitute an untouched-holdout claim. The notebook's historical outputs remain reference values; generated run outputs and manifests identify fresh executions. Full computation passed in the recorded environment; inline plots were separately verified through the model stage after a plotting-backend correction.

## Streamlit Community Cloud deployment

The app entrypoint is `dashboard/app.py`; its cloud runtime dependencies are pinned in `dashboard/requirements.txt`. See [the deployment guide](docs/STREAMLIT_DEPLOYMENT.md) for the repository, branch, Python version, and Cloud form settings. Hosted deployment must be verified after signing in to Community Cloud. The app contains three pages: the prediction demo, Data Analysis, and Attack Insights. Additional page files live in lowercase `dashboard/pages/` so Streamlit can discover them on Linux. Changes merged into the configured `main` branch should update the existing app URL; verify the deployed revision and all three pages in Community Cloud.

## MLflow experiment tracking

Local MLflow tracking supports tagged CSV imports, fresh evaluation of the saved XGBoost pipeline, and opt-in notebook runs with parameters, metrics, confusion matrices, and classical model artifacts. See [the MLflow guide](docs/MLFLOW.md) for setup and commands. Historical imports and fresh evaluations are labeled separately; existing application artifacts remain unchanged.

## Remaining work

1. Agree on attack mapping, application model, feature contract, artifact metadata, and evaluation policy.
2. Align dashboard inference with the shared predictor and verify artifact compatibility.
3. Implement AbuseIPDB enrichment for separately supplied valid IP addresses.
4. Implement NVD/CVE context using defensible asset/product/version evidence.
5. Define and test explainable analyst-priority rules.
6. Complete integrated application checks and deployment documentation.
7. Confirm the DEPI rubric and whether actual live traffic capture is required.

NSL-KDD has no usable source/destination IP columns for reputation lookups. A service name alone does not establish CVE applicability. Historical-record replay is not live monitoring, and benchmark results do not establish modern production-network effectiveness.

## Submission and source archive

See [the submission check](docs/SUBMISSION_READINESS.md) for tested scope, remaining presentation/model limitations, and source-package contents.

To create a source archive from the selected commit:

```powershell
git archive --format=zip --prefix=SentinelNet-AI/ --output=SentinelNet-AI-source.zip HEAD
```

The archive includes the notebook, source code, tests, dashboard pages, runtime dependencies, datasets, and application artifacts. `.gitattributes` excludes the local MLflow store from source archives; its tracked history is preserved in Git. Virtual environments, caches and credentials are not tracked and are not part of `git archive`.

The Dev Container starts the dashboard with Python 3.13 and `dashboard/requirements.txt`. It is an app-demo environment, not the full notebook/MLflow environment; use the corresponding requirements and guides for those workflows.

## Collaboration

Create focused branches from updated `main`, include validation evidence in pull requests, and coordinate model/interface changes with their owners. Keep credentials out of Git. The [original team plan](SentinelNet_Team_Work_Distribution.md) is a historical responsibility proposal; the [current handoff](docs/PROJECT_HANDOFF.md) records status and suggested follow-up ownership without inventing member assignments.

Dataset provenance: [NSL-KDD publisher](https://www.unb.ca/cic/datasets/nsl.html), [original feature descriptions](https://kdd.ics.uci.edu/databases/kddcup99/task.html), and the project's [Kaggle source](https://www.kaggle.com/datasets/hassan06/nslkdd).
