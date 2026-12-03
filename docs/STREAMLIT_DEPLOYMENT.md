# Deploy SentinelNet to Streamlit Community Cloud

This guide deploys the existing Streamlit app. It adds one historical training-category chart above the existing content. The current app is still a single page; the instructor's two audience pages plus a prediction page remain a separate requirement.

## Deployment files

- Entrypoint: `dashboard/app.py`.
- Cloud requirements: `dashboard/requirements.txt`, beside the entrypoint. Community Cloud checks that directory before the repository root, so these runtime pins take precedence over root `requirements.txt`.
- Model: `models/artifacts/final_model.pkl` (206,721 bytes). The pipeline already contains its preprocessing.
- SHAP background: `models/artifacts/shap_background.pkl` (27,995 bytes).
- Chart source: `data/processed/train_labeled.csv`; only `attack_type` is read for the chart.

All required files are tracked by Git. Paths are resolved from `dashboard/app.py` to the repository root, with no machine-specific absolute paths. No model or dataset was moved or regenerated. The standalone preprocessor and XGBoost artifacts remain in the repository, but this dashboard does not load them.

## Runtime

Select **Python 3.13** in Community Cloud's Advanced settings.

The dashboard requirements pin Streamlit, SHAP, joblib, pandas, NumPy, Matplotlib, SciPy, and scikit-learn. The scikit-learn pin is **1.9.0**, matching the saved histogram pipeline. The original root dependency list omitted SHAP; the notebook/MLflow Windows locks include tools and platform-specific packages that are unsuitable as the cloud app's requirements.

No API keys or secrets are needed by the current app. The deployment does not implement AbuseIPDB, NVD, email alerts, or MLflow hosting. No Linux `packages.txt` dependency has been identified for this app's runtime.

## 1. Publish the prepared files to GitHub

The repository is `https://github.com/mina297/SentinelNet-AI`.

The deployment work is on `deploy/streamlit-community-cloud`. Review and commit the deployment files, push the branch, and open a pull request to `main`. Once that pull request is merged, use `main` for the stable deployment.

If deploying a preview before merging, first push the deployment branch and select that branch in Cloud. A branch existing only on your computer cannot be deployed by Community Cloud.

## 2. Create the Cloud app

1. Open [Streamlit Community Cloud](https://share.streamlit.io/).
2. Sign in and connect the GitHub account that can access `mina297/SentinelNet-AI`. Complete GitHub authorization in your own account.
3. Click **Create app**, then **Yup, I have an app** if prompted.
4. Enter **Repository:** `mina297/SentinelNet-AI`.
5. Enter **Branch:** `main` after the deployment PR is merged. For a pushed pre-merge preview, enter `deploy/streamlit-community-cloud` instead.
6. Enter **Main file path:** `dashboard/app.py`.
7. Open **Advanced settings**, select **Python 3.13**, and leave Secrets empty for this version. Save the settings.
8. Optionally choose an available app subdomain. Its availability is determined by Streamlit; no app URL is assumed in advance.
9. Click **Deploy** and inspect the build logs.

The main file path includes `dashboard/`; it is not root `app.py` and not a local Windows path. Type the repository or branch manually if it is absent from the suggestions.

## 3. Verify the hosted app

- Confirm the title and the training-category count chart appear above the existing description.
- Open the input groups and click **Predict** with the defaults.
- Confirm the predicted class, confidence/probabilities, and SHAP explanation appear without an exception.
- Change a few valid inputs and predict again.
- Copy the actual assigned `https://....streamlit.app` URL for the presentation.

A local smoke check is not evidence of hosted deployment. There was no existing Streamlit Cloud app URL supplied for this work; a live URL can only be confirmed after completing the account/deployment steps.

## Local deployment-environment check

```powershell
py -3.13 -m venv .venv-streamlit
.\.venv-streamlit\Scripts\python.exe -m pip install -r dashboard/requirements.txt
.\.venv-streamlit\Scripts\python.exe -m pip check
.\.venv-streamlit\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1
```

This dedicated environment leaves the notebook and MLflow environments separate. It is ignored by Git.

## Validation performed

- Installed the dashboard requirements into an isolated Python 3.13.14 Windows environment; `pip check` passed.
- Streamlit AppTest passed startup, the default prediction, and rendering the SHAP explanation with scikit-learn 1.9.0.
- Confirmed one training-category chart appears before the existing description and verified its counts against the tracked training CSV.
- Compared predictions and probabilities for 100 existing test records between the original environment and deployment environment; labels matched exactly and probabilities matched at 1e-12 tolerance. This is a compatibility check, not a new model evaluation.
- Compared Python syntax trees to verify the original app statements are unchanged apart from path resolution and the inserted chart.
- Model, data, notebook, and source-module files remained unchanged. `git diff --check` passed.
- A pip dry run resolved binary Linux x86-64 wheels for Python 3.13. This checks dependency availability; it does not execute the app on Linux.

The original app still emits dataframe conversion and encoder feature-name warnings during local execution, but AppTest completed without exceptions. Hosted startup and interaction must still be checked after deployment.

## File sizes and GitHub

The largest saved model, `xgboost_pipeline.joblib`, is 2,076,848 bytes (about 2 MB), although the dashboard uses the much smaller histogram pipeline. The dashboard's model and background together are 234,716 bytes. These files are far below GitHub's 50 MiB warning and 100 MiB regular-Git file limit; they do not need Git LFS for size.

## Troubleshooting

- **Missing module:** confirm the selected branch contains `dashboard/requirements.txt`, including `shap`, and the main file path is correct.
- **Model loading/version error:** confirm Python 3.13 and scikit-learn 1.9.0. Do not retrain or replace the model just to bypass an environment mismatch.
- **File not found:** confirm the two model files and training CSV are committed on the deployed branch, with the same filename capitalization.
- **Build fails on Windows packages:** use the app-specific requirements, not `requirements-mlflow-lock.txt` or the notebook Windows lock.
- **Old app content:** confirm the app is tracking the branch containing the deployment changes; read Cloud's build logs.
- **Three-page rubric:** successfully deploying this app does not create the two missing audience pages.

Official references: [deployment form and Python settings](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy), [dependency discovery](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies), and [GitHub file limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).
