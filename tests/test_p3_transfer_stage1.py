import json
from pathlib import Path
import tempfile

import pytest

from scripts.freeze_p3_transfer_stage1 import P3_STUDY, ROOT, freeze


REQUIRED_CHECKPOINT = P3_STUDY / "runs/seed-101/attempt-001/run/best.pt"


@pytest.mark.skipif(
    not REQUIRED_CHECKPOINT.exists(),
    reason="source-bound pretrained checkpoints are intentionally absent from the portable checkout",
)
def test_p3_stage_one_freezes_80_unique_slots_without_outer_outcomes():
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
def test_p3_stage_one_refuses_overwrite():
    with tempfile.TemporaryDirectory(dir=ROOT) as directory:
        output = Path(directory) / "stage1"
        freeze(output)
        try:
            freeze(output)
        except FileExistsError:
            pass
        else:
            raise AssertionError("P3 transfer freeze was overwritten")
