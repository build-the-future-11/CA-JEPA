import json
from pathlib import Path
import tempfile

from scripts.freeze_p2_spectral_protocol import ROOT, freeze


def test_p2_protocol_freezes_150_slots_without_outcomes():
    with tempfile.TemporaryDirectory(dir=ROOT) as directory:
        output = Path(directory) / "p2"
        receipt = freeze(output)
        protocol = json.loads((output / "p2_protocol.json").read_text())
        assert receipt["status"] == "passed"
        assert receipt["declared_final_slots"] == 150
        assert protocol["declared_shadow_fits"] == 450
        assert protocol["outer_test_outcomes_opened_during_freeze"] is False
        assert len({slot["slot_id"] for slot in protocol["slots"]}) == 150
        assert protocol["execution"]["dispatch_admitted"] is False


def test_p2_protocol_refuses_overwrite():
    with tempfile.TemporaryDirectory(dir=ROOT) as directory:
        output = Path(directory) / "p2"
        freeze(output)
        try:
            freeze(output)
        except FileExistsError:
            pass
        else:
            raise AssertionError("P2 protocol was overwritten")
