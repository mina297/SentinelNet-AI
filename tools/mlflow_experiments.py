"""Import existing reports, evaluate saved XGBoost, or serve the local tracking UI."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.tracking.mlflow_tracking import LocalTracker, file_hash, log_classifier_run

REPORTS = {
    "tree_model_comparison.csv": "validation_20_percent",
    "rf_experiments.csv": "validation_20_percent",
    "xgboost_comparison.csv": "validation_20_percent",
    "xgboost_tuning.csv": "validation_20_percent",
    "xgboost_cv_results.csv": "training_5_fold_cv",
    "final_model_comparison.csv": "official_test",
}


def import_reports(store_dir=None, reports_dir=None):
    tracker = LocalTracker(store_dir, "SentinelNet historical reports")
    reports_dir = Path(reports_dir or ROOT / "models/reports")
    imported = []
    for filename, split in REPORTS.items():
        path = reports_dir / filename
        if not path.is_file():
            continue
        digest = file_hash(path)
        for index, row in enumerate(csv.DictReader(path.open(encoding="utf-8", newline=""))):
            key = hashlib.sha256(f"{filename}:{digest}:{index}".encode()).hexdigest()
            prior = tracker.client.search_runs([tracker.experiment_id],
                filter_string=f"tags.import_key = '{key}' and attributes.status = 'FINISHED'")
            if prior:
                imported.append({"run_id": prior[0].info.run_id, "source": filename, "status": "already_imported"})
                continue
            metrics = {}
            params = {}
            for field, raw in row.items():
                if field in ("model", "experiment") or raw is None or not raw.strip():
                    continue
                if any(part in field for part in ("accuracy", "f1")):
                    number = float(raw)
                    if not math.isfinite(number):
                        raise ValueError(f"Nonfinite recorded metric in {filename}: {field}")
                    metrics[field] = number
                else:
                    params[field] = raw
            name = row.get("model") or row.get("experiment") or f"row-{index}"
            tags = {"source_kind": "saved_report_import", "evaluation_split": split,
                    "source_report": filename, "source_sha256": digest, "import_key": key,
                    "mapping_convention": "src.data.preprocessing", "model_logged": "false",
                    "provenance_note": "Recorded CSV values; not a new fit or evaluation. Model identity not reconstructed."}
            def artifacts(directory, source=path, saved_row=row):
                shutil.copyfile(source, directory / source.name)
                (directory / "recorded_row.json").write_text(json.dumps(saved_row, indent=2), encoding="utf-8")
            run_id = tracker.log_run(name, params=params, metrics=metrics, tags=tags, artifact_writer=artifacts)
            imported.append({"run_id": run_id, "source": filename, "status": "imported"})
    return imported


def evaluate_xgboost(store_dir=None):
    import joblib
    from src.data.loader import load_raw_data
    from src.data.preprocessing import prepare_dataset

    model_path = ROOT / "models/artifacts/xgboost_pipeline.joblib"
    encoder_path = ROOT / "models/artifacts/xgboost_label_encoder.joblib"
    model = joblib.load(model_path)
    encoder = joblib.load(encoder_path)
    _, test = load_raw_data()
    X, y = prepare_dataset(test)
    y_encoded = encoder.transform(y)
    predictions = model.predict(X)
    return log_classifier_run("Saved XGBoost - official test", model, X, y_encoded, predictions,
        label_encoder=encoder, mapping="src.data.preprocessing", store_dir=store_dir,
        experiment="SentinelNet saved model evaluations", source_file=__file__,
        params={"saved_model_sha256": file_hash(model_path), "label_encoder_sha256": file_hash(encoder_path),
                "test_data_sha256": file_hash(ROOT / "data/raw/KDDTest+.txt"),
                "mapping_source_sha256": file_hash(ROOT / "src/data/preprocessing.py")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("import-reports", "evaluate-xgboost", "ui"))
    parser.add_argument("--store-dir", type=Path)
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()
    if args.action == "import-reports":
        print(json.dumps(import_reports(args.store_dir), indent=2))
    elif args.action == "evaluate-xgboost":
        print(json.dumps({"run_id": evaluate_xgboost(args.store_dir)}))
    else:
        tracker = LocalTracker(args.store_dir)
        print(f"Local MLflow UI: http://127.0.0.1:{args.port}", flush=True)
        return subprocess.call([sys.executable, "-m", "mlflow", "ui", "--backend-store-uri", tracker.uri,
                                "--host", "127.0.0.1", "--port", str(args.port)])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
