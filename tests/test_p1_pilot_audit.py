import copy
import json
from pathlib import Path

import pytest

import scripts.audit_p1_pilot as audit


ROOT = Path(__file__).resolve().parents[1]
DATASET_RECEIPT = Path(
    "results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/"
    "exact_frozen_cache_dataset_v1/receipt.json"
)


def offline_validate(monkeypatch):
    """Validate retained evidence without pretending CI has the private cache."""
    dataset_receipt = json.loads((ROOT / DATASET_RECEIPT).read_text(encoding="utf-8"))
    expected_manifest_sha256 = dataset_receipt["integrity"]["processed_manifest_sha256"]
    surrogate = (ROOT / DATASET_RECEIPT).resolve()
    real_sha256 = audit.sha256

    def offline_sha256(path: Path) -> str:
        if path.resolve() == surrogate:
            return expected_manifest_sha256
        return real_sha256(path)

    monkeypatch.setattr(audit, "DATA_MANIFEST", DATASET_RECEIPT)
    monkeypatch.setattr(audit, "sha256", offline_sha256)
    return audit.validate(ROOT)


def test_terminal_p1_cuda_pilot_is_registered_as_two_compute_qualification_arms(monkeypatch):
    rows = offline_validate(monkeypatch)
    assert [row["method"] for row in rows] == [
        "bounded_numerical",
        "bounded_temporal_ca_jepa",
    ]
    assert all(row["receipt"]["evidence_type"].endswith("not_scientific") for row in rows)


def test_pilot_validator_rejects_terminal_outcome_opening(tmp_path):
    terminal = json.loads((ROOT / audit.TERMINAL).read_text(encoding="utf-8"))
    changed = copy.deepcopy(terminal)
    changed["outer_test_outcomes_opened"] = True
    target = tmp_path / audit.TERMINAL
    target.parent.mkdir(parents=True)
    target.write_text(json.dumps(changed), encoding="utf-8")
    # The outcome guard is evaluated before the large artifact tree is needed.
    with pytest.raises(ValueError, match="opened outer outcomes"):
        audit.validate(tmp_path)


def test_pilot_receipt_paths_remain_under_terminal_output(monkeypatch):
    for row in offline_validate(monkeypatch):
        assert row["run"].is_relative_to(ROOT / audit.PILOT_OUTPUT)


def test_pilot_validator_refuses_a_missing_private_manifest(monkeypatch, tmp_path):
    monkeypatch.setattr(audit, "DATA_MANIFEST", Path("missing-private-cache/manifest.json"))
    with pytest.raises(FileNotFoundError):
        audit.validate(ROOT)
