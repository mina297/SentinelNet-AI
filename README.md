<p align="center">
  <a href="https://sentinelnet-ai-alb7ksci9gbcmcbjcpswmp.streamlit.app/"><img src="docs/assets/hero.svg" width="100%" alt="SentinelNet AI. Reads one network connection, names the attack, shows its reasons. Animated connections flow into a shield and are sorted into Normal, DoS, Probe, R2L and U2R."></a>
</p>

<p align="center">
  <a href="https://sentinelnet-ai-alb7ksci9gbcmcbjcpswmp.streamlit.app/"><img src="https://img.shields.io/badge/Live_demo-open_the_app-10B981?style=for-the-badge&logo=streamlit&logoColor=white&labelColor=1E293B" alt="Live demo: open the app"></a>
  <a href="notebooks/01_Data_Collection_and_Understanding.ipynb"><img src="https://img.shields.io/badge/Notebook-read_the_analysis-2A93D5?style=for-the-badge&logo=jupyter&logoColor=white&labelColor=1E293B" alt="Notebook: read the analysis"></a>
  <img src="https://img.shields.io/badge/Python-3.13-334155?style=for-the-badge&logo=python&logoColor=white&labelColor=1E293B" alt="Python 3.13">
</p>

<p align="center">
  <a href="#can-it-catch-an-attack-it-has-never-seen">Results</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#run-it-yourself">Run it</a> ·
  <a href="#use-it-from-python">Python API</a> ·
  <a href="#what-it-does-not-do-yet">Limits</a> ·
  <a href="#documentation">Docs</a>
</p>

SentinelNet AI is an explainable network intrusion classifier. Give it the features of one connection and it answers **Normal, DoS, Probe, R2L or U2R**, with a probability for each class and a chart of the features that drove the decision.

It is trained on 125,973 labelled connections from the NSL-KDD benchmark and built as a Data Science graduation project for the Digital Egypt Pioneers Initiative (DEPI).

## It tells you why

Here the app is given a burst of half-open connections: `flag = S0`, 511 connections in two seconds, every one failing with a SYN error. It answers **DoS, 95.8% confidence**, and SHAP shows the evidence, led by the connection flag.

<p align="center">
  <img src="docs/assets/dashboard-explanation.png" width="100%" alt="SentinelNet dashboard explaining a DoS prediction. The flag feature adds 2.34 to the DoS score, serror_rate adds 1.37 and count adds 1.24.">
</p>

Two more pages let you explore the data behind the model.

| Data Analysis | Attack Insights |
|:---:|:---:|
| <img src="docs/assets/dashboard-data-analysis.png" alt="Data Analysis page with connection totals, a 46.54% attack rate and the attack distribution chart"> | <img src="docs/assets/dashboard-attack-insights.png" alt="Attack Insights page with tabs for families, subtypes, services, behaviour, difficulty and train versus test"> |
| Class balance, protocols and top services | Subtypes, error rates, difficulty, train vs test |

## Can it catch an attack it has never seen?

The test set contains **17 attack types that do not appear in the training data**, including `apache2`, `mscan`, `snmpguess` and `httptunnel`. The dashboard model still flags **83% of those connections as attacks**, while raising false alarms on 2.9% of normal traffic.

<p align="center">
  <img src="docs/assets/unseen-attacks.svg" width="100%" alt="Of every 100 connections from unseen attack types, 49 are caught in the right family, 34 are caught but put in the wrong family, and 17 are missed.">
</p>

### Two models, one test set

Both saved models were scored on all 22,544 records of KDDTest+.

| | Accuracy | Macro F1 | Weighted F1 | Features | Used by |
|---|:---:|:---:|:---:|:---:|---|
| **Histogram gradient boosting** | **85.04%** | **0.747** | **0.840** | 32 | Dashboard |
| XGBoost, depth 4 | 79.06% | 0.613 | 0.761 | 41 | Python predictor |

Accuracy hides the hardest part of the problem. R2L has only 995 training examples and U2R only 52, and that is where both models struggle.

<p align="center">
  <img src="docs/assets/recall-by-class.svg" width="100%" alt="Recall by class, histogram boosting versus XGBoost. Normal 97% and 97%, DoS 86% and 84%, Probe 91% and 69%, U2R 64% and 24%, R2L 38% and 15%.">
</p>

> [!IMPORTANT]
> These are exploratory benchmark results. Test-set behaviour informed some feature and model choices, so the scores are not an untouched-holdout estimate, and they do not predict performance on modern live traffic.

<details>
<summary><b>See the full confusion matrix</b></summary>
<br>
<p align="center">
  <img src="docs/assets/confusion-matrix.svg" width="100%" alt="Confusion matrix of the dashboard model. 1,363 of 2,885 R2L connections are predicted Normal, the largest single error.">
</p>

The largest single error is R2L read as Normal: 1,363 of 2,885 connections.

</details>

<details>
<summary><b>Reproduce the unseen-attack numbers</b></summary>
<br>

Run from the repository root, in the dashboard environment described [below](#run-it-yourself):

```python
import joblib
import pandas as pd

train = pd.read_csv("data/processed/train_labeled.csv")
test = pd.read_csv("data/processed/test_labeled.csv")
model = joblib.load("models/artifacts/final_model.pkl")

classes = {0: "DoS", 1: "Normal", 2: "Probe", 3: "R2L", 4: "U2R"}
features = list(model.named_steps["preprocessing"].feature_names_in_)
test["predicted"] = [classes[c] for c in model.predict(test[features])]

unseen = test[~test["label"].isin(train["label"])]
normal = test[test["attack_type"] == "Normal"]
print("Unseen attack types: ", unseen["label"].nunique())
print("Unseen connections:  ", len(unseen))
print("Flagged as an attack:", round((unseen["predicted"] != "Normal").mean(), 3))
print("Correct family:      ", round((unseen["predicted"] == unseen["attack_type"]).mean(), 3))
print("False alarm rate:    ", round((normal["predicted"] != "Normal").mean(), 3))
```

```text
Unseen attack types:  17
Unseen connections:   3750
Flagged as an attack: 0.831
Correct family:       0.487
False alarm rate:     0.029
```

</details>

<details>
<summary><b>How to compare these with other reports in the repository</b></summary>
<br>

- The dashboard model's weighted precision is 85.90%, matching the notebook's recorded result.
- XGBoost figures come from the [saved test report](models/reports/xgboost_depth_4_test_report.csv), re-evaluated after `worm` was mapped to DoS. See [the rerun report](docs/WORM_EVALUATION_RERUN.md).
- The Random Forest reports are historical. They still count two `worm` records as R2L, and the original model file is missing, so they are left out of the table above. See [the mapping review](docs/WORM_MAPPING_REVIEW.md).
- Scores near 99.9% in `models/reports/` are validation or cross-validation results on training data, not test results.

</details>

## How it works

```mermaid
flowchart LR
    D[("NSL-KDD<br/>148,517 records")] --> V["Load and validate<br/>map attack names to 5 classes"]
    V --> A["32 features<br/>ordinal encoding"]
    V --> B["41 features<br/>one-hot and scaling"]
    A --> H["Histogram<br/>gradient boosting"]
    B --> X["XGBoost"]
    H --> S["SHAP explanation"]
    S --> UI["Streamlit dashboard"]
    X --> P["Python predictor"]

    classDef data fill:#1E293B,stroke:#94A3B8,color:#F8FAFC
    classDef green fill:#064E3B,stroke:#10B981,color:#F8FAFC
    classDef blue fill:#0C3A5B,stroke:#2A93D5,color:#F8FAFC
    class D,V data
    class A,H,S,UI green
    class B,X,P blue
```

The dashboard and the Python predictor are **two separate paths** with different models and inputs, so the same connection can get different answers from each.

| Class | What it means | Training | Test |
|---|---|---:|---:|
| **Normal** | Legitimate traffic | 67,343 | 9,711 |
| **DoS** | Floods a service so real users cannot reach it | 45,927 | 7,460 |
| **Probe** | Scans for open ports and weaknesses | 11,656 | 2,421 |
| **R2L** | A remote machine tries to get into a local account | 995 | 2,885 |
| **U2R** | A normal user tries to become root | 52 | 67 |

The notebook also covers logistic regression, oversampling, SMOTE, a 540-fit grid search and a neural network. Experiments can be logged with [MLflow](docs/MLFLOW.md).

## Run it yourself

**Fastest:** [open the live app](https://sentinelnet-ai-alb7ksci9gbcmcbjcpswmp.streamlit.app/). Nothing to install.

**Dashboard on your machine** (Python 3.13):

```powershell
git clone https://github.com/mina297/SentinelNet-AI.git
cd SentinelNet-AI
py -3.13 -m venv .venv-streamlit
.\.venv-streamlit\Scripts\python.exe -m pip install -r dashboard/requirements.txt
.\.venv-streamlit\Scripts\python.exe -m streamlit run dashboard/app.py
```

<details>
<summary><b>macOS and Linux</b></summary>
<br>

```bash
git clone https://github.com/mina297/SentinelNet-AI.git
cd SentinelNet-AI
python3.13 -m venv .venv-streamlit
.venv-streamlit/bin/python -m pip install -r dashboard/requirements.txt
.venv-streamlit/bin/python -m streamlit run dashboard/app.py
```

The repository also includes a [Dev Container](.devcontainer/devcontainer.json) that starts the dashboard.

</details>

<details>
<summary><b>Notebook, Python predictor and tests</b></summary>
<br>

This uses a separate, larger environment. The lock file was verified on Windows with Python 3.13 and is not a cross-platform lock.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-notebook-lock.txt
.\.venv\Scripts\python.exe -m notebook
```

Run the notebook in isolation, without changing its committed outputs:

```powershell
.\.venv\Scripts\python.exe tools/verify_notebook.py --stage data     # no model training
.\.venv\Scripts\python.exe tools/verify_notebook.py --stage models   # no grid search or neural network
.\.venv\Scripts\python.exe tools/verify_notebook.py --stage full     # every cell, including 540 grid fits
```

Each run is saved under the ignored `reports/notebook-runs/` folder. Running the notebook interactively writes its exports to `data/processed/` unless `SENTINELNET_NOTEBOOK_OUTPUT_DIR` is set. Details are in the [reproduction guide](docs/NOTEBOOK_REPRODUCIBILITY.md).

Run the test suite. The MLflow tests also need `requirements-mlflow.txt`:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-mlflow.txt
.\.venv\Scripts\python.exe -B -m pytest -p no:cacheprovider -q
```

</details>

<details>
<summary><b>Deploy or package it</b></summary>
<br>

The Streamlit Community Cloud entry point is `dashboard/app.py`, with pinned dependencies in `dashboard/requirements.txt`. Follow the [deployment guide](docs/STREAMLIT_DEPLOYMENT.md).

To create a source archive from the current commit:

```powershell
git archive --format=zip --prefix=SentinelNet-AI/ --output=SentinelNet-AI-source.zip HEAD
```

The archive leaves out the local MLflow store. See the [submission check](docs/SUBMISSION_READINESS.md) for its contents and tested scope.

</details>

## Use it from Python

Run this from the repository root in the notebook environment. It classifies one record from the training data:

```python
from src.api.predictor import predict_attack
from src.data.loader import load_raw_data

train, _ = load_raw_data()
connection = train.iloc[0].drop(labels=["label", "difficulty"]).to_dict()

result = predict_attack(connection)
print(result["predicted_attack"], result["confidence"])
```

```text
Normal 0.9997
```

`result["probabilities"]` holds the score for all five classes. The input needs the 41 features listed in [`src/data/schema.py`](src/data/schema.py). Never pass `label`, `difficulty` or `attack_type` as features.

## What it does not do yet

| Today | Planned |
|---|---|
| Classifies connection features you enter or load | Capturing live traffic |
| Explains each dashboard prediction with SHAP | IP reputation from AbuseIPDB |
| Runs two separate models | One shared model and input contract |
| Provides Python functions | Vulnerability context (NVD/CVE) and risk prioritisation |

NSL-KDD is a historical benchmark. Treat SentinelNet as a study and a demonstration, not as protection for a real network.

## Repository map

```text
SentinelNet-AI/
├── dashboard/      Streamlit app: prediction, Data Analysis, Attack Insights
├── notebooks/      The full analysis and experiments
├── src/
│   ├── data/       Schema, loading, attack mapping, validation
│   ├── features/   Encoding and scaling
│   ├── models/     Training, tuning, cross-validation, evaluation
│   ├── api/        Single and batch prediction
│   └── tracking/   MLflow integration
├── models/         Saved models and evaluation reports
├── data/           NSL-KDD files, raw and labelled
├── tests/          Automated checks
├── tools/          Notebook verification and MLflow commands
└── docs/           Guides and evidence
```

## Documentation

| I want to... | Read |
|---|---|
| Understand the code layout | [Project guide](docs/PROJECT_GUIDE.md) |
| Reproduce the notebook | [Reproduction guide](docs/NOTEBOOK_REPRODUCIBILITY.md) and [verification receipt](docs/NOTEBOOK_VERIFICATION.json) |
| Track experiments | [MLflow guide](docs/MLFLOW.md) |
| Deploy the app | [Deployment guide](docs/STREAMLIT_DEPLOYMENT.md) |
| Pick up the next task | [Team handoff](docs/PROJECT_HANDOFF.md) |
| Check what was tested | [Submission check](docs/SUBMISSION_READINESS.md) |
| See the original plan | [Team work distribution](SentinelNet_Team_Work_Distribution.md) (historical) |

**Contributing:** branch from an updated `main`, include test evidence in your pull request, and agree model or interface changes with their owners. Keep credentials out of Git.

**Data:** [NSL-KDD](https://www.unb.ca/cic/datasets/nsl.html) from the Canadian Institute for Cybersecurity, downloaded through [Kaggle](https://www.kaggle.com/datasets/hassan06/nslkdd). Features are described in the [KDD Cup 99 task](https://kdd.ics.uci.edu/databases/kddcup99/task.html).

<p align="center"><br><b><a href="https://sentinelnet-ai-alb7ksci9gbcmcbjcpswmp.streamlit.app/">Try SentinelNet AI →</a></b></p>
