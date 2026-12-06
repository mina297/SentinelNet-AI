# SentinelNet project guide

The project lives directly in the `SentinelNet-AI/` repository root. There is no double-nested project directory in the current checkout.

## Reading order

1. [README](../README.md): current status and commands.
2. [Notebook](../notebooks/01_Data_Collection_and_Understanding.ipynb): analysis narrative and experiments.
3. [Reproduction guide](NOTEBOOK_REPRODUCIBILITY.md) and [verification receipt](NOTEBOOK_VERIFICATION.json): execution procedure and recorded evidence.
4. [Team handoff](PROJECT_HANDOFF.md): remaining decisions and role-based follow-up.
5. [Presentation review](NOTEBOOK_PRESENTATION_REVIEW.md): historical record of the presentation-only branch. Its execution limitations are a snapshot predating the reproducibility fixes.

## Repository layout

```text
SentinelNet-AI/
|-- dashboard/
|   |-- app.py                   Prediction and SHAP demo
|   `-- pages/                   Data Analysis and Attack Insights
|-- data/
|   |-- raw/                     Original train/test files
|   `-- processed/               Labeled CSVs and direct notebook exports
|-- docs/                        Navigation, reproduction, and handoff
|-- models/
|   |-- artifacts/               Saved application models and SHAP background
|   `-- reports/                 Model comparison and evaluation CSVs
|-- notebooks/                   Presented analysis notebook
|-- reports/                    Generated local verification/submission files (ignored)
|-- src/
|   |-- data/                    Schema, loading, mapping, validation
|   |-- features/                Reusable encoding and scaling
|   |-- models/                  Training, experiments, CV, evaluation
|   `-- api/                     Python inference functions and predictor tests
|-- tests/                       Data/input/runner tests
|-- tools/verify_notebook.py     Fresh-kernel verification runner
|-- requirements.txt            Existing application dependencies
|-- requirements-notebook.txt   Direct notebook/verification dependencies
`-- requirements-notebook-lock.txt  Checked Windows/Python 3.13 versions
```

The final submission cleanup removes empty `.gitkeep` files. Placeholder-only `config/` and `src/scraping/` directories are no longer represented in fresh clones. Generated report folders are created when their commands run. The functional application, source modules, datasets and artifacts are preserved.

## Two inference paths

The shared Python predictor uses 41 features, an XGBoost pipeline, and a saved label encoder. Its schema is in `src/data/schema.py`.

The notebook's histogram experiment and dashboard use 32 features. The dashboard independently loads `final_model.pkl` and `shap_background.pkl`; it does not call the shared XGBoost predictor.

Each saved model includes preprocessing in its pipeline, but the two paths are not one integrated inference service. See the [handoff decisions](PROJECT_HANDOFF.md#priority-1-shared-data-and-model-contract) before changing either interface.

## Execution and generated files

Use the repository-root commands in the [README](../README.md). The notebook now discovers the root from its current directory or parents; changing into `notebooks/` is not required.

The verifier writes generated files into a new ignored run directory, leaving the source notebook and committed data/model files unchanged. Direct interactive notebook execution keeps its original export destination unless the output-directory environment variable is supplied. See the [reproduction guide](NOTEBOOK_REPRODUCIBILITY.md) for exact behavior, stage selection, timeouts, and output safeguards.

Ignored local run evidence is not included in a fresh clone. The committed [receipt](NOTEBOOK_VERIFICATION.json) summarizes the prior verification; rerun the relevant stage to generate your own evidence.
