"""Load FMEA source data from JSON files."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


Dataset = Dict[str, List[Dict[str, Any]]]


DATA_FILES = {
    "functions": "functions.json",
    "requirements": "requirements.json",
    "failure_modes": "failure_modes.json",
}


def load_dataset(data_dir: Path | str) -> Dataset:
    """Load all JSON source files for the FMEA workbench."""
    base_path = Path(data_dir)
    dataset: Dataset = {}
    for key, filename in DATA_FILES.items():
        dataset[key] = json.loads((base_path / filename).read_text(encoding="utf-8"))
    return dataset

