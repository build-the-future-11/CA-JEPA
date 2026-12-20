import json
from pathlib import Path
import tempfile

from scripts.freeze_p5_architecture_protocol import ROOT, freeze


def test_p5_protocol_freezes_physical_unit_folds_without_stress_outcomes():
    with tempfile.TemporaryDirectory(dir=ROOT) as directory:
        output = Path(directory) / "p5"
        receipt = freeze(output)
        protocol = json.loads((output / "p5_architecture_protocol.json").read_text())
        assert receipt["status"] == "passed"
        assert receipt["source_physical_units"] == 128
        assert receipt["declared_final_slots"] == 75
        tests = [
            unit for fold in protocol["outer_folds"] for unit in fold["test_physical_unit_ids"]
        ]
        assert len(tests) == len(set(tests)) == 128
        assert protocol["stress_outcomes_opened_during_freeze"] is False
        assert protocol["execution"]["dispatch_admitted"] is False


def test_p5_protocol_refuses_overwrite():
    with tempfile.TemporaryDirectory(dir=ROOT) as directory:
        output = Path(directory) / "p5"
        freeze(output)
        try:
            freeze(output)
        except FileExistsError:
            pass
        else:
            raise AssertionError("P5 protocol was overwritten")
