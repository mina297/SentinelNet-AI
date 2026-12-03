# Notebook reproduction

## Isolated environment

Use Python 3.13. From the repository root in PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-notebook-lock.txt
```

The lock file installs the exact checked versions. `requirements-notebook.txt` lists the direct requirements for intentional environment updates. This lock describes Windows/Python 3.13, not every platform or the original training environment. Application artifacts may require their original training versions.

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

The notebook's `worm` mapping remains unchanged; the reusable source module now agrees on DoS. Historical source-based evaluation results retain the old mapping until an approved rerun (see [the mapping review](WORM_MAPPING_REVIEW.md)). The histogram configuration remains unchanged even though saved grid-search results differ. Test-guided exploratory feature/model choices are not converted into an untouched-holdout evaluation by these execution fixes. SMOTE treatment of encoded categoricals and the neural validation methodology still warrant modeling review.

The dashboard and shared predictor remain separate 32-feature histogram and 41-feature XGBoost paths. This branch does not replace their models or update their interfaces.

## Results and evidence

Consult a run's manifest for its stage, status, environment, source hash, and preservation checks. Historical percentages in the source notebook are not a promise that new executions reproduce them exactly. Package versions, seeded neural initialization, execution order, and previously stale outputs can cause differences. Only a completed `full` run establishes full execution in the recorded environment.

## Verification completed on this branch

The data stage, model stage with inline figures, and full executable notebook all passed in the isolated Windows/Python 3.13 environment. The full run included the original grid search and neural-network experiment. All 29 tests and four output-safety subtests passed. Committed data, application model artifacts, and the source notebook were unchanged by execution.

The initial full run used the noninteractive Agg backend, which omitted embedded figures. The runner was corrected to use the inline backend, and the models stage then verified four embedded plots, including the SHAP waterfall. No second 540-fit search was performed solely for this rendering correction.

The histogram model's fresh output reproduced 85.04% accuracy, 83.97% weighted F1, and 85.90% weighted precision. The historical opening summary remains unchanged. The neural model is a separate experiment, not a replacement for the histogram pipeline.

See [the verification receipt](NOTEBOOK_VERIFICATION.json) for source hash, scope, and local evidence paths. Generated notebooks and HTML previews remain ignored under `reports/notebook-runs/`. The Python 3.13 environment can be selected directly in VS Code; no global kernel registration was needed.

## Notebook language update

The subsequent notebook language cleanup changed markdown and comments and removed a non-executable failed-code reference. All 49 executable-cell syntax trees, recorded outputs, execution counts, and code-cell metadata match the version before that cleanup. The verification receipt records the earlier notebook file hash; prose edits change that hash without changing the calculations. The receipt is historical execution evidence, not a new run of the wording-only revision.
