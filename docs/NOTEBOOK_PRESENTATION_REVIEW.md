# Notebook presentation review

## Scope

Presentation and repository navigation only. No model training, metric recomputation, source-module changes, dataset changes, artifact changes, file moves, or dependency changes were performed.

## Exact edits

- Added a title, project description, linked contents, and eleven numbered sections with concise subsections.
- Rewrote existing markdown for grammar, consistent terminology, and accurate descriptions of the existing code.
- Added reading notes distinguishing historical benchmark experiments from live monitoring.
- Reformatted code whitespace and wrapped long expressions where AST equivalence could be verified.
- Removed commented-out alternative snippets in the feature-drop and distribution-shift cells; retained the actual executable selections.
- Preserved every executable statement of the main analysis and model experiments, in the original cell order.
- Preserved all recorded metric text, figures, and execution counts.
- Removed terminal ANSI styling from output text without changing the underlying text or numbers.
- Removed redundant interactive scikit-learn HTML widgets while retaining their plain-text representation.
- Collapsed lengthy paths, warnings/diagnostics, estimator display, and training logs using notebook metadata; outputs remain available.
- Converted the final failing SHAP code cell to an explicitly archived, non-executable markdown reference, preserving its exact code and error reason. This removes the terminal traceback from the presentation without claiming the experiment succeeded.
- Added project navigation documentation and a short current-navigation note to the existing README. No teammate-owned code or layout was moved.
- Added an opening results summary copied from the saved histogram report: accuracy 85.04%, weighted F1 83.97%, weighted precision 85.90%. No error rate or category/source percentage was derived.

## Existing execution and interpretation issues for component owners

These were documented, not repaired:

1. The notebook expects a `notebooks/` working directory. The checked Python 3.14 interpreter lacks the principal project packages; the saved kernel is Python 3.13.15 (`ml`). Requirements omit TensorFlow, SHAP, and pytest.
2. Recorded histogram definition counts (199/200) postdate its fitting output (187) and export (196). Saved scores are historical and cannot certify the displayed configuration without a clean owner-approved rerun.
3. Test results influenced feature and parameter decisions; these are exploratory benchmark results, not an untouched final holdout.
4. Custom metric printouts reverse R2L and U2R after encoding. The observed order is DoS=0, Normal=1, Probe=2, R2L=3, U2R=4. The logistic baseline also filters string targets using integer IDs, producing an empty-class metric.
5. The notebook separately fits training and test LabelEncoders. Notebook XGBoost outputs warn that `class_weight` is unused. SMOTE interpolates already one-hot-encoded inputs.
6. At the original presentation review, the source module assigned two `worm` test records to R2L. It now matches the notebook: DoS. Historical outputs remain unchanged; see [the mapping review](WORM_MAPPING_REVIEW.md).
7. Nine features are removed from the notebook's training frame only. The recorded consistency check therefore reports 32 training columns versus 41 test columns. Existing transformers choose named inputs, but the frame schemas differ.
8. The saved grid-search best parameters differ from the displayed histogram-model parameters. No selection was changed during editing.
9. Notebook exports go to `data/processed/`; application artifacts are loaded from `models/artifacts/`. The SHAP background artifact has no regeneration code in the inspected source.
10. The shared prediction interface uses a 41-feature XGBoost model; the dashboard uses a separate 32-feature histogram model. End-to-end model alignment remains team work.

## Archived SHAP attempt

The following original source is retained in a non-executable notebook reference. It is not a replacement explanation implementation.

```python
import shap
explainer = shap.TreeExplainer(final_model)
shap_values = explainer.shap_values(X_test)
shap.summary_plot(shap_values, X_test, class_names=model.classes_)
```

Recorded error: `InvalidModelError: Model type not yet supported by TreeExplainer: <class 'sklearn.pipeline.Pipeline'>`.

## Verification

Notebook JSON and all retained code cells parse successfully. Original and edited code ASTs match cell-by-cell for every retained executable cell. Recorded text outputs match after removing only terminal ANSI codes; plots and substantive rich outputs are preserved. Protected source, tests, dashboard, datasets, configuration, and model/report files are checked by SHA-256 before and after editing. Full notebook execution was not performed, so error-free Run All is not claimed.
