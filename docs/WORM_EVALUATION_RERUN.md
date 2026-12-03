# Saved-model evaluation after worm mapping alignment

The source mapping fix was merged at `8a1c0de`. This follow-up evaluates the existing saved XGBoost pipeline on all 22,544 official test records using the corrected DoS labels. No training, model selection, notebook execution, or artifact regeneration was performed.

## Evidence and results

Before refreshing the reports, the existing pipeline's predictions reproduced every value in the historical classification report and confusion matrix at 1e-12 tolerance under the old R2L labels. The same predictions were then evaluated against the corrected labels. Both worm records are predicted Normal, so accuracy stays unchanged: both were incorrect before and after relabeling.

- Accuracy: 0.7905872959545777 before and after (79.06%).
- Macro F1: 0.6127345025309854 to 0.612739376242365.
- Weighted F1: 0.7610169735195191 to 0.7610513396632477.
- DoS support: 7,458 to 7,460; R2L support: 2,887 to 2,885.
- Confusion matrix: DoS-to-Normal increases from 1,046 to 1,048; R2L-to-Normal decreases from 2,452 to 2,450. All other cells remain unchanged.

This remains an exploratory evaluation of a previously consulted benchmark test set, not a new independent holdout result.

## Refreshed files

- `models/reports/xgboost_depth_4_test_report.csv`: classification metrics and class support.
- `models/reports/xgboost_depth_4_confusion_matrix.csv`: corrected reference-label rows.
- `models/reports/final_model_comparison.csv`: refreshed XGBoost metrics; new `evaluation_status` and `worm_mapping` columns distinguish the current XGBoost evaluation from historical Random Forest results. Random Forest metrics are preserved exactly and should not be presented as a comparison under one shared taxonomy.
- `models/reports/worm_mapping_evaluation.json`: full before/after metrics, artifact hashes, package versions, source commit, unchanged-file checks, run ID and the Random Forest limitation.
- `README.md`: current XGBoost R2L recall rounded to 14.52%, plus the refreshed/historical distinction.
- `docs/WORM_MAPPING_REVIEW.md`: follow-up status above the historical mapping review.
- `docs/MLFLOW.md`: new run/store details and the UI command.
- This document records the evaluation scope and remaining work.

The existing training/CV comparison files and notebook scores describe other experiments and have not been rewritten. Old MLflow imports remain historical records.

## MLflow

New run: `6af810b27b38403886ebd3599be9a7c3`, status FINISHED, in local store `mlflow-data/worm-dos-rerun`. The run explicitly records worm=DoS, the superseded historical run ID and training_performed=false. No model was logged; hashes identify the existing model and encoder. Original MLflow runs, their artifacts, and the tracked database are unchanged. See [the MLflow guide](MLFLOW.md) to open the separate store.

## Remaining Random Forest evaluation

`models/artifacts/random_forest_pipeline.joblib` is absent. The repository's notebook Random Forest artifacts belong to a different 32-feature experiment and cannot replace the missing 41-feature model. Its two saved report files and comparison metrics remain historical with the old worm taxonomy. To finish, locate the original saved pipeline and evaluate it under the corrected mapping. Creating a replacement through training is a separate decision.

## Validation

Validated report supports and confusion-matrix totals against all 22,544 test records, checked logged metrics against refreshed CSV values, confirmed exact old-result reproduction, and verified hashes of all tracked data, model artifacts, prior MLflow files, source modules, notebook and dashboard. No protected file changed. All 21 data-pipeline, input-validator and MLflow tests passed. `git diff --check` passed. Existing verification receipts describe their original historical runs and are not overwritten by this evaluation.
