import json
from pathlib import Path
import shutil

import pytest

from scripts.validate_p3_transfer_slot_export import (
    EXPECTED_COMMIT,
    EXPECTED_KERNEL_SOURCE_SHA256,
    EXPECTED_MANIFEST_SHA256,
    EXPECTED_PROTOCOL_SHA256,
    EXPECTED_RECORD_COUNT,
    EXPECTED_RUNNER_SHA256,
    EXPECTED_SLOT_ID,
    OUTPUT_RELATIVE,
    PROTOCOL,
    sha256,
    validate_export,
)


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def claimed(path: Path, execution: Path) -> str:
    return str(OUTPUT_RELATIVE / path.relative_to(execution))


def build_success_export(tmp_path: Path) -> tuple[Path, Path]:
    export = tmp_path / "p3_transfer_stage1_export_v1"
    execution = export / OUTPUT_RELATIVE
    slot_root = execution / "slots" / EXPECTED_SLOT_ID
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    slot = next(value for value in protocol["slots"] if value["slot_id"] == EXPECTED_SLOT_ID)
    input_verification = {
        "schema_version": 1,
        "dataset": "ryangomez010/ca-jepa-p1-frozen-processed-cache-20261213",
        "dataset_version": 1,
        "manifest_sha256": EXPECTED_MANIFEST_SHA256,
        "verified_record_count": EXPECTED_RECORD_COUNT,
        "all_manifest_file_hashes_match": True,
    }
    bindings = sorted(
        {
            (value["encoder_checkpoint"], value["encoder_checkpoint_sha256"])
            for value in protocol["slots"]
            if value.get("encoder_checkpoint") is not None
        }
    )
    checkpoint_verification = {
        "schema_version": 1,
        "protocol_sha256": EXPECTED_PROTOCOL_SHA256,
        "runner_sha256": EXPECTED_RUNNER_SHA256,
        "installed_checkpoint_count": 5,
        "installed": [
            {
                "path": path,
                "sha256": digest,
                "source": f"/kaggle/input/frozen-checkpoints/{digest}/best.pt",
            }
            for path, digest in bindings
        ],
    }
    write_json(
        export / "p3_kaggle_environment.json",
        {
            "kernel_source_sha256": EXPECTED_KERNEL_SOURCE_SHA256,
            "cuda_available": True,
            "cuda_device_names": ["Tesla T4"],
        },
    )
    write_json(export / "p1_bound_input_verification.json", input_verification)
    write_json(export / "p3_checkpoint_verification.json", checkpoint_verification)

    shadow_receipts = []
    scores = [1.0, 2.0, 3.0]
    for rotation, score in enumerate(scores):
        attempt = slot_root / "shadows" / f"rotation-{rotation}" / "attempt-001"
        checkpoint = attempt / "checkpoint.pt"
        history_path = attempt / "history.json"
        receipt_path = attempt / "receipt.json"
        checkpoint.parent.mkdir(parents=True, exist_ok=True)
        checkpoint.write_bytes(f"shadow-checkpoint-{rotation}".encode())
        write_json(history_path, [{"epoch": 0, "selection_mae": score}])
        write_json(
            receipt_path,
            {
                "schema_version": 1,
                "task": "P3.05",
                "status": "completed",
                "slot_id": EXPECTED_SLOT_ID,
                "rotation": rotation,
                "protocol_sha256": EXPECTED_PROTOCOL_SHA256,
                "runner_sha256": EXPECTED_RUNNER_SHA256,
                "policy": slot["policy"],
                "pretraining_seed": slot["pretraining_seed"],
                "forecast_seed": slot["forecast_seed"],
                "selected_common_epoch": 0,
                "selection_mae_at_common_epoch": score,
                "outer_test_outcomes_opened": False,
                "checkpoint": claimed(checkpoint, execution),
                "checkpoint_sha256": sha256(checkpoint),
            },
        )
        shadow_receipts.append(
            {
                "rotation": rotation,
                "receipt": claimed(receipt_path, execution),
                "receipt_sha256": sha256(receipt_path),
                "history": claimed(history_path, execution),
                "history_sha256": sha256(history_path),
            }
        )

    selection_path = slot_root / "shadow_selection.json"
    write_json(
        selection_path,
        {
            "schema_version": 1,
            "task": "P3.05",
            "slot_id": EXPECTED_SLOT_ID,
            "status": "source_shadow_selection_completed",
            "protocol_sha256": EXPECTED_PROTOCOL_SHA256,
            "runner_sha256": EXPECTED_RUNNER_SHA256,
            "policy": slot["policy"],
            "pretraining_seed": slot["pretraining_seed"],
            "forecast_seed": slot["forecast_seed"],
            "selected_epoch": 0,
            "selected_mean_mae": 2.0,
            "curve": [{"epoch": 0, "rotation_mae": scores, "mean_mae": 2.0}],
            "shadow_receipts": shadow_receipts,
            "outer_test_outcomes_opened": False,
            "final_refit_completed": False,
        },
    )

    refit = slot_root / "final_refit" / "attempt-001"
    final_checkpoint = refit / "checkpoint.pt"
    final_history = refit / "history.json"
    predictions = refit / "predictions_test_clean.json"
    distribution = refit / "distribution_test_clean.npz"
    final_checkpoint.parent.mkdir(parents=True, exist_ok=True)
    final_checkpoint.write_bytes(b"final-checkpoint")
    write_json(final_history, [{"epoch": 0, "outer_test_outcome_read": False}])
    write_json(predictions, [{"experiment_id": "held-out", "prediction": 0.5}])
    distribution.write_bytes(b"retained-distribution")
    final_path = refit / "receipt.json"
    write_json(
        final_path,
        {
            "schema_version": 1,
            "task": "P3.05",
            "slot_id": EXPECTED_SLOT_ID,
            "status": "completed",
            "protocol_sha256": EXPECTED_PROTOCOL_SHA256,
            "runner_sha256": EXPECTED_RUNNER_SHA256,
            "policy": slot["policy"],
            "pretraining_seed": slot["pretraining_seed"],
            "forecast_seed": slot["forecast_seed"],
            "selected_common_epoch": 0,
            "selected_source_validation_mean_mae": 2.0,
            "epochs_run": 1,
            "selection_outcomes_used_for_refit_checkpoint": False,
            "outer_test_openings": 1,
            "outer_test_outcomes_opened": True,
            "test_clean": {"all_case_mae": 0.5},
            "checkpoint": claimed(final_checkpoint, execution),
            "checkpoint_sha256": sha256(final_checkpoint),
            "history": claimed(final_history, execution),
            "history_sha256": sha256(final_history),
            "predictions": claimed(predictions, execution),
            "predictions_sha256": sha256(predictions),
            "distribution": claimed(distribution, execution),
            "distribution_sha256": sha256(distribution),
        },
    )
    summary_path = slot_root / "slot_summary.json"
    write_json(
        summary_path,
        {
            "schema_version": 1,
            "task": "P3.05",
            "slot_id": EXPECTED_SLOT_ID,
            "status": "completed",
            "protocol_sha256": EXPECTED_PROTOCOL_SHA256,
            "runner_sha256": EXPECTED_RUNNER_SHA256,
            "policy": slot["policy"],
            "pretraining_seed": slot["pretraining_seed"],
            "forecast_seed": slot["forecast_seed"],
            "selected_epoch": 0,
            "selected_mean_mae": 2.0,
            "shadow_selection": claimed(selection_path, execution),
            "shadow_selection_sha256": sha256(selection_path),
            "final_refit_receipt": claimed(final_path, execution),
            "final_refit_receipt_sha256": sha256(final_path),
            "final_refit_completed": True,
            "outer_test_outcomes_opened": True,
        },
    )
    write_json(
        export / "kernel_execution.json",
        {
            "schema_version": 1,
            "status": "completed",
            "source_commit": EXPECTED_COMMIT,
            "kernel_source_sha256": EXPECTED_KERNEL_SOURCE_SHA256,
            "slot_id": EXPECTED_SLOT_ID,
            "input_verification": input_verification,
            "checkpoint_verification": checkpoint_verification,
            "completed_final_slots": 1,
            "completed_shadow_fits": 3,
            "outer_test_outcomes_opened": True,
            "policy_selection_completed": False,
        },
    )
    return export, final_history


def test_validates_one_complete_bound_slot_without_policy_selection(tmp_path):
    export, _ = build_success_export(tmp_path)
    report = validate_export(export)
    assert report["status"] == "passed"
    assert report["completed_shadow_fits"] == 3
    assert report["completed_final_slots"] == 1
    assert report["outer_test_outcomes_opened"] is True
    assert report["policy_selection_completed"] is False


def test_refuses_tampered_bound_artifact(tmp_path):
    export, final_history = build_success_export(tmp_path)
    final_history.write_text("tampered\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Final history digest changed"):
        validate_export(export)


def test_refuses_policy_selection_from_one_slot(tmp_path):
    export, _ = build_success_export(tmp_path)
    write_json(export / OUTPUT_RELATIVE / "policy_selection.json", {"status": "passed"})
    with pytest.raises(ValueError, match="must not contain policy selection"):
        validate_export(export)


def test_truthfully_reports_retained_kernel_failure(tmp_path):
    export = tmp_path / "p3_transfer_stage1_export_v1"
    write_json(
        export / "p3_kaggle_environment.json",
        {
            "kernel_source_sha256": EXPECTED_KERNEL_SOURCE_SHA256,
            "cuda_available": True,
            "cuda_device_names": ["Tesla T4"],
        },
    )
    write_json(
        export / "kernel_failure.json",
        {
            "schema_version": 1,
            "status": "failed_attempt_retained",
            "stage": "verify_frozen_dataset",
            "source_commit": EXPECTED_COMMIT,
            "kernel_source_sha256": EXPECTED_KERNEL_SOURCE_SHA256,
            "slot_id": EXPECTED_SLOT_ID,
            "error_type": "RuntimeError",
            "error": "retained test failure",
            "outer_test_outcomes_opened": False,
            "policy_selection_completed": False,
        },
    )
    report = validate_export(export)
    assert report["status"] == "failed_attempt_retained"
    assert report["outer_test_outcomes_opened"] is False
    assert report["policy_selection_completed"] is False


def test_validates_three_retained_source_shadow_failures(tmp_path):
    export, _ = build_success_export(tmp_path)
    execution = export / OUTPUT_RELATIVE
    shutil.rmtree(execution)
    (export / "kernel_execution.json").unlink()
    for rotation, completed_epochs in enumerate((7, 6, 6)):
        write_json(
            execution
            / "slots"
            / EXPECTED_SLOT_ID
            / "shadows"
            / f"rotation-{rotation}"
            / "attempt-001/failure.json",
            {
                "schema_version": 1,
                "task": "P3.05",
                "slot_id": EXPECTED_SLOT_ID,
                "rotation": rotation,
                "status": "failed_attempt_retained",
                "error_type": "RuntimeError",
                "error": "non-finite controller gradients",
                "completed_epochs": completed_epochs,
                "outer_test_outcomes_opened": False,
            },
        )
    write_json(
        export / "kernel_failure.json",
        {
            "schema_version": 1,
            "status": "failed_attempt_retained",
            "stage": "p3_transfer_slot",
            "source_commit": EXPECTED_COMMIT,
            "kernel_source_sha256": EXPECTED_KERNEL_SOURCE_SHA256,
            "slot_id": EXPECTED_SLOT_ID,
            "error_type": "RuntimeError",
            "error": "p3_transfer_slot failed with exit code 1",
            "outer_test_outcomes_opened": False,
            "policy_selection_completed": False,
        },
    )

    report = validate_export(export)
    assert report["status"] == "failed_attempt_retained"
    assert report["completed_shadow_fits"] == 0
    assert report["completed_final_slots"] == 0
    assert [item["completed_epochs"] for item in report["failed_shadow_rotations"]] == [7, 6, 6]
    assert report["outer_test_outcomes_opened"] is False


def test_failed_slot_refuses_downstream_selection_artifact(tmp_path):
    export, _ = build_success_export(tmp_path)
    (export / "kernel_execution.json").unlink()
    write_json(
        export / "kernel_failure.json",
        {
            "schema_version": 1,
            "status": "failed_attempt_retained",
            "stage": "p3_transfer_slot",
            "source_commit": EXPECTED_COMMIT,
            "kernel_source_sha256": EXPECTED_KERNEL_SOURCE_SHA256,
            "slot_id": EXPECTED_SLOT_ID,
            "error_type": "RuntimeError",
            "error": "retained failure",
            "outer_test_outcomes_opened": False,
            "policy_selection_completed": False,
        },
    )
    for rotation in range(3):
        attempt = (
            export
            / OUTPUT_RELATIVE
            / "slots"
            / EXPECTED_SLOT_ID
            / "shadows"
            / f"rotation-{rotation}"
            / "attempt-001"
        )
        write_json(
            attempt / "failure.json",
            {
                "schema_version": 1,
                "task": "P3.05",
                "slot_id": EXPECTED_SLOT_ID,
                "rotation": rotation,
                "status": "failed_attempt_retained",
                "error_type": "RuntimeError",
                "error": "retained failure",
                "completed_epochs": 1,
                "outer_test_outcomes_opened": False,
            },
        )

    with pytest.raises(ValueError, match="forbidden downstream artifacts"):
        validate_export(export)
