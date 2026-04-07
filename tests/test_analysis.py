"""Regression tests for the FMEA and Reliability Workbench project."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import tempfile
import unittest

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fmea_workbench.analysis import analyze_dataset
from fmea_workbench.cli import run
from fmea_workbench.data import load_dataset


DATA_DIR = ROOT / "data"


class FmeaTests(unittest.TestCase):
    def test_clean_dataset_passes_and_top_risk_is_battery_overheating(self) -> None:
        result = analyze_dataset(load_dataset(DATA_DIR))
        self.assertEqual(result.errors, [])
        self.assertEqual(result.summary["largest_risk_id"], "FM-001")
        self.assertEqual(result.summary["critical_risk_count"], 5)

    def test_residual_rpn_above_initial_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            sandbox = Path(temp_dir) / "data"
            shutil.copytree(DATA_DIR, sandbox)
            failure_path = sandbox / "failure_modes.json"
            failure_modes = json.loads(failure_path.read_text(encoding="utf-8"))
            failure_modes[0]["residual_occurrence"] = 8
            failure_path.write_text(json.dumps(failure_modes, indent=2) + "\n", encoding="utf-8")

            result = analyze_dataset(load_dataset(sandbox))
            self.assertTrue(any("residual RPN must not exceed initial RPN" in message for message in result.errors))

    def test_cli_exports_reports(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            export_dir = Path(temp_dir) / "reports"
            exit_code = run(["analyze", "--data-dir", str(DATA_DIR), "--export-dir", str(export_dir)])
            self.assertEqual(exit_code, 0)
            self.assertTrue((export_dir / "fmea-summary.md").exists())
            self.assertTrue((export_dir / "failure-mode-register.csv").exists())
            self.assertTrue((export_dir / "mitigation-traceability.csv").exists())
            self.assertTrue((export_dir / "critical-risks.csv").exists())
            self.assertTrue((export_dir / "fmea-dashboard.html").exists())


if __name__ == "__main__":
    unittest.main()
