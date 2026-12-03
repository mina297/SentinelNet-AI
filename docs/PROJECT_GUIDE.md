# SentinelNet project guide

The repository root is `SentinelNet-AI/`. The earlier double-nested folder layout is no longer current.

## Reading order

1. Open [the notebook](../notebooks/01_Data_Collection_and_Understanding.ipynb) for the analysis presentation and recorded experiments.
2. Read [the presentation review](NOTEBOOK_PRESENTATION_REVIEW.md) for editing scope and existing execution limitations.
3. Consult [the team work plan](../SentinelNet_Team_Work_Distribution.md) for the proposed workstream boundaries. It is a planning document, not a completion record.

## Folder responsibilities

- `notebooks/`: analysis narrative, experiments, figures, and recorded notebook outputs.
- `data/raw/`: original NSL-KDD training and test records.
- `data/processed/`: labeled CSV exports; the notebook also writes its model exports here.
- `src/data/`: schema, loading, label mapping, and input/dataset validation.
- `src/features/`: reusable categorical encoding and numeric scaling.
- `src/models/`: Random Forest, Extra Trees, and XGBoost training, comparison, cross-validation, and evaluation scripts.
- `src/api/`: Python prediction functions and predictor tests; no HTTP server is defined here.
- `src/scraping/`: reserved placeholder for future work.
- `models/artifacts/`: model files loaded by application components, including histogram and XGBoost artifacts.
- `models/reports/`: saved experiment comparisons and evaluation CSVs.
- `dashboard/`: Streamlit application and its SHAP presentation.
- `tests/`: data-pipeline and input-validation tests. Additional predictor tests live in `src/api/`.
- `config/` and `reports/`: reserved directories, currently placeholders.
- `docs/`: repository navigation and notebook presentation/review notes.

No source files, datasets, models, or teammate-owned folders were moved or renamed during this organization pass. Existing names and import paths remain valid.

## Notebook launch

From the repository root, activate the team's existing environment, then:

```powershell
Set-Location notebooks
python -m notebook
```

This working directory matches the notebook's existing `Path.cwd().parent` assumption. The notebook's saved kernel is Python 3.13.15 (`ml`); this is provenance, not a pinned installation specification.

Running all cells trains multiple models, performs 540 grid-search fits, and writes dataset/model exports. The current requirements omit TensorFlow, SHAP, and pytest. Use the team-approved environment rather than interpreting these launch instructions as a verified fresh installation.

## Application boundaries

The shared predictor loads the 41-feature XGBoost pipeline. The dashboard independently loads the 32-feature histogram pipeline. They are separate inference paths today. AbuseIPDB, NVD/CVE, risk prioritization, and live capture are future work in this checkout.

## Repository overview

The root README contains an older assessment snapshot. Its historical progress checklist and nested paths are superseded by the navigation note at its beginning and this guide. Model and application implementation details remain owned by the corresponding teammates.
