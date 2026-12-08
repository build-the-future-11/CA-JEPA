import hashlib
import json
from pathlib import Path

import numpy as np
import pytest
import tifffile

from scripts.admit_qpi_from_reference_index import admit


def test_portable_qpi_admission_is_hermetic(tmp_path: Path):
    excluded_path = tmp_path / "excluded.tif"
    included_path = tmp_path / "included.tif"
    excluded_image = np.arange(256, dtype=np.uint16).reshape(16, 16)
    included_image = np.flipud(excluded_image).copy()
    tifffile.imwrite(excluded_path, excluded_image)
    tifffile.imwrite(included_path, included_image)

    excluded_sha = hashlib.sha256(excluded_path.read_bytes()).hexdigest()
    included_sha = hashlib.sha256(included_path.read_bytes()).hexdigest()
    receipt_path = tmp_path / "receipt.json"
    receipt_path.write_text(
        json.dumps(
            {
                "rows": [
                    {"path": str(excluded_path), "sha256": excluded_sha},
                    {"path": str(included_path), "sha256": included_sha},
                ]
            }
        ),
        encoding="utf-8",
    )
    reference_path = tmp_path / "references.json"
    reference_path.write_text(
        json.dumps(
            [
                {
                    "id": "held-out-reference",
                    "source": "held_out_field",
                    "dhash": "0" * 16,
                    "raw_sha256": excluded_sha,
                    "constant": True,
                },
                {
                    "id": "ignored-qpi-row",
                    "source": "qpi_pretraining",
                    "dhash": "0" * 16,
                    "raw_sha256": included_sha,
                    "constant": False,
                },
            ]
        ),
        encoding="utf-8",
    )

    observed = admit(receipt_path, reference_path)

    assert observed["overlap_screen"]["references"] == 1
    assert observed["overlap_screen"]["excluded_fields"] == 1
    assert [row["sha256"] for row in observed["rows"]] == [included_sha]
    assert [row["sha256"] for row in observed["excluded"]] == [excluded_sha]
    assert observed["excluded"][0]["matches"] == [
        {"reference": excluded_sha, "exact": True}
    ]


def test_portable_qpi_admission_reproduces_retained_receipt():
    root = Path(__file__).resolve().parents[1]
    expected = root / "data/external/hf_qpi_20261126/admitted_receipt.json"
    source = root / "data/external/hf_qpi_20261126/receipt.json"
    if not source.exists() or not expected.exists():
        pytest.skip("external QPI payload is not part of a clean source checkout")
    observed = admit(
        source,
        root / "data_registry/whad_image_audit_20261126/reference_index.json",
    )
    payload = json.dumps(observed, indent=2).encode() + b"\n"

    assert observed["overlap_screen"]["references"] == 4624
    assert observed["overlap_screen"]["excluded_fields"] == 0
    assert hashlib.sha256(payload).hexdigest() == hashlib.sha256(expected.read_bytes()).hexdigest()
