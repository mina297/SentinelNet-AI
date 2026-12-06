"""Small contract checks for execution scope and the notebook's repaired plumbing."""
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
import tempfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("verify_notebook", ROOT / "tools/verify_notebook.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class NotebookReproducibilityTests(unittest.TestCase):
    def test_partial_stages_do_not_claim_grid_or_neural_execution(self):
        cells = [SimpleNamespace(cell_type="code", metadata={"tags": ["stage-" + name]})
                 for name in ("data", "models", "grid", "neural")]
        notebook = SimpleNamespace(cells=cells)
        self.assertEqual(runner.select_cells(notebook, "data"), cells[:1])
        self.assertEqual(runner.select_cells(notebook, "models"), cells[:2])
        self.assertEqual(runner.select_cells(notebook, "full"), cells)

    def test_full_includes_future_untagged_cells_and_partial_refuses_them(self):
        cell = SimpleNamespace(cell_type="code", metadata={})
        notebook = SimpleNamespace(cells=[cell])
        self.assertEqual(runner.select_cells(notebook, "full"), [cell])
        with self.assertRaises(ValueError):
            runner.select_cells(notebook, "models")

    def test_all_executable_cells_have_one_known_stage(self):
        nb = json.loads(runner.NOTEBOOK.read_text(encoding="utf-8"))
        for cell in nb["cells"]:
            if cell["cell_type"] == "code":
                tags = cell["metadata"]["tags"]
                self.assertEqual(len(tags), 1)
                self.assertIn(tags[0], {"stage-data", "stage-models", "stage-grid", "stage-neural"})

    def test_source_archive_protects_files_without_calling_git(self):
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            (parent / ".git").mkdir()
            archive = parent / "source-archive"
            for name in ("data/raw/train.txt", "models/artifacts/model.pkl", "README.md"):
                target = archive / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("fixture", encoding="utf-8")
            with patch.object(runner.subprocess, "check_output", side_effect=AssertionError("Git must not be called for a ZIP")):
                self.assertEqual(runner.protected_data_model_files(archive), [
                    "data/raw/train.txt", "models/artifacts/model.pkl",
                ])

    def test_runner_refuses_protected_or_existing_output_locations(self):
        for output in (ROOT, ROOT / "models/artifacts/new-run", ROOT / "data/processed/new-run",
                       ROOT / "reports/../models/new-run"):
            with self.subTest(output=output), self.assertRaises(ValueError):
                runner.validate_output_directory(output)
        with tempfile.TemporaryDirectory() as directory:
            existing = Path(directory)
            with self.assertRaises(ValueError):
                runner.validate_output_directory(existing)
            candidate = existing / "fresh-run"
            self.assertEqual(runner.validate_output_directory(candidate), candidate.resolve())
            self.assertFalse(candidate.exists())


if __name__ == "__main__":
    unittest.main()
