import hashlib
import json
from pathlib import Path

from scripts.admit_qpi_from_reference_index import admit


def test_portable_qpi_admission_reproduces_retained_receipt():
    root = Path(__file__).resolve().parents[1]
    expected = root / "data/external/hf_qpi_20261126/admitted_receipt.json"
    observed = admit(
        root / "data/external/hf_qpi_20261126/receipt.json",
        root / "data_registry/whad_image_audit_20261126/reference_index.json",
    )
    payload = json.dumps(observed, indent=2).encode() + b"\n"

    assert observed["overlap_screen"]["references"] == 4624
    assert observed["overlap_screen"]["excluded_fields"] == 0
    assert hashlib.sha256(payload).hexdigest() == hashlib.sha256(expected.read_bytes()).hexdigest()
