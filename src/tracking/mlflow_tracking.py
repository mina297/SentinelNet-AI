"""Explicit local tracking; importing this module does not create runs or files."""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import platform
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CLASSES = ["DoS", "Normal", "Probe", "R2L", "U2R"]


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class LocalTracker:
    """SQLite run metadata and local artifacts, with no remote tracking endpoint."""

    def __init__(self, store_dir=None, experiment="SentinelNet"):
        from mlflow import MlflowClient

        self.directory = Path(store_dir or ROOT / "mlflow-data").resolve()
        for folder in ("data", "models", "src", "tests", "dashboard", "notebooks", ".git", ".venv", "docs"):
            protected = ROOT / folder
            if self.directory == protected or protected in self.directory.parents:
                raise ValueError("Tracking storage cannot be inside protected project folders.")
        if self.directory == ROOT:
            raise ValueError("Choose a dedicated tracking directory.")
        self.directory.mkdir(parents=True, exist_ok=True)
        self.uri = "sqlite:///" + (self.directory / "tracking.db").as_posix()
        self.client = MlflowClient(tracking_uri=self.uri)
        found = self.client.get_experiment_by_name(experiment)
        if found is None:
            artifact_root = self.directory / "artifacts"
            artifact_root.mkdir(exist_ok=True)
            self.experiment_id = self.client.create_experiment(
                experiment, artifact_location=artifact_root.as_uri()
            )
        else:
            if found.lifecycle_stage != "active":
                raise ValueError("The requested experiment has been deleted in MLflow.")
            self.experiment_id = found.experiment_id

    def log_run(self, name, *, params, metrics, tags, artifact_writer=None):
        """Log an already evaluated result; failures remain visible as FAILED runs."""
        from mlflow.entities import Metric, Param
        import time

        values = {str(k): float(v) for k, v in metrics.items()}
        if any(not math.isfinite(v) for v in values.values()):
            raise ValueError("Metrics must be finite; missing values must be omitted.")
        run = self.client.create_run(self.experiment_id, run_name=name,
                                     tags={str(k): str(v) for k, v in tags.items()})
        run_id = run.info.run_id
        try:
            stamp = int(time.time() * 1000)
            self.client.log_batch(run_id,
                metrics=[Metric(k, v, stamp, 0) for k, v in values.items()],
                params=[Param(str(k), str(v)) for k, v in params.items()])
            with tempfile.TemporaryDirectory(prefix="sentinelnet-mlflow-") as tmp:
                tmp_path = Path(tmp)
                if artifact_writer:
                    artifact_writer(tmp_path)
                (tmp_path / "run_context.json").write_text(json.dumps({
                    "python": platform.python_version(), "params": params,
                    "metrics": values, "tags": tags,
                }, indent=2, default=str), encoding="utf-8")
                self.client.log_artifacts(run_id, str(tmp_path))
            self.client.set_terminated(run_id, status="FINISHED")
        except Exception:
            self.client.set_terminated(run_id, status="FAILED")
            raise
        return run_id


def log_classifier_run(name, model, X_eval, y_true, y_pred, *,
                       label_encoder=None, split="official_test", mapping="notebook",
                       store_dir=None, experiment="SentinelNet notebook", params=None,
                       include_model=True, source_file=None):
    """Track existing predictions without fitting, mutating, or replacing a model."""
    import numpy as np
    import pandas as pd
    from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score

    truth = np.asarray(y_true)
    predicted = np.asarray(y_pred)
    if truth.ndim != 1 or predicted.ndim != 1 or not len(truth) or len(truth) != len(predicted) or len(X_eval) != len(truth):
        raise ValueError("Evaluation inputs and one-dimensional labels must have equal nonzero length.")
    if label_encoder is not None:
        truth = label_encoder.inverse_transform(truth.astype(int))
        predicted = label_encoder.inverse_transform(predicted.astype(int))
    if not (set(truth) | set(predicted)).issubset(CLASSES):
        raise ValueError("Predictions and targets must use the five SentinelNet class names.")
    report = classification_report(truth, predicted, labels=CLASSES,
                                   output_dict=True, zero_division=0)
    metrics = {
        "accuracy": accuracy_score(truth, predicted),
        "macro_f1": f1_score(truth, predicted, labels=CLASSES, average="macro", zero_division=0),
        "weighted_f1": f1_score(truth, predicted, labels=CLASSES, average="weighted", zero_division=0),
    }
    for label in CLASSES:
        for metric in ("precision", "recall", "f1-score", "support"):
            metrics[f"{label}_{metric.replace('-', '_')}"] = report[label][metric]
    classifier = getattr(model, "named_steps", {}).get("classifier", model)
    settings = {k: v for k, v in getattr(classifier, "get_params", lambda **kw: {})().items()
                if v is None or isinstance(v, (str, int, float, bool))}
    settings.update(params or {})
    settings.update({"n_features": X_eval.shape[1], "evaluation_rows": len(truth),
                     "algorithm": type(classifier).__name__})
    tags = {"source_kind": "live_evaluation", "evaluation_split": split,
            "mapping_convention": mapping, "model_logged": str(include_model).lower()}
    try:
        tags["git_commit"] = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
        tags["git_dirty"] = str(bool(subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=ROOT, text=True))).lower()
    except (OSError, subprocess.CalledProcessError):
        tags["git_commit"] = "unavailable"
    if source_file:
        tags["source_sha256"] = file_hash(source_file)

    def artifacts(directory):
        from matplotlib.figure import Figure
        from matplotlib.backends.backend_agg import FigureCanvasAgg

        pd.DataFrame(report).T.to_csv(directory / "classification_report.csv")
        matrix = confusion_matrix(truth, predicted, labels=CLASSES)
        pd.DataFrame(matrix, index=CLASSES, columns=CLASSES).to_csv(directory / "confusion_matrix.csv")
        fig = Figure(figsize=(7, 6))
        FigureCanvasAgg(fig)
        ax = fig.subplots()
        image = ax.imshow(matrix, cmap="Blues")
        ax.set(xticks=range(5), yticks=range(5), xticklabels=CLASSES, yticklabels=CLASSES,
               xlabel="Predicted class", ylabel="Actual class", title=f"{name}: {split} confusion matrix")
        for i in range(5):
            for j in range(5):
                ax.text(j, i, str(matrix[i, j]), ha="center", va="center",
                        color="white" if matrix[i, j] > matrix.max() / 2 else "black")
        fig.colorbar(image, ax=ax, label="Connection records")
        fig.savefig(directory / "confusion_matrix.png", bbox_inches="tight", dpi=140)
        features = list(X_eval.columns) if hasattr(X_eval, "columns") else list(range(X_eval.shape[1]))
        mapping_info = ({str(i): str(v) for i, v in enumerate(label_encoder.classes_)}
                        if label_encoder is not None else {v: v for v in CLASSES})
        (directory / "feature_and_class_mapping.json").write_text(
            json.dumps({"features": features, "model_output_classes": mapping_info}, indent=2), encoding="utf-8")
        versions = {p: importlib.metadata.version(p) for p in
                    ("mlflow", "numpy", "pandas", "scikit-learn", "scipy", "joblib", "cloudpickle", "xgboost", "imbalanced-learn")}
        (directory / "package_versions.json").write_text(json.dumps(versions, indent=2), encoding="utf-8")
        if include_model:
            import mlflow.sklearn
            from mlflow.models import infer_signature
            sample = X_eval.iloc[:5] if hasattr(X_eval, "iloc") else X_eval[:5]
            signature = infer_signature(sample, model.predict(sample))
            mlflow.sklearn.save_model(model, path=str(directory / "model"), signature=signature,
                serialization_format=mlflow.sklearn.SERIALIZATION_FORMAT_CLOUDPICKLE,
                pip_requirements=[f"{k}=={v}" for k, v in versions.items() if k != "mlflow"])
        if hasattr(model, "get_config"):
            (directory / "keras_architecture.json").write_text(json.dumps(model.get_config(), indent=2), encoding="utf-8")

    tracker = LocalTracker(store_dir, experiment)
    return tracker.log_run(name, params=settings, metrics=metrics, tags=tags, artifact_writer=artifacts)
