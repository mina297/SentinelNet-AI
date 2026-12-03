# SentinelNet team handoff

Status checked on **3 December 2026**, following the merge of notebook presentation PR #5 and reproducibility PR #6. This document records repository evidence and suggested follow-up roles. Member names, deadlines, and acceptance by specific people have not been supplied.

## Completed work

- **Notebook presentation:** title, linked contents, numbered sections, readable code, historical summary, and preserved experiment outputs.
- **Execution fixes:** root discovery, matching feature frames, training-only target encoding, corrected metric labels, neural seed, and an executable histogram SHAP explanation.
- **Reproduction:** isolated Python 3.13 environment, exact Windows dependency lock, fresh-kernel stage runner, output safeguards, and verification receipt.
- **Data modules:** schema, loading, mapping, feature/target separation, and initial validators.
- **ML modules:** preprocessing pipelines, training/validation experiments, XGBoost cross-validation, saved artifacts, and evaluation reports.
- **Application pieces:** single/batch XGBoost Python prediction and a separate Streamlit histogram-model demonstration.
- **Tests:** data, input, prediction, and notebook-runner checks.

## Evidence and its limits

The [committed receipt](NOTEBOOK_VERIFICATION.json) records a successful 49-cell full notebook execution, including 540 grid fits and neural training. The initial full run used Agg; a subsequent model-stage run verified four embedded plots using the corrected inline backend. It also records 29 passing tests and four output-safety subtests. No complete search was repeated solely for the renderer change.

The fresh histogram output reproduced 85.04% accuracy, 83.97% weighted F1, and 85.90% weighted precision. The notebook's historical opening summary was retained. These are exploratory benchmark results; previously consulted test results are not made independent by executing the notebook again.

A documentation-stage smoke check used Streamlit AppTest to start the existing dashboard and trigger its default Predict action. Both completed without an application exception. This checks that code path only; it does not validate browser layout, arbitrary inputs, deployment, model calibration, or application-wide integration.

That smoke check emitted:

- Saved scikit-learn 1.9.0 estimators loaded by the checked 1.9.1 environment.
- Arrow conversion messages for the mixed-type transposed input display.
- Feature-name warnings involving the saved ordinal encoder.

These are follow-up items for the application/model owners. The documentation branch does not suppress warnings, replace artifacts, or certify cross-version model compatibility.

## Priority 1: shared data and model contract

**Suggested owners:** Data/QA and ML roles, with dashboard-owner agreement.

Resolve:

1. Resolved: the notebook is the reference and both paths now map `worm` to DoS. Historical source-based reports still reflect two test records assigned to R2L; regenerate affected evaluations only after approval. See [the mapping review](WORM_MAPPING_REVIEW.md).
2. The predictor expects 41 inputs; the dashboard uses a 32-feature histogram model. Decide which application model and input contract to support.
3. The histogram configuration differs from the recorded best grid-search settings. Choose intentionally rather than replacing it merely because a search reported another setting.
4. Define artifact metadata: algorithm, input names/order, preprocessing, class mapping, dependency versions, training configuration, mapping version, and evaluation provenance.

Completion evidence: one agreed contract and a test showing that the same record receives the same prediction through the shared interface and application. Keep separate experimental models clearly identified if the team retains both.

## Priority 2: prediction and dashboard integration

**Suggested owners:** ML and Application roles, supported by Data/QA.

- Connect application inference to the agreed prediction interface.
- Validate or regenerate application artifacts in the approved environment, addressing version warnings.
- Standardize numeric/categorical domain checks and unexpected-column behavior across validators.
- Check single and batch inputs, missing artifacts, invalid inputs, class/probability alignment, and SHAP compatibility.
- Decide how the SHAP background is generated and versioned with the model.
- Fix display warnings and review browser layout in the dashboard's own branch.

Completion evidence: application smoke checks plus real end-to-end prediction tests using the agreed model and artifact metadata. Existing predictor tests alone do not validate the separate dashboard model.

## Priority 3: threat intelligence and priority policy

**Suggested owner:** Threat Intelligence/Risk role, with Application integration support.

- Implement AbuseIPDB lookups for separately supplied valid IP metadata, including credentials, caching, rate limits, timeouts, provenance, and unavailable states.
- Implement NVD/CVE contextual intelligence. Associate vulnerabilities with assets only when product/version/applicability evidence supports the link.
- Define a documented analyst-priority policy with explicit signal contributions and missing-signal behavior.
- Distinguish real API responses from test fixtures; add a documented live check when credentials are available.

Completion evidence: tested clients, a versioned priority policy, and integrated evidence/reason displays. No client, CVE enrichment, or risk engine is implemented in this checkout.

## Priority 4: evaluation and delivery

**Suggested owners:** ML, Data/QA, and Application roles; whole-team scope agreement.

- Review rare-class recall, false positives, test distribution shift, and cross-split feature overlap.
- Revisit SMOTE on encoded categoricals and neural validation methodology before making stronger evaluation claims.
- Document the official test set's prior exploratory use; agree on an evaluation strategy for future changes.
- Confirm the DEPI rubric, required scraping/API work, deployment target, and whether live capture is mandatory.
- Add integrated delivery checks, launch instructions for the agreed deployment, and appropriate CI.

Live capture requires a validated feature extractor or a separately trained compatible model. Replaying historical records or manually entering features does not satisfy that requirement.

## Suggested next branches

- ML/Data: `fix/model-data-contract` for agreed taxonomy, schema, and artifact metadata.
- Application: `fix/dashboard-prediction-integration` after agreeing the shared contract.
- Intelligence/Risk: `feature/threat-intelligence` for independent client contracts and implementation.

These names are suggestions, not assigned work or branches created by this documentation update. The notebook/organization contributor can support documentation and evidence without taking over teammates' implementations.

## Review and handoff checklist

- [ ] Confirm a named owner and acceptance criteria for each remaining workstream.
- [ ] Review the reproduction guide and choose the checked VS Code environment.
- [ ] Agree on the model/data contract before merging cross-component changes.
- [ ] Include reproducible verification evidence in each implementation PR.
- [ ] Keep model changes, artifact regeneration, and documentation-only edits distinguishable.

The [original team distribution plan](../SentinelNet_Team_Work_Distribution.md) remains a historical proposal. Its earlier incomplete-work checklist is not the current project status.
