import json

import pytest

import scripts.run_p1_compute_pilot as pilot_runner
from ca_jepa.biological import read_units
from scripts.run_p1_compute_pilot import (
    DATASET,
    MODEL_REGISTRY,
    SPLITS,
    pilot_configuration,
    pilot_split_payload,
    verify_inputs,
)


@pytest.mark.skipif(
    not (DATASET / "manifest.json").exists(),
    reason="source-bound 256px data manifest is intentionally absent from the portable checkout",
)
def test_p1_pilot_inputs_bind_frozen_protocol_and_registry(monkeypatch):
    frozen = json.loads(pilot_runner.PROTOCOL.read_text())["bindings"]["source_tree_sha256"]
    # Isolate historical artifact validation from later development code.
    # Production verify_inputs still enforces the exact frozen source digest.
    monkeypatch.setattr(pilot_runner, "source_tree_sha256", lambda: frozen)
    protocol, _, registry = verify_inputs()
    assert protocol["status"] == "frozen_not_dispatched"
    assert registry["model_config"]["metadata_dim"] == 3
    assert registry["model_config"]["context_dim"] == 1
    assert set(protocol["compute"]["pilot_slot_ids"]) == {
        "outer-0-bounded_numerical-seed-11",
        "outer-0-bounded_temporal_ca_jepa-seed-11",
    }
    monkeypatch.setattr(pilot_runner, "source_tree_sha256", lambda: "changed-source")
    with pytest.raises(ValueError, match="source tree changed"):
        verify_inputs()


def test_p1_pilot_rotation_seals_outer_test():
    splits = json.loads(SPLITS.read_text())
    units = read_units(
        "results/conference_ready_20261207/P1/parent_folds_v2/biological_units.json"
    )
    pilot = pilot_split_payload(splits, units)
    development = set(pilot["fit"] + pilot["meta"] + pilot["select"])
    assert len(development) == 24
    assert len(pilot["test"]) == 7
    assert not development.intersection(pilot["test"])
    assert pilot["calibration"] == []


def test_p1_canonical_and_smoke_configs_cannot_be_confused():
    registry = json.loads(MODEL_REGISTRY.read_text())
    canonical = pilot_configuration(
        registry["model_config"], device="cuda", precision="bf16", engineering_smoke=False
    )
    smoke = pilot_configuration(
        registry["model_config"], device="cpu", precision="fp32", engineering_smoke=True
    )
    assert canonical["capacity"] == "full" and canonical["steps_per_epoch"] == 4
    assert canonical["evaluation_roles"] == ["select"]
    assert smoke["capacity"] == "compact" and smoke["evidence_type"] == "engineering_smoke_only"
