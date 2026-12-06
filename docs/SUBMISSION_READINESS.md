# Final submission check

Checked on **6 December 2026**, from main commit `baebc85b7ad7ea352623a56920ec2a198ee48537`. This records final housekeeping and tested scope; it does not claim that every instructor or scientific requirement is complete. Machine-readable evidence is in [SUBMISSION_VERIFICATION.json](SUBMISSION_VERIFICATION.json).

## Technical checks passed

- Full current pytest suite: **40 passed, 4 subtests passed**, zero failures. The 15 warnings concern existing sklearn artifact/feature-name compatibility and an MLflow/SQLAlchemy deprecation; they are not hidden or treated as failures.
- Dependency checks passed in both the development and pinned dashboard environments.
- Fresh notebook data/preparation stage passed with isolated exports; committed notebook/data/model files were unchanged.
- The same stage passed from the extracted source ZIP without a `.git` directory. The verifier now discovers protected data/model files directly for source archives, including archives unpacked beneath another checkout; Git checkouts retain their existing tracked-file behavior.
- Navigation across the prediction page, Data Analysis and Attack Insights, followed by prediction/confidence/SHAP, passed from the extracted ZIP in the pinned dashboard runtime.
- Live app checks passed for all three pages and a default prediction with confidence and SHAP, using a normal public Streamlit session. This is functional evidence, not a full browser/mobile/accessibility audit.
- Current notebook code cells are identical to the previously completed full check: **55 source code cells**, 540 grid fits, neural training and SHAP. That earlier full run completed on **3 December 2026**. Grid and neural training were not repeated for this housekeeping-only change; fresh data-stage and application checks were run instead.
- Candidate source ZIP integrity, required runtime files, exact lowercase page paths and source syntax were checked. The final archive includes this report and receives a separate commit/file manifest under ignored `reports/submission/`.

## Cleanup and setup changes

- Removed all nine empty `.gitkeep` files: config, dashboard, models, reports, src/api, src/data, src/features, src/models and src/scraping. Empty placeholder-only folders do not appear in fresh Git clones; no functional file was removed.
- Simplified README's duplicated opening and replaced unsupported real-time/threat-intelligence headline claims with the implemented historical-data classification scope. Planned features remain explicitly planned.
- Updated the repository layout for three dashboard pages and removed obsolete placeholder-folder descriptions.
- Changed the Dev Container from Python 3.11 to Python 3.13 and from the incomplete root requirements to pinned dashboard requirements. Setup now fails on installation errors rather than printing an unconditional success message. The startup command uses normal Streamlit defaults for CORS/XSRF settings. This container is for the app demo; notebook and MLflow workflows use their own requirements. JSON and the Microsoft image tag were checked; a Docker/Codespaces rebuild was not executed here.
- Added `.gitattributes` archive exclusion for `mlflow-data/`. Historical run files and the tracking database remain in Git; source ZIPs omit the machine-specific tracking store and duplicate logged-model snapshots. Application artifacts in `models/artifacts/` remain included.
- Ignored generated submission ZIPs and `reports/submission/` so package validation outputs are not accidentally committed.
- Added a regression test for running verification from an archive without Git metadata.

## Source-code submission

Submit the repository link if the form accepts a link:

`https://github.com/mina297/SentinelNet-AI`

For a file upload, use the verified `SentinelNet-AI-source.zip` created under local `reports/submission/`. It contains source, notebook, tests, dependencies, Dev Container configuration, datasets and required application models, with one top-level `SentinelNet-AI/` folder. It excludes `.gitkeep`, `.git`, virtual environments, caches and the local MLflow store. The archive is approximately **6.3 MB**; see its generated manifest for exact size, SHA-256 and source commit.

To regenerate after merging:

```powershell
git archive --format=zip --prefix=SentinelNet-AI/ --output=SentinelNet-AI-source.zip HEAD
```

`git archive` packages the selected committed version, not uncommitted editor changes. Source archives intentionally do not include historical local MLflow runs; the tracking code, import commands and portable model reports are included so another machine can create its own local store. Never upload a local virtual environment or credentials.

Live website:

`https://sentinelnet-ai-alb7ksci9gbcmcbjcpswmp.streamlit.app/`

## Remaining presentation and scientific limitations

The runnable demo and package checks pass. Before claiming full instructor compliance, the team still needs to resolve or clearly disclose these items:

1. **Business understanding:** add an agreed company/user scenario, cost/gain story and action policy. No financial figures were invented during cleanup.
2. **Final evaluation story:** consolidate the presented models into a clearly scoped comparison visual/table, selected-model confusion matrix and presenter transitions. Different feature paths and validation/CV/test scopes must remain distinct.
3. **Evaluation independence:** test behavior informed notebook feature/model choices. Scores remain exploratory; rerunning them does not create an untouched final holdout. Existing rare-class recall and cross-split input overlap limitations remain relevant.
4. **Random Forest:** its original 41-feature saved artifact is missing. Its reports remain historical and are not presented as a refreshed worm=DoS evaluation. No replacement model was trained.
5. **API/report follow-up:** known numeric-domain/categorical validation gaps and inconsistent validator policies remain. The existing standalone evaluation exporter can remove taxonomy/status columns on a future rerun. These component-owner issues were reported in the earlier project review and were not silently refactored as submission cleanup.
6. **Artifact identity:** the dashboard and Python API still use separate 32-feature histogram and 41-feature XGBoost pipelines. Present them accurately, and use the pinned dashboard environment to load its sklearn 1.9.0 artifact.

No model logic, source preprocessing, attack mapping, saved artifacts, raw/processed data, evaluation CSV values, original MLflow runs, notebook code or notebook outputs changed in this cleanup.
