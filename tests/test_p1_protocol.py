import json
from pathlib import Path
import tempfile

import pytest

from scripts.freeze_p1_protocol import ARMS, DATA_MANIFEST, ROOT, SEEDS, freeze


@pytest.mark.skipif(
    not DATA_MANIFEST.exists(),
    reason="source-bound 256px data manifest is intentionally absent from the portable checkout",
)
def test_p1_protocol_freezes_125_unique_final_slots():
    with tempfile.TemporaryDirectory(dir=ROOT) as directory:
        target = Path(directory) / "protocol"
        receipt = freeze(target)
        protocol = json.loads((target / "p1_protocol.json").read_text())
        assert receipt["status"] == "passed"
        assert receipt["declared_final_slots"] == 125
        assert receipt["declared_shadow_fits"] == 375
        assert receipt["declared_final_refits"] == 125
        assert len(protocol["slots"]) == len(ARMS) * len(SEEDS) * 5 == 125
        assert len({slot["slot_id"] for slot in protocol["slots"]}) == 125
        assert protocol["nested_selection"]["shadow_models_per_final_slot"] == 3
        assert protocol["final_refit"]["outer_test_openings"] == 1
        assert protocol["compute"]["maximum_concurrency_before_pilot_pass"] == 1


@pytest.mark.skipif(
    not DATA_MANIFEST.exists(),
    reason="source-bound 256px data manifest is intentionally absent from the portable checkout",
)
def test_p1_protocol_refuses_overwrite():
    with tempfile.TemporaryDirectory(dir=ROOT) as directory:
        target = Path(directory) / "protocol"
        freeze(target)
        try:
            freeze(target)
        except FileExistsError:
            pass
        else:
            raise AssertionError("Frozen protocol was overwritten")
