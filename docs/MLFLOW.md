# MLflow experiment tracking

SentinelNet uses **MLflow 3.18.0** for optional local experiment tracking. Run metadata is stored in `mlflow-data/tracking.db` (SQLite); reports, figures, and models are stored under `mlflow-data/artifacts/`. Both stay local and are ignored by Git. No hosted tracking account is needed.

## Install

For a separate tracking environment on Windows/Python 3.13:

```powershell
py -3.13 -m venv .venv-mlflow
.\.venv-mlflow\Scripts\python.exe -m pip install -r requirements-mlflow-lock.txt
```

Alternatively, install direct requirements into an existing environment with `python -m pip install -r requirements-mlflow.txt`. This can update dependencies; the tracking lock is separate from the earlier notebook-only lock. In particular, MLflow's dependency graph uses python-dateutil 2.9.0.post0 in the checked tracking environment, while the earlier lock recorded 4.0.0.

The commands below use the existing project `.venv`, where the integration was checked. Substitute `.venv-mlflow` if you created the separate environment.

## Import recorded CSV results

From the repository root:

```powershell
.\.venv\Scripts\python.exe tools/mlflow_experiments.py import-reports
```

The importer reads these existing files without modifying them:

- `tree_model_comparison.csv`
- `rf_experiments.csv`
- `xgboost_comparison.csv`
- `xgboost_tuning.csv`
- `xgboost_cv_results.csv`
- `final_model_comparison.csv`

Each row becomes a run in **SentinelNet historical reports**. Metrics are copied directly from the CSV; available parameter columns are logged. No missing hyperparameters are invented and no model artifact is attached to a historical score without proof that it produced that score. The full source CSV and row are saved as artifacts.

Runs carry `source_kind=saved_report_import`, a report hash, and `evaluation_split` tags distinguishing validation, training cross-validation, and official-test results. Repeating the import skips identical completed rows. A changed file hash creates a new provenance version. Separate reports can contain repeated experiments; they remain separate source records.

## Evaluate the saved XGBoost pipeline

```powershell
.\.venv\Scripts\python.exe tools/mlflow_experiments.py evaluate-xgboost
```

This loads the existing pipeline and label encoder, predicts the supplied test records, and logs a new run under **SentinelNet saved model evaluations**. It does not fit or replace the saved model or rewrite CSV reports.

The run records classifier parameters, accuracy, macro/weighted F1, per-class metrics, class/feature mapping, package versions, source/data/artifact hashes, classification report, and confusion matrix as CSV and PNG. A serialized MLflow sklearn model is saved as a run artifact. Its native outputs are encoded class IDs; `feature_and_class_mapping.json` explains the class names.

The model is stored as a standard sklearn-flavor artifact at `runs:/<run_id>/model`; this integration does not register or promote a production model in the Model Registry. Use the run artifact's local download path with `mlflow.sklearn.load_model` when checking reloads, or explicitly configure the local tracking URI before resolving a run URI.

Models use MLflow's cloudpickle serialization to support the project's XGBoost and imbalanced-learn pipelines. These are executable Python artifacts and should only be loaded from trusted project runs. Failed serialization attempts remain recorded as failed runs rather than being deleted or marked successful.

## Track notebook experiments

Tracking is disabled by default. In PowerShell, before launching Jupyter:

```powershell
$env:SENTINELNET_MLFLOW = "1"
.\.venv\Scripts\python.exe -m notebook
```

For the isolated notebook runner:

```powershell
$env:SENTINELNET_MLFLOW = "1"
.\.venv\Scripts\python.exe tools/verify_notebook.py --stage models
```

In VS Code, the kernel must inherit this environment variable. Alternatively, set `MLFLOW_TRACKING_ENABLED = True` in the new tracking setup cell before running subsequent cells. Set it to `False`, or remove the environment flag, to disable logging. The original analysis/model cells do not depend on MLflow imports when tracking is disabled.

Tracking cells follow the existing logistic-regression, XGBoost random-oversampling, XGBoost SMOTE, histogram, and neural evaluation cells. They log existing predictions without changing fitting calls, sampling, features, hyperparameters, or displayed historical outputs. Runs are tagged `source_kind=live_evaluation`, `evaluation_split=official_test`, and `mapping_convention=notebook`.

Classical pipelines are serialized with signatures. Neural runs log metrics and architecture, but not a deployable neural/preprocessing bundle. The grid-search and SHAP cells are not automatically tracked as extra runs. Tracking runs after an evaluation, so it does not measure or claim training duration. New repeated evaluations create distinct runs.

## Open the local UI

```powershell
.\.venv\Scripts\python.exe tools/mlflow_experiments.py ui
```

Open **http://127.0.0.1:5000**. Click **Model training** at the upper left if the UI starts in GenAI mode. Select an experiment, filter by `evaluation_split`, and compare runs. GenAI tracing is a separate workflow and may show an empty page even when classical model runs exist. Use the Artifacts tab for classification reports, confusion-matrix figures, class mappings, and model files. Stop the server with Ctrl+C. `--port 5001` selects another port.

Every command accepts `--store-dir` to choose another dedicated local store. Notebook cells use `SENTINELNET_MLFLOW_DIR` for that same purpose. External `MLFLOW_TRACKING_URI` values are not used by the tracker; it explicitly uses its local SQLite store. Data/model/source directories are rejected as tracking-storage locations.

## Interpretation and scope

- Validation/CV metrics and test metrics describe different evaluation scopes. Filter before comparing them.
- The notebook's 32-feature model path and source module's 41-feature path now agree that `worm` is DoS. Historical source-based runs retain their old labels and metrics; see [the mapping review](WORM_MAPPING_REVIEW.md). Different feature/model paths and prior test-set use still limit comparisons.
- Historical imports are records of existing files, not newly reproduced scores or new training runs.
- The dashboard and saved application artifacts remain unchanged.
- SQLite and local artifact paths are appropriate for local tracking. Historical snapshots are currently preserved in Git, including a database with machine-specific artifact paths; that is not a portable shared tracking service. Source archives exclude `mlflow-data/` through `.gitattributes`. Use the included tracking/import commands to create a local store after extracting a source ZIP. See [the submission check](SUBMISSION_READINESS.md).

## Checks

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -B -m pytest -p no:cacheprovider -q
```

Tracking tests use explicitly synthetic fixtures in temporary stores. They cover model reload/prediction equivalence, numeric class decoding, exact/idempotent report imports, failed-run status, and invalid metrics/storage paths. Tests do not populate the project's real tracking experiment.

The checked integration passed 36 tests and four output-safety subtests. The focused notebook models stage logged all four classical experiments successfully. The saved XGBoost evaluation matched its recorded CSV metrics, and the logged model's predictions matched the original on 50 test records after reload. Twenty-three historical report rows were imported with explicit provenance labels. See [the verification receipt](MLFLOW_VERIFICATION.json).

The original full grid search and neural training were not repeated for this tracking integration. Existing notebook cells and their stored outputs are identical; the added cells are opt-in. The earlier full-run receipt refers to the pre-tracking notebook file hash. Full neural-model bundle logging and automatic instrumentation of every standalone training script are outside this integration's scope.

API references: [MLflow tracking](https://mlflow.org/docs/latest/ml/tracking/) and [sklearn model flavor](https://mlflow.org/docs/latest/api_reference/python_api/mlflow.sklearn.html).

## Worm mapping evaluation follow-up

The approved saved-XGBoost reevaluation uses `worm=DoS`, matching the notebook. It is recorded in a separate local store, `mlflow-data/worm-dos-rerun`, preserving the original tracking database and all previous runs. The new run ID is `6af810b27b38403886ebd3599be9a7c3`. It contains metrics, class support, a classification report, confusion-matrix CSV/PNG, package versions, and model/encoder/data/mapping hashes; no new model was fitted or logged.

To inspect this store locally:

```powershell
.\.venv\Scripts\python.exe -m tools.mlflow_experiments ui --store-dir mlflow-data/worm-dos-rerun --port 5001
```

Open `http://127.0.0.1:5001`. This ignored store is local; its run data is not included by merging the report branch. Portable results and provenance are in [the evaluation receipt](../models/reports/worm_mapping_evaluation.json). The old source-based run remains historical, and Random Forest cannot be reevaluated until its original 41-feature model is available. See [the rerun report](WORM_EVALUATION_RERUN.md).
