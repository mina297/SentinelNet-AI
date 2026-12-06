"""Execute a fresh notebook copy with isolated exports and explicit stage provenance."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks/01_Data_Collection_and_Understanding.ipynb"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def protected_data_model_files(project_root):
    """Find preservation targets in both a Git checkout and a source archive."""
    project_root = Path(project_root)
    if (project_root / ".git").exists():
        return subprocess.check_output(
            ["git", "ls-files", "data", "models"],
            cwd=project_root,
            text=True,
        ).splitlines()
    # An archive has no .git, and may be unpacked below another checkout.
    return sorted(
        path.relative_to(project_root).as_posix()
        for directory in (project_root / "data", project_root / "models")
        for path in directory.rglob("*")
        if path.is_file()
    )


def select_cells(notebook, stage):
    if stage not in {"data", "models", "full"}:
        raise ValueError(f"Unknown execution stage: {stage}")
    # Full means every executable source cell, including future untagged additions.
    if stage == "full":
        return list(notebook.cells)
    permitted = {"stage-data"}
    if stage == "models":
        permitted.add("stage-models")
    known = {"stage-data", "stage-models", "stage-grid", "stage-neural"}
    for cell in notebook.cells:
        if cell.cell_type == "code" and not known.intersection(cell.metadata.get("tags", [])):
            raise ValueError("Partial execution requires a known stage tag on every code cell.")
    return [c for c in notebook.cells if c.cell_type == "markdown" or permitted.intersection(c.metadata.get("tags", []))]


def validate_output_directory(output):
    output = output.resolve()
    protected = [ROOT / p for p in ("data", "models", "src", "tests", "dashboard", "notebooks", ".git", ".venv", "tools", "docs", "config")]
    if output == ROOT or any(output == p or p in output.parents for p in protected):
        raise ValueError("Output directory must not be inside protected project folders.")
    if output.exists():
        raise ValueError("Use a new output directory so prior verification evidence is preserved.")
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("data", "models", "full"), default="data")
    parser.add_argument("--output-dir", type=Path, help="New directory outside tracked data/model paths.")
    parser.add_argument("--timeout", type=int, default=3600, help="Seconds per code cell.")
    parser.add_argument("--threads", type=int, default=2, help="Thread/process budget for this child kernel.")
    args = parser.parse_args(argv)
    if args.timeout < 1 or args.threads < 1:
        parser.error("Timeout and thread budget must be positive.")
    if sys.version_info[:2] != (3, 13):
        parser.error("Use the project's Python 3.13 environment.")

    import nbformat
    from nbclient import NotebookClient
    from jupyter_client import KernelManager
    from jupyter_client.kernelspec import KernelSpecManager

    output = (args.output_dir or ROOT / "reports/notebook-runs" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")).resolve()
    try:
        output = validate_output_directory(output)
    except ValueError as exc:
        parser.error(str(exc))
    output.mkdir(parents=True)
    exports = output / "exports"
    exports.mkdir()
    source_hash = sha256(NOTEBOOK)
    tracked = protected_data_model_files(ROOT)
    hashes = {p: sha256(ROOT / p) for p in tracked if (ROOT / p).is_file()}
    original = nbformat.read(NOTEBOOK, as_version=4)
    nbformat.validate(original)
    notebook = nbformat.from_dict(dict(original))
    notebook.cells = select_cells(original, args.stage)
    selected = [c.id for c in notebook.cells if c.cell_type == "code"]
    for cell in notebook.cells:
        if cell.cell_type == "code":
            cell.outputs = []
            cell.execution_count = None
    setup = nbformat.v4.new_code_cell(
        "import os\n"
        f"os.environ['SENTINELNET_NOTEBOOK_OUTPUT_DIR'] = {str(exports)!r}\n"
        f"os.environ['OMP_NUM_THREADS'] = {str(args.threads)!r}\n"
        f"os.environ['OPENBLAS_NUM_THREADS'] = {str(args.threads)!r}\n"
        f"os.environ['MKL_NUM_THREADS'] = {str(args.threads)!r}\n"
        f"os.environ['LOKY_MAX_CPU_COUNT'] = {str(args.threads)!r}\n"
        f"os.environ['TF_NUM_INTRAOP_THREADS'] = {str(args.threads)!r}\n"
        f"os.environ['TF_NUM_INTEROP_THREADS'] = {str(args.threads)!r}\n"
        "os.environ['MPLBACKEND'] = 'module://matplotlib_inline.backend_inline'\n"
        "os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'\n"
    )
    notebook.cells.insert(0, setup)
    notebook.cells.insert(0, nbformat.v4.new_markdown_cell(
        f"# Verification run: {args.stage}\n\n"
        "All selected code cells execute in a fresh kernel. Unselected sections are not validated. "
        "The opening source-notebook percentages remain historical reference values. "
        "Fresh results are the outputs below; see run.json for scope and provenance."
    ))
    freeze = subprocess.check_output([sys.executable, "-m", "pip", "freeze"], text=True)
    (output / "requirements-frozen.txt").write_text(freeze, encoding="utf-8")
    manifest = {
        "stage": args.stage, "status": "running", "python": platform.python_version(),
        "platform": platform.platform(), "executable": sys.executable,
        "source_sha256": source_hash, "selected_code_cell_ids": selected,
        "started_utc": datetime.now(timezone.utc).isoformat(), "thread_budget": args.threads,
        "historical_summary_recomputed": False,
        "plot_backend": "module://matplotlib_inline.backend_inline",
    }
    def save():
        (output / "run.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        nbformat.write(notebook, output / "executed.ipynb")
    save()
    def progress(cell, cell_index, **kwargs):
        if cell.cell_type == "code":
            manifest["current_cell"] = cell.id
            save()
            print(f"Cell {cell_index + 1}/{len(notebook.cells)}: {cell.source.splitlines()[0]}", flush=True)
    error = None
    try:
        with tempfile.TemporaryDirectory(prefix="sentinelnet-kernel-") as tmp:
            kernel_root = Path(tmp) / "kernels"
            kernel_dir = kernel_root / "sentinelnet"
            kernel_dir.mkdir(parents=True)
            (kernel_dir / "kernel.json").write_text(json.dumps({
                "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
                "display_name": "SentinelNet verification", "language": "python",
            }), encoding="utf-8")
            specs = KernelSpecManager(kernel_dirs=[str(kernel_root)])
            manager = KernelManager(kernel_name="sentinelnet", kernel_spec_manager=specs)
            client = NotebookClient(notebook, km=manager, timeout=args.timeout,
                allow_errors=False, resources={"metadata": {"path": str(ROOT)}}, on_cell_start=progress)
            try:
                client.execute()
            finally:
                if manager.has_kernel:
                    manager.shutdown_kernel(now=True)
        manifest["status"] = "passed"
    except Exception as exc:
        manifest["status"] = "failed"
        manifest["error"] = f"{type(exc).__name__}: {exc}"
        error = exc
    finally:
        manifest["finished_utc"] = datetime.now(timezone.utc).isoformat()
        manifest["source_unchanged"] = sha256(NOTEBOOK) == source_hash
        manifest["tracked_data_and_models_unchanged"] = hashes == {p: sha256(ROOT / p) for p in hashes}
        if not manifest["source_unchanged"] or not manifest["tracked_data_and_models_unchanged"]:
            manifest["status"] = "failed"
            error = RuntimeError("Protected source or artifacts changed during verification.")
        save()
    if manifest["status"] == "passed":
        try:
            from nbconvert import HTMLExporter
            page, _ = HTMLExporter().from_notebook_node(notebook)
            (output / "executed.html").write_text(page, encoding="utf-8")
        except Exception as exc:
            manifest["html_export_warning"] = str(exc)
            save()
    print(f"{manifest['status'].upper()}: {args.stage} verification; evidence: {output}", flush=True)
    if error:
        print(manifest.get("error", str(error)), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
