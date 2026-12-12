import json
from pathlib import Path
import tempfile

import pytest

from scripts.freeze_p4_geometry_protocol import CACHE, CACHE_RECEIPT, ROOT, freeze


HAS_SOURCE_CACHE = CACHE.exists() and CACHE_RECEIPT.exists()


@pytest.mark.skipif(
    not HAS_SOURCE_CACHE,
    reason="source-bound shape cache is intentionally absent from the portable checkout",
)
def test_p4_protocol_freezes_parent_folds_without_outcomes():
    with tempfile.TemporaryDirectory(dir=ROOT) as directory:
        output = Path(directory) / "p4"
        receipt = freeze(output)
        protocol = json.loads((output / "p4_protocol.json").read_text())
        assert receipt["status"] == "passed"
        assert receipt["eligible_parents"] == 28
        assert receipt["candidate_configurations"] == 12
        assert protocol["outcomes_opened_during_freeze"] is False
        tests = [parent for fold in protocol["outer_folds"] for parent in fold["test_parent_ids"]]
        assert len(tests) == len(set(tests)) == 28
        assert protocol["execution"]["dispatch_admitted"] is False


@pytest.mark.skipif(
    not HAS_SOURCE_CACHE,
    reason="source-bound shape cache is intentionally absent from the portable checkout",
)
def test_p4_protocol_refuses_overwrite():
    with tempfile.TemporaryDirectory(dir=ROOT) as directory:
        output = Path(directory) / "p4"
        freeze(output)
        try:
            freeze(output)
        except FileExistsError:
            pass
        else:
            raise AssertionError("P4 protocol was overwritten")
