import copy
import json
from pathlib import Path

import pytest

from scripts.audit_p1_pilot import PILOT_OUTPUT, TERMINAL, validate


ROOT = Path(__file__).resolve().parents[1]


def test_terminal_p1_cuda_pilot_is_registered_as_two_compute_qualification_arms():
    rows = validate(ROOT)
    assert [row["method"] for row in rows] == [
        "bounded_numerical",
        "bounded_temporal_ca_jepa",
    ]
    assert all(row["receipt"]["evidence_type"].endswith("not_scientific") for row in rows)


def test_pilot_validator_rejects_terminal_outcome_opening(tmp_path):
    terminal = json.loads((ROOT / TERMINAL).read_text(encoding="utf-8"))
    changed = copy.deepcopy(terminal)
    changed["outer_test_outcomes_opened"] = True
    target = tmp_path / TERMINAL
    target.parent.mkdir(parents=True)
    target.write_text(json.dumps(changed), encoding="utf-8")
    # The outcome guard is evaluated before the large artifact tree is needed.
    with pytest.raises(ValueError, match="opened outer outcomes"):
        validate(tmp_path)


def test_pilot_receipt_paths_remain_under_terminal_output():
    for row in validate(ROOT):
        assert row["run"].is_relative_to(ROOT / PILOT_OUTPUT)
