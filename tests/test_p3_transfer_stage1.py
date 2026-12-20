import json
from pathlib import Path
import tempfile

import pytest

import scripts.freeze_p3_transfer_stage1 as freezer
import scripts.run_p3_transfer_stage1 as runner
from scripts.freeze_p3_transfer_stage1 import P3_STUDY, ROOT, freeze


REQUIRED_CHECKPOINT = P3_STUDY / "runs/seed-101/attempt-001/run/best.pt"


@pytest.fixture
def historical_source(monkeypatch):
    # Isolate the historical slot construction from later development code.
    # Separate rejection checks below preserve the production source boundary.
    frozen = json.loads(freezer.P1_PROTOCOL.read_text())["bindings"]["source_tree_sha256"]
    monkeypatch.setattr(freezer, "source_tree_sha256", lambda: frozen)


@pytest.mark.skipif(
    not REQUIRED_CHECKPOINT.exists(),
    reason="source-bound pretrained checkpoints are intentionally absent from the portable checkout",
)
def test_p3_stage_one_freezes_80_unique_slots_without_outer_outcomes(historical_source):
    with tempfile.TemporaryDirectory(dir=ROOT) as directory:
        output = Path(directory) / "stage1"
        receipt = freeze(output)
        protocol = json.loads((output / "p3_transfer_stage1.json").read_text())
        assert receipt["status"] == "passed"
        assert receipt["declared_final_slots"] == 80
        assert len(protocol["slots"]) == 80
        assert len({slot["slot_id"] for slot in protocol["slots"]}) == 80
        assert sum(slot["policy"] == "scratch" for slot in protocol["slots"]) == 5
        assert protocol["outer_test_outcomes_opened_during_freeze"] is False
        assert {slot["encoder_trainable_policy"] for slot in protocol["slots"]} == {
            "all",
            "frozen",
            "last_two_stages",
        }


@pytest.mark.skipif(
    not REQUIRED_CHECKPOINT.exists(),
    reason="source-bound pretrained checkpoints are intentionally absent from the portable checkout",
)
def test_p3_stage_one_refuses_overwrite(historical_source):
    with tempfile.TemporaryDirectory(dir=ROOT) as directory:
        output = Path(directory) / "stage1"
        freeze(output)
        try:
            freeze(output)
        except FileExistsError:
            pass
        else:
            raise AssertionError("P3 transfer freeze was overwritten")


def test_changed_source_cannot_freeze_under_the_historical_p1_protocol(tmp_path, monkeypatch):
    monkeypatch.setattr(freezer, "source_tree_sha256", lambda: "changed-source")
    with pytest.raises(ValueError, match="Current source is not bound"):
        freeze(tmp_path / "stage1")
    assert not (tmp_path / "stage1").exists()


def test_changed_source_cannot_dispatch_the_historical_p3_protocol(monkeypatch):
    monkeypatch.setattr(runner, "source_tree_sha256", lambda: "changed-source")
    with pytest.raises(ValueError, match="Frozen P3 source-tree binding changed"):
        runner.verify_protocol()
