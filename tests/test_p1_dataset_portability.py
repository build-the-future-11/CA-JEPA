import json
from pathlib import Path
import zipfile

import numpy as np

from scripts.audit_p1_dataset_portability import (
    canonical_dataset_digest,
    compare_diagnostics,
)


def _dataset(root: Path, values: np.ndarray) -> Path:
    root.mkdir()
    np.savez_compressed(root / "record.npz", values=values)
    manifest = {
        "records": [
            {
                "experiment_id": "experiment-1",
                "specimen_id": "specimen-1",
                "field_id": "field-1",
                "condition": "control",
                "source": "fixture",
                "file": "record.npz",
            }
        ]
    }
    (root / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    return root


def test_container_difference_does_not_change_semantic_digest(tmp_path):
    reference = _dataset(tmp_path / "reference", np.arange(6).reshape(2, 3))
    candidate = _dataset(tmp_path / "candidate", np.arange(6).reshape(2, 3))
    with zipfile.ZipFile(candidate / "record.npz", "a") as archive:
        archive.comment = b"container-only difference"
    before = canonical_dataset_digest(reference)
    after = canonical_dataset_digest(candidate)
    comparison = compare_diagnostics(before, after)
    assert comparison["semantic_match"] is True
    assert comparison["container_match"] is False
    assert comparison["amendment_eligible"] is True
    assert comparison["record_differences"] == []


def test_array_difference_blocks_portability_amendment(tmp_path):
    reference = _dataset(tmp_path / "reference", np.arange(6).reshape(2, 3))
    candidate = _dataset(tmp_path / "candidate", np.arange(6).reshape(2, 3) + 1)
    comparison = compare_diagnostics(
        canonical_dataset_digest(reference),
        canonical_dataset_digest(candidate),
    )
    assert comparison["semantic_match"] is False
    assert comparison["amendment_eligible"] is False
    assert comparison["record_differences"][0]["experiment_id"] == "experiment-1"
    assert comparison["record_differences"][0]["array_differences"][0]["name"] == "values"
