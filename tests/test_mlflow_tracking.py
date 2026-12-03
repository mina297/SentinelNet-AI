"""Tracking contracts using explicitly synthetic fixtures in temporary stores."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.dummy import DummyClassifier
from sklearn.preprocessing import LabelEncoder

pytest.importorskip("mlflow")
import mlflow.sklearn

from src.tracking.mlflow_tracking import CLASSES, ROOT, LocalTracker, log_classifier_run
from tools.mlflow_experiments import import_reports


def fixture_data():
    X = pd.DataFrame({"fixture_feature": np.arange(10, dtype=float)})
    y = np.array(CLASSES * 2)
    return X, y


def test_roundtrip_model_metrics_and_confusion_artifacts(tmp_path):
    X, y = fixture_data()
    model = DummyClassifier(strategy="constant", constant="Normal").fit(X, y)
    predictions = model.predict(X)
    run_id = log_classifier_run("synthetic test fixture", model, X, y, predictions,
                                store_dir=tmp_path / "store", split="unit_test_fixture")
    tracker = LocalTracker(tmp_path / "store", "SentinelNet notebook")
    run = tracker.client.get_run(run_id)
    assert run.info.status == "FINISHED"
    assert run.data.metrics["accuracy"] == pytest.approx(0.2)
    assert run.data.metrics["Normal_recall"] == 1
    assert run.data.params["strategy"] == "constant"
    assert run.data.tags["evaluation_split"] == "unit_test_fixture"
    downloaded = tracker.client.download_artifacts(run_id, "model")
    restored = mlflow.sklearn.load_model(downloaded)
    np.testing.assert_array_equal(restored.predict(X), predictions)
    np.testing.assert_array_equal(model.predict(X), predictions)
    artifacts = {a.path for a in tracker.client.list_artifacts(run_id)}
    assert {"classification_report.csv", "confusion_matrix.csv", "confusion_matrix.png",
            "feature_and_class_mapping.json", "package_versions.json", "model"} <= artifacts


def test_encoded_targets_are_decoded_for_metrics(tmp_path):
    X, y = fixture_data()
    encoder = LabelEncoder().fit(y)
    encoded = encoder.transform(y)
    model = DummyClassifier(strategy="constant", constant=1).fit(X, encoded)
    run_id = log_classifier_run("encoded synthetic fixture", model, X, encoded, model.predict(X),
                                label_encoder=encoder, store_dir=tmp_path / "store")
    tracker = LocalTracker(tmp_path / "store", "SentinelNet notebook")
    assert tracker.client.get_run(run_id).data.metrics["accuracy"] == pytest.approx(0.2)
    info = json.loads(Path(tracker.client.download_artifacts(run_id, "feature_and_class_mapping.json")).read_text())
    assert info["model_output_classes"]["1"] == "Normal"


def test_imbalanced_xgboost_pipeline_roundtrip(tmp_path):
    from imblearn.over_sampling import RandomOverSampler
    from imblearn.pipeline import Pipeline
    from xgboost import XGBClassifier

    X, y = fixture_data()
    encoder = LabelEncoder().fit(y)
    encoded = encoder.transform(y)
    model = Pipeline([
        ("oversampling", RandomOverSampler(random_state=42)),
        ("classifier", XGBClassifier(n_estimators=2, max_depth=1, n_jobs=1,
                                     random_state=42, tree_method="hist", eval_metric="mlogloss")),
    ]).fit(X, encoded)
    predicted = model.predict(X)
    run_id = log_classifier_run("synthetic imbalanced XGBoost fixture", model, X, encoded, predicted,
                                label_encoder=encoder, store_dir=tmp_path / "store", split="unit_test_fixture")
    tracker = LocalTracker(tmp_path / "store", "SentinelNet notebook")
    restored = mlflow.sklearn.load_model(tracker.client.download_artifacts(run_id, "model"))
    np.testing.assert_array_equal(restored.predict(X), predicted)


def test_report_import_preserves_metrics_and_is_idempotent(tmp_path):
    reports = tmp_path / "reports"
    reports.mkdir()
    (reports / "final_model_comparison.csv").write_text(
        "model,accuracy,macro_f1,weighted_f1\nSynthetic fixture,0.25,0.1,0.15\n", encoding="utf-8")
    first = import_reports(tmp_path / "store", reports)
    second = import_reports(tmp_path / "store", reports)
    assert first[0]["run_id"] == second[0]["run_id"]
    assert second[0]["status"] == "already_imported"
    tracker = LocalTracker(tmp_path / "store", "SentinelNet historical reports")
    run = tracker.client.get_run(first[0]["run_id"])
    assert run.data.metrics["accuracy"] == 0.25
    assert run.data.tags["source_kind"] == "saved_report_import"
    assert run.data.tags["model_logged"] == "false"
    assert "n_estimators" not in run.data.params


def test_keras_metrics_and_architecture_without_deployment_bundle(tmp_path):
    tf = pytest.importorskip("tensorflow")
    X, y = fixture_data()
    encoder = LabelEncoder().fit(y)
    tf.keras.utils.set_random_seed(42)
    model = tf.keras.Sequential([tf.keras.Input(shape=(1,)), tf.keras.layers.Dense(5, activation="softmax")])
    # Untrained synthetic model: this checks logging, not project model quality.
    predicted = np.asarray(model(X.to_numpy(), training=False)).argmax(axis=1)
    run_id = log_classifier_run("untrained Keras logging fixture", model, X,
        encoder.transform(y), predicted, label_encoder=encoder, include_model=False,
        split="unit_test_fixture", store_dir=tmp_path / "store")
    tracker = LocalTracker(tmp_path / "store", "SentinelNet notebook")
    paths = {a.path for a in tracker.client.list_artifacts(run_id)}
    assert "keras_architecture.json" in paths
    assert "model" not in paths
    assert tracker.client.get_run(run_id).data.tags["model_logged"] == "false"


def test_artifact_failure_marks_run_failed(tmp_path):
    tracker = LocalTracker(tmp_path / "store", "failure fixture")
    def broken_writer(directory):
        raise RuntimeError("Deliberate test fixture failure")
    with pytest.raises(RuntimeError, match="Deliberate"):
        tracker.log_run("failure fixture", params={}, metrics={"accuracy": 0.2}, tags={}, artifact_writer=broken_writer)
    assert tracker.client.search_runs([tracker.experiment_id])[0].info.status == "FAILED"


def test_invalid_values_and_protected_storage_are_rejected(tmp_path):
    with pytest.raises(ValueError, match="protected"):
        LocalTracker(ROOT / "data" / "tracking-fixture")
    tracker = LocalTracker(tmp_path / "store", "invalid metric fixture")
    with pytest.raises(ValueError, match="finite"):
        tracker.log_run("bad metric", params={}, metrics={"accuracy": float("nan")}, tags={})
    X, y = fixture_data()
    model = DummyClassifier().fit(X, y)
    with pytest.raises(ValueError, match="equal nonzero length"):
        log_classifier_run("bad lengths", model, X, y[:-1], y, store_dir=tmp_path / "store")
