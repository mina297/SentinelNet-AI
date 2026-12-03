# Notebook reproduction

## Isolated environment

Use Python 3.13. From the repository root in PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-notebook.txt
```

After the checked environment is frozen, use `requirements-notebook-lock.txt` instead to install the exact verified versions. This lock describes Windows/Python 3.13, not every platform or the original training environment. Application artifacts may require their original training versions.

Select `.venv\Scripts\python.exe` as the VS Code notebook kernel. The notebook now locates its repository from the root or any subdirectory.

## Verification stages

```powershell
.\.venv\Scripts\python.exe tools/verify_notebook.py --stage data
.\.venv\Scripts\python.exe tools/verify_notebook.py --stage models
.\.venv\Scripts\python.exe tools/verify_notebook.py --stage full
```

- `data`: loading, EDA, mapping, feature preparation, export, and shift diagnostics. No classifier training.
- `models`: data plus logistic regression, XGBoost oversampling experiments, histogram boosting, model export, and SHAP. Excludes grid search and TensorFlow.
- `full`: every executable source-notebook cell, including the 540-fit grid search and neural-network training. A partial-stage success is not a full Run All success.

Each command creates a fresh kernel using the invoking Python interpreter. No global kernel installation is required. Generated exports, an executed notebook, HTML preview, environment freeze, and `run.json` stay in a new `reports/notebook-runs/` directory. Existing notebooks, datasets, and application models are checked for accidental modification.

The default kernel budget is two threads/processes; use `--threads` to change it. Per-cell timeout defaults to 3600 seconds. Use `--output-dir` for another new directory; protected source/data/model locations are rejected. Direct interactive execution still uses the notebook's original processed-data destination unless `SENTINELNET_NOTEBOOK_OUTPUT_DIR` is set.

## Execution fixes in this branch

- Discover the repository without relying on a particular launch directory.
- Apply the existing nine-column feature drop to both input frames.
- Fit the target encoder on training data once and transform test labels with it.
- Correct R2L/U2R display labels and the logistic baseline's pre-encoding class filters.
- Remove the ignored XGBoost `class_weight` argument; preserve the original sampling strategies and model hyperparameters.
- Seed the TensorFlow experiment.
- Explain the fitted histogram classifier's decision scores using its transformed training background and one transformed test record, instead of passing a pipeline to TreeExplainer.
- Keep historical notebook outputs as explicitly labeled reference results; fresh execution output is separate evidence.

## Remaining modeling decisions

The notebook's `worm` mapping remains unchanged and differs from the reusable source module. The histogram configuration remains unchanged even though saved grid-search results differ. Test-guided exploratory feature/model choices are not converted into an untouched-holdout evaluation by these execution fixes. SMOTE treatment of encoded categoricals and the neural validation methodology still warrant modeling review.

The dashboard and shared predictor remain separate 32-feature histogram and 41-feature XGBoost paths. This branch does not replace their models or update their interfaces.

## Results and evidence

Consult a run's manifest for its stage, status, environment, source hash, and preservation checks. Historical percentages in the source notebook are not a promise that new executions reproduce them exactly. Package versions, seeded neural initialization, execution order, and previously stale outputs can cause differences. Only a completed `full` run establishes full execution in the recorded environment.
