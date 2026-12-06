# Deploy SentinelNet to Streamlit Community Cloud

The existing Community Cloud app is [SentinelNet-AI](https://sentinelnet-ai-alb7ksci9gbcmcbjcpswmp.streamlit.app/). The source includes three pages: the prediction demo, Data Analysis, and Attack Insights. The two analysis pages were added in Omar's commit `5e93401`. Their directory must be lowercase `dashboard/pages/` for automatic page discovery on Linux. The current hosted commit must be verified in Cloud logs; the URL alone does not identify a revision.

## Deployment files

- Entrypoint: `dashboard/app.py`.
- Additional pages: `dashboard/pages/Data_analysis.py` and `dashboard/pages/Attack_insights.py`. Capital `Pages` can work on Windows but is a different directory on Linux. Keep the entrypoint unchanged.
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

The original deployment PR is merged. Make further deployment changes on a focused branch, review them in a pull request, and merge into `main`. The page-discovery fix is on `fix/streamlit-page-discovery`; it will not reach a Cloud app configured for `main` until merged.

The production configuration should remain repository `mina297/SentinelNet-AI`, branch `main`, entrypoint `dashboard/app.py`, Python 3.13. A preview branch is a separate deployment decision; a branch existing only on your computer is not available to Community Cloud.

## 2. Check the existing Cloud app or create one if needed

1. Open [Streamlit Community Cloud](https://share.streamlit.io/).
2. Sign in and connect the GitHub account that can access `mina297/SentinelNet-AI`. Complete GitHub authorization in your own account.
3. Open the existing app and its settings/logs. Use **Create app** only if there is no existing deployment; a new URL is not required for a code update.
4. Enter **Repository:** `mina297/SentinelNet-AI`.
5. Confirm **Branch:** `main`.
6. Enter **Main file path:** `dashboard/app.py`.
7. Open **Advanced settings**, select **Python 3.13**, and leave Secrets empty for this version. Save the settings.
8. Keep the existing subdomain unless the team deliberately changes deployments. The registered app URL is `https://sentinelnet-ai-alb7ksci9gbcmcbjcpswmp.streamlit.app/`.
9. For a new app, click **Deploy**. For an existing app, a push/merge to its configured branch should trigger an automatic update. Check Cloud logs for the repository, branch, app path and deployed revision. Reboot only if the update has stalled after checking the configuration and logs; do not retrain a model to resolve navigation.

The main file path includes `dashboard/`; it is not root `app.py` and not a local Windows path. Type the repository or branch manually if it is absent from the suggestions.

## 3. Verify the hosted app

- Open [the existing app](https://sentinelnet-ai-alb7ksci9gbcmcbjcpswmp.streamlit.app/). Confirm the title and training-category chart appear on the prediction page.
- Confirm the sidebar navigation includes the prediction page, Data Analysis, and Attack Insights. Open both analysis pages and check their dataset views.
- Open the input groups and click **Predict** with the defaults.
- Confirm the predicted class, confidence/probabilities, and SHAP explanation appear without an exception.
- Change a few valid inputs and predict again.
- Use `https://sentinelnet-ai-alb7ksci9gbcmcbjcpswmp.streamlit.app/` in the presentation unless a different deployment is explicitly verified and chosen.

The existing URL is recorded in GitHub's About website setting. Local page and prediction/SHAP checks do not establish the deployed commit. Confirm the live revision after merging the fix and record the actual Cloud log evidence; an HTTP 200 response or an unchanged URL does not prove the latest Python code is running.

## Local deployment-environment check

```powershell
py -3.13 -m venv .venv-streamlit
.\.venv-streamlit\Scripts\python.exe -m pip install -r dashboard/requirements.txt
.\.venv-streamlit\Scripts\python.exe -m pip check
.\.venv-streamlit\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1
```

This dedicated environment leaves the notebook and MLflow environments separate. It is ignored by Git.

## Earlier deployment validation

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
- **Missing analysis pages:** check the Git-tracked directory is exactly `dashboard/pages/`, not `dashboard/Pages/`, and that the app runs `dashboard/app.py` from the branch containing those files. No model change or new URL is required for this discovery fix.

Official references: [deployment form and Python settings](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy), [dependency discovery](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies), and [GitHub file limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).

## Page-discovery update verification

Before merging this fix, check the exact lowercase directory spelling and exercise navigation to all three pages in the pinned dashboard environment. The prediction page must still return its class, probabilities and SHAP explanation. The page scripts are moved without editing their contents; all model/data artifacts and notebook code/outputs remain unchanged. After merging into `main`, verify the hosted revision in Cloud logs and repeat the three-page browser check.

Local verification for this fix passed six pytest tests and four notebook safety subtests. The same three-page navigation and prediction/SHAP assertions also passed in the pinned dashboard runtime. Exact directory-case checks run independently of Windows case-insensitive path lookup. Hash checks confirmed both moved page scripts, the main app, source modules, datasets, model/report files and prior MLflow files are unchanged. Notebook code cells and stored outputs are identical; only the opening markdown cell gained the app link. Existing display/encoder/deprecation warnings remain. These local checks do not certify the deployed revision; the post-merge Cloud log/browser check is still required.
