import copy

import pytest

import scripts.run_p3_transfer_stage1 as runner
from scripts.run_p3_transfer_stage1 import (
    run_final_refit,
    select_common_epoch,
    select_policy,
    shadow_splits,
)


def test_shadow_splits_rotate_three_disjoint_source_blocks():
    blocks = [["a", "b"], ["c"], ["d", "e"]]
    test = ["held-out"]
    split = shadow_splits(blocks, 1, test)
    assert split == {
        "fit": ["a", "b"],
        "meta": ["d", "e"],
        "select": ["c"],
        "calibration": [],
        "test": ["held-out"],
    }


def test_common_epoch_uses_aggregate_curve_and_frozen_patience():
    histories = []
    for offset in (0.0, 0.1, 0.2):
        histories.append(
            [
                {"epoch": epoch, "selection_mae": 10.0 - min(epoch, 4) + offset}
                for epoch in range(9)
            ]
        )
    selected = select_common_epoch(histories, eligible_after=2, patience=3)
    assert selected["selected_epoch"] == 4
    assert selected["selected_mean_mae"] == pytest.approx(6.1)
    assert selected["stopped_epoch"] == 7
    assert len(selected["curve"]) == 8


def _complete_summary(policy, value):
    return {
        "policy": policy,
        "status": "completed",
        "final_refit_completed": True,
        "outer_test_outcomes_opened": True,
        "selected_mean_mae": value,
    }


def test_policy_selection_uses_source_validation_and_declared_tie_priority():
    rows = []
    rows.extend(_complete_summary("frozen", 1.0) for _ in range(25))
    rows.extend(_complete_summary("last_two_stages", 1.0 + 5e-13) for _ in range(25))
    rows.extend(_complete_summary("full_finetune", 1.2) for _ in range(25))
    rows.extend(_complete_summary("scratch", 1.5) for _ in range(5))
    result = select_policy(rows)
    assert result["status"] == "passed"
    assert result["selected_policy"] == "frozen"
    assert result["outer_test_used_for_policy_selection"] is False


def test_policy_selection_refuses_partial_or_failed_matrix():
    rows = []
    rows.extend(_complete_summary("frozen", 1.0) for _ in range(25))
    rows.extend(_complete_summary("last_two_stages", 1.1) for _ in range(25))
    rows.extend(_complete_summary("full_finetune", 1.2) for _ in range(25))
    rows.extend(_complete_summary("scratch", 1.5) for _ in range(5))
    partial = copy.deepcopy(rows[:-1])
    with pytest.raises(ValueError, match="all 80"):
        select_policy(partial)
    failed = copy.deepcopy(rows)
    failed[0]["status"] = "failed"
    result = select_policy(failed)
    frozen = next(row for row in result["policy_summaries"] if row["policy"] == "frozen")
    assert frozen["eligible"] is False
    assert result["selected_policy"] == "last_two_stages"


def test_final_refit_refuses_noncanonical_hardware_before_opening_outcomes(tmp_path):
    protocol = {"optimization": {"maximum_epochs": 120}}
    slot = {"slot_id": "slot", "forecast_seed": 11}
    selection = {"selected_epoch": 12, "outer_test_outcomes_opened": False}
    with pytest.raises(ValueError, match="CUDA BF16"):
        run_final_refit(
            protocol,
            slot,
            [["a"], ["b"], ["c"]],
            ["test"],
            [],
            tmp_path,
            selection,
            device="cpu",
            precision="fp32",
        )
    assert not list(tmp_path.rglob("*"))


def test_cached_shadow_selection_revalidates_bound_artifact_hashes(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "ROOT", tmp_path)
    protocol_path = tmp_path / "protocol.json"
    protocol_path.write_text("{}\n", encoding="utf-8")
    monkeypatch.setattr(runner, "PROTOCOL", protocol_path)
    output = tmp_path / "execution"
    slot = {
        "slot_id": "slot-001",
        "policy": "frozen",
        "pretraining_seed": 101,
        "forecast_seed": 11,
    }
    shadow_receipts = []
    for rotation in range(3):
        attempt = output / "slots/slot-001/shadows" / f"rotation-{rotation}/attempt-001"
        checkpoint = attempt / "checkpoint.pt"
        history = attempt / "history.json"
        receipt_path = attempt / "receipt.json"
        checkpoint.parent.mkdir(parents=True)
        checkpoint.write_bytes(f"checkpoint-{rotation}".encode())
        runner.write_json(history, [{"epoch": 0, "selection_mae": 1.0}])
        runner.write_json(
            receipt_path,
            {
                "status": "completed",
                "slot_id": "slot-001",
                "rotation": rotation,
                "protocol_sha256": runner.sha256(protocol_path),
                "runner_sha256": runner.sha256(runner.Path(runner.__file__)),
                "policy": "frozen",
                "pretraining_seed": 101,
                "forecast_seed": 11,
                "selected_common_epoch": 0,
                "outer_test_outcomes_opened": False,
                "checkpoint": str(checkpoint.relative_to(tmp_path)),
                "checkpoint_sha256": runner.sha256(checkpoint),
            },
        )
        shadow_receipts.append(
            {
                "rotation": rotation,
                "receipt": str(receipt_path.relative_to(tmp_path)),
                "receipt_sha256": runner.sha256(receipt_path),
                "history": str(history.relative_to(tmp_path)),
                "history_sha256": runner.sha256(history),
            }
        )
    selection = {
        "status": "source_shadow_selection_completed",
        "slot_id": "slot-001",
        "policy": "frozen",
        "pretraining_seed": 101,
        "forecast_seed": 11,
        "protocol_sha256": runner.sha256(protocol_path),
        "runner_sha256": runner.sha256(runner.Path(runner.__file__)),
        "selected_epoch": 0,
        "selected_mean_mae": 1.0,
        "shadow_receipts": shadow_receipts,
        "outer_test_outcomes_opened": False,
        "final_refit_completed": False,
    }
    assert runner.validate_shadow_selection(selection, slot, output) is selection
    history = tmp_path / shadow_receipts[0]["history"]
    history.write_text("tampered\n", encoding="utf-8")
    with pytest.raises(ValueError, match="history digest changed"):
        runner.validate_shadow_selection(selection, slot, output)


def test_cached_final_receipt_revalidates_all_output_hashes(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "ROOT", tmp_path)
    protocol_path = tmp_path / "protocol.json"
    protocol_path.write_text("{}\n", encoding="utf-8")
    monkeypatch.setattr(runner, "PROTOCOL", protocol_path)
    output = tmp_path / "execution"
    refit = output / "slots/slot-001/final_refit/attempt-001"
    refit.mkdir(parents=True)
    artifacts = {}
    for name in ("checkpoint", "history", "predictions", "distribution"):
        path = refit / f"{name}.bin"
        path.write_bytes(name.encode())
        artifacts[name] = path
    slot = {
        "slot_id": "slot-001",
        "policy": "frozen",
        "pretraining_seed": 101,
        "forecast_seed": 11,
    }
    selection = {"selected_epoch": 12, "selected_mean_mae": 0.25}
    receipt = {
        "status": "completed",
        "slot_id": "slot-001",
        "protocol_sha256": runner.sha256(protocol_path),
        "runner_sha256": runner.sha256(runner.Path(runner.__file__)),
        "policy": "frozen",
        "pretraining_seed": 101,
        "forecast_seed": 11,
        "selected_common_epoch": 12,
        "selected_source_validation_mean_mae": 0.25,
        "outer_test_openings": 1,
        "outer_test_outcomes_opened": True,
    }
    for name, path in artifacts.items():
        receipt[name] = str(path.relative_to(tmp_path))
        receipt[f"{name}_sha256"] = runner.sha256(path)
    assert runner.validate_final_receipt(receipt, slot, output, selection) is receipt
    artifacts["predictions"].write_bytes(b"tampered")
    with pytest.raises(ValueError, match="Final predictions digest changed"):
        runner.validate_final_receipt(receipt, slot, output, selection)
