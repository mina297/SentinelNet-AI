# Worm mapping alignment

**Evaluation follow-up:** XGBoost reports have now been refreshed with `worm=DoS`. Random Forest remains historical because its original saved model is missing. See [the rerun report](WORM_EVALUATION_RERUN.md) and [machine-readable receipt](../models/reports/worm_mapping_evaluation.json). The findings and patch below describe the initial mapping-fix review before this approved rerun.

## Decision and implementation

The notebook is the reference. `src/data/preprocessing.py` defines `ATTACK_MAPPING`, used by `map_attack_labels()` and therefore `prepare_dataset()`. The original mapping at line 47 was `"worm": "R2L"`; it is now `"worm": "DoS"`, grouped under DoS at line 23. No other mapping or source statement changed.

The notebook code and stored outputs are unchanged. One closing markdown sentence now describes the aligned mapping. Current descriptions in README and four guides were corrected. A regression test checks the two raw test records and verifies that mapping does not mutate the original labels.

## Existing data and artifact findings

- Raw training data has no worm records. The two raw test records have zero-based indices 3111 and 17625 (file lines 3112 and 17626).
- `data/processed/test_labeled.csv` already assigns both to DoS; its current supports are DoS 7,460 and R2L 2,885. The training CSV is also consistent. Neither CSV needs regeneration for this mapping fix.
- `models/reports/random_forest_test_report.csv` and `models/reports/xgboost_depth_4_test_report.csv` have DoS support 7,458 and R2L support 2,887. Their corresponding confusion matrices (`random_forest_confusion_matrix.csv` and `xgboost_depth_4_confusion_matrix.csv`) retain that old evaluation taxonomy. They need an approved evaluation rerun before being described as results under the aligned mapping; their values have not been edited.
- MLflow run `063cf70af5c64f0795bb440b1fe0078c` is tagged with `mapping_convention=src.data.preprocessing` and has those old supports in its classification report and run context. Its confusion matrix and stored metrics are historical. Copied/imported model-comparison reports and MLflow imports of historical results also remain historical; their individual provenance must be checked before claiming new-taxonomy scores. The five other saved per-class MLflow reports inspected already use DoS 7,460 and R2L 2,885.
- Saved source-trained models and the XGBoost encoder were created before this fix. That fact alone does not require retraining: official training data contains no worm records, so this mapping change leaves its training targets unchanged. The saved XGBoost encoder contains only DoS, Normal, Probe, R2L and U2R, with no attack-name-to-family mapping. The dashboard uses its existing notebook-based histogram model and does not map raw worm labels.
- Saved pipelines do not contain a literal worm label; that observation alone cannot prove their training provenance. The old source-based MLflow run includes a model snapshot, but the demonstrated mismatch is in test evaluation labels. No model, encoder, preprocessor, SHAP background, processed CSV, saved report, MLflow artifact, or tracking database was regenerated or edited. Existing verification receipts remain historical evidence of their recorded versions.

## Verification

- 14 data-pipeline and input-validator tests passed, including the new worm regression test.
- Read the notebook dictionary without executing it and confirmed notebook and source both assign worm to DoS.
- Compared syntax trees: all other class mappings and all source statements outside the mapping dictionary are unchanged.
- Compared notebook code-cell objects: code, execution counts, and stored outputs are unchanged.
- Searched source, app, config, tests, docs, notebook and saved artifact metadata. No other active worm-to-R2L mapping was found. Old evaluation records are preserved with their historical interpretation documented above.
- `git diff --check` passed. No training or model evaluation was run.

## Exact before and after changes

The following patch records every modified line in the eight existing files. Lines prefixed with `-` are before; lines prefixed with `+` are after. This review document is the only new file.

```diff
diff --git a/README.md b/README.md
index 38e9f80..d96c642 100644
--- a/README.md
+++ b/README.md
@@ -94,7 +94,7 @@ The local NSL-KDD files contain **125,973 training records** and **22,544 test r
 
 Training support is Normal 67,343; DoS 45,927; Probe 11,656; R2L 995; U2R 52. Minority-class results are essential to interpreting overall metrics.
 
-The notebook and source module disagree on the two test records labeled `worm`: the notebook assigns DoS and the module assigns R2L. See the handoff before comparing their class counts or scores.
+The notebook and source module both assign `worm` to DoS. Historical source-based test reports used R2L for two records and remain unchanged; see [the mapping review](docs/WORM_MAPPING_REVIEW.md) before comparing their class counts or scores.
 
 The isolated notebook run reproduced the histogram experiment's **85.04% accuracy, 83.97% weighted F1, and 85.90% weighted precision**. The saved [XGBoost test report](models/reports/xgboost_depth_4_test_report.csv) records **79.06% accuracy and 0.6127 macro F1**, with R2L recall about 14.51% and U2R recall about 23.88%. These describe separate experiments with different feature/mapping paths. No new metric was calculated for this documentation update.
 
diff --git a/docs/MLFLOW.md b/docs/MLFLOW.md
index 29f5786..8fd0a58 100644
--- a/docs/MLFLOW.md
+++ b/docs/MLFLOW.md
@@ -85,7 +85,7 @@ Every command accepts `--store-dir` to choose another dedicated local store. Not
 ## Interpretation and scope
 
 - Validation/CV metrics and test metrics describe different evaluation scopes. Filter before comparing them.
-- The notebook's 32-feature model path and source module's 41-feature path retain their existing mapping differences, including `worm`. Tracking does not make those experiments directly comparable or repair prior test-set use.
+- The notebook's 32-feature model path and source module's 41-feature path now agree that `worm` is DoS. Historical source-based runs retain their old labels and metrics; see [the mapping review](WORM_MAPPING_REVIEW.md). Different feature/model paths and prior test-set use still limit comparisons.
 - Historical imports are records of existing files, not newly reproduced scores or new training runs.
 - The dashboard and saved application artifacts remain unchanged.
 - SQLite and local artifact paths are appropriate for this local setup. Sharing the repository alone does not share the ignored tracking database or artifacts.
diff --git a/docs/NOTEBOOK_PRESENTATION_REVIEW.md b/docs/NOTEBOOK_PRESENTATION_REVIEW.md
index 428ec63..a4de575 100644
--- a/docs/NOTEBOOK_PRESENTATION_REVIEW.md
+++ b/docs/NOTEBOOK_PRESENTATION_REVIEW.md
@@ -29,7 +29,7 @@ These were documented, not repaired:
 3. Test results influenced feature and parameter decisions; these are exploratory benchmark results, not an untouched final holdout.
 4. Custom metric printouts reverse R2L and U2R after encoding. The observed order is DoS=0, Normal=1, Probe=2, R2L=3, U2R=4. The logistic baseline also filters string targets using integer IDs, producing an empty-class metric.
 5. The notebook separately fits training and test LabelEncoders. Notebook XGBoost outputs warn that `class_weight` is unused. SMOTE interpolates already one-hot-encoded inputs.
-6. The notebook maps `worm` to DoS; the source data module maps it to R2L. Two test records are affected.
+6. At the original presentation review, the source module assigned two `worm` test records to R2L. It now matches the notebook: DoS. Historical outputs remain unchanged; see [the mapping review](WORM_MAPPING_REVIEW.md).
 7. Nine features are removed from the notebook's training frame only. The recorded consistency check therefore reports 32 training columns versus 41 test columns. Existing transformers choose named inputs, but the frame schemas differ.
 8. The saved grid-search best parameters differ from the displayed histogram-model parameters. No selection was changed during editing.
 9. Notebook exports go to `data/processed/`; application artifacts are loaded from `models/artifacts/`. The SHAP background artifact has no regeneration code in the inspected source.
diff --git a/docs/NOTEBOOK_REPRODUCIBILITY.md b/docs/NOTEBOOK_REPRODUCIBILITY.md
index 8b2c3dc..14dc2c9 100644
--- a/docs/NOTEBOOK_REPRODUCIBILITY.md
+++ b/docs/NOTEBOOK_REPRODUCIBILITY.md
@@ -42,7 +42,7 @@ The default kernel budget is two threads/processes; use `--threads` to change it
 
 ## Remaining modeling decisions
 
-The notebook's `worm` mapping remains unchanged and differs from the reusable source module. The histogram configuration remains unchanged even though saved grid-search results differ. Test-guided exploratory feature/model choices are not converted into an untouched-holdout evaluation by these execution fixes. SMOTE treatment of encoded categoricals and the neural validation methodology still warrant modeling review.
+The notebook's `worm` mapping remains unchanged; the reusable source module now agrees on DoS. Historical source-based evaluation results retain the old mapping until an approved rerun (see [the mapping review](WORM_MAPPING_REVIEW.md)). The histogram configuration remains unchanged even though saved grid-search results differ. Test-guided exploratory feature/model choices are not converted into an untouched-holdout evaluation by these execution fixes. SMOTE treatment of encoded categoricals and the neural validation methodology still warrant modeling review.
 
 The dashboard and shared predictor remain separate 32-feature histogram and 41-feature XGBoost paths. This branch does not replace their models or update their interfaces.
 
diff --git a/docs/PROJECT_HANDOFF.md b/docs/PROJECT_HANDOFF.md
index 482f3d5..1e39ec7 100644
--- a/docs/PROJECT_HANDOFF.md
+++ b/docs/PROJECT_HANDOFF.md
@@ -34,7 +34,7 @@ These are follow-up items for the application/model owners. The documentation br
 
 Resolve:
 
-1. The notebook maps `worm` to DoS, while `src/data/preprocessing.py` maps it to R2L. Two test records are affected. Document the chosen taxonomy and regenerate affected reports only after that decision.
+1. Resolved: the notebook is the reference and both paths now map `worm` to DoS. Historical source-based reports still reflect two test records assigned to R2L; regenerate affected evaluations only after approval. See [the mapping review](WORM_MAPPING_REVIEW.md).
 2. The predictor expects 41 inputs; the dashboard uses a 32-feature histogram model. Decide which application model and input contract to support.
 3. The histogram configuration differs from the recorded best grid-search settings. Choose intentionally rather than replacing it merely because a search reported another setting.
 4. Define artifact metadata: algorithm, input names/order, preprocessing, class mapping, dependency versions, training configuration, mapping version, and evaluation provenance.
diff --git a/notebooks/01_Data_Collection_and_Understanding.ipynb b/notebooks/01_Data_Collection_and_Understanding.ipynb
index cfc6caf..9906f9d 100644
--- a/notebooks/01_Data_Collection_and_Understanding.ipynb
+++ b/notebooks/01_Data_Collection_and_Understanding.ipynb
@@ -3210,7 +3210,7 @@
     "\n",
     "The histogram experiment achieved 85.04% accuracy, but the per-class report shows why overall performance alone is insufficient for rare attacks. We also observed differences between the training and test distributions.\n",
     "\n",
-    "The results describe an exploratory study on a historical benchmark. They do not establish performance on modern live traffic. The notebook and reusable data module still use different family assignments for `worm`, and the 32-feature histogram dashboard and 41-feature XGBoost predictor remain separate model paths.\n",
+    "The results describe an exploratory study on a historical benchmark. They do not establish performance on modern live traffic. The notebook and reusable data module now both assign `worm` to DoS. Historical source-based evaluation reports retain the old labels until an approved rerun. The 32-feature histogram dashboard and 41-feature XGBoost predictor remain separate model paths.\n",
     "\n",
     "Environment details and execution evidence are available in [the reproduction guide](../docs/NOTEBOOK_REPRODUCIBILITY.md)."
    ]
diff --git a/src/data/preprocessing.py b/src/data/preprocessing.py
index e95c471..1b50a75 100644
--- a/src/data/preprocessing.py
+++ b/src/data/preprocessing.py
@@ -19,6 +19,7 @@ ATTACK_MAPPING = {
     "apache2": "DoS",
     "processtable": "DoS",
     "udpstorm": "DoS",
+    "worm": "DoS",
 
     # Probe
     "ipsweep": "Probe",
@@ -44,7 +45,6 @@ ATTACK_MAPPING = {
     "httptunnel": "R2L",
     "sendmail": "R2L",
     "named": "R2L",
-    "worm": "R2L",
 
     # U2R
     "buffer_overflow": "U2R",
diff --git a/tests/test_data_pipeline.py b/tests/test_data_pipeline.py
index 2952783..071e124 100644
--- a/tests/test_data_pipeline.py
+++ b/tests/test_data_pipeline.py
@@ -55,4 +55,12 @@ def test_expected_attack_classes():
 
     expected = {"Normal", "DoS", "Probe", "R2L", "U2R"}
 
-    assert set(y.unique()) == expected
\ No newline at end of file
+    assert set(y.unique()) == expected
+
+def test_worm_records_map_to_dos():
+    _, test = load_raw_data()
+    worm_records = test.loc[test["label"].eq("worm")]
+    assert len(worm_records) == 2
+    mapped = map_attack_labels(worm_records)
+    assert mapped["label"].eq("DoS").all()
+    assert worm_records["label"].eq("worm").all()
```
