#!/usr/bin/env python3
"""Validate one retained Kaggle P3 transfer-slot export without selecting a policy."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "results/conference_ready_20261207/P3/transfer_stage1_v2/p3_transfer_stage1.json"
RUNNER = ROOT / "scripts/run_p3_transfer_stage1.py"
OUTPUT_RELATIVE = Path(
    "results/conference_ready_20261207/P3/transfer_stage1_execution_v2"
)
EXPECTED_COMMIT = "4f0607c0432c073cea28d1242666713453378291"
EXPECTED_KERNEL_SOURCE_SHA256 = (
    "98609ee35eaaf93e9099ce6044fb22b98bae6307576c40732f097d3f115d0fe2"
)
EXPECTED_SLOT_ID = "outer-0-frozen-pre-101-forecast-11"
EXPECTED_MANIFEST_SHA256 = (
    "16530910cbb13f56058034486c518cc7dd3c3de25a230a074fd76b91038d165a"
)
EXPECTED_RECORD_COUNT = 31
EXPECTED_PROTOCOL_SHA256 = (
    "9487d9dd1edfc694c12dd1cb1c852be2f5e6fcc944b0a4d646167bd51b085539"
)
EXPECTED_RUNNER_SHA256 = (
    "331c5be14bdde10345f2109fb694ad6f708327964c4d0f2fcffc018afe02a805"
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _require_equal(value: object, expected: object, label: str) -> None:
    if value != expected:
        raise ValueError(f"{label} changed: expected {expected!r}, observed {value!r}")


def _require_finite(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be numeric")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{label} must be finite")
    return result


def _resolve_bound_file(value: object, execution: Path, label: str) -> Path:
    if not isinstance(value, str) or not value:
        raise ValueError(f"Missing {label} path")
    relative = Path(value)
    if relative.is_absolute():
        raise ValueError(f"{label} path must be repository-relative")
    try:
        suffix = relative.relative_to(OUTPUT_RELATIVE)
    except ValueError as error:
        raise ValueError(f"{label} path is outside the frozen P3 execution root") from error
    path = (execution / suffix).resolve()
    try:
        path.relative_to(execution.resolve())
    except ValueError as error:
        raise ValueError(f"{label} path escapes the retained execution root") from error
    if not path.is_file():
        raise FileNotFoundError(f"Missing {label}: {path}")
    return path


def _require_digest(path: Path, expected: object, label: str) -> None:
    if not isinstance(expected, str) or sha256(path) != expected:
        raise ValueError(f"{label} digest changed")


def _protocol_slot() -> tuple[dict[str, Any], dict[str, Any]]:
    _require_digest(PROTOCOL, EXPECTED_PROTOCOL_SHA256, "Frozen P3 protocol")
    _require_digest(RUNNER, EXPECTED_RUNNER_SHA256, "Frozen P3 runner")
    protocol = read_json(PROTOCOL)
    if not isinstance(protocol, dict):
        raise ValueError("Frozen P3 protocol is malformed")
    slots = protocol.get("slots")
    if not isinstance(slots, list):
        raise ValueError("Frozen P3 protocol has no slot list")
    matches = [value for value in slots if value.get("slot_id") == EXPECTED_SLOT_ID]
    if len(matches) != 1:
        raise ValueError("Frozen P3 protocol does not contain exactly one expected slot")
    return protocol, matches[0]


def _validate_input_verification(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("Kaggle input verification is malformed")
    expected = {
        "schema_version": 1,
        "dataset": "ryangomez010/ca-jepa-p1-frozen-processed-cache-20261213",
        "dataset_version": 1,
        "manifest_sha256": EXPECTED_MANIFEST_SHA256,
        "verified_record_count": EXPECTED_RECORD_COUNT,
        "all_manifest_file_hashes_match": True,
    }
    for key, expected_value in expected.items():
        _require_equal(value.get(key), expected_value, f"Input verification {key}")
    return value


def _validate_checkpoint_verification(
    value: object, protocol: dict[str, Any]
) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("Kaggle checkpoint verification is malformed")
    _require_equal(value.get("schema_version"), 1, "Checkpoint verification schema")
    _require_equal(
        value.get("protocol_sha256"), EXPECTED_PROTOCOL_SHA256, "Checkpoint protocol binding"
    )
    _require_equal(
        value.get("runner_sha256"), EXPECTED_RUNNER_SHA256, "Checkpoint runner binding"
    )
    _require_equal(value.get("installed_checkpoint_count"), 5, "Installed checkpoint count")
    expected = {
        (slot["encoder_checkpoint"], slot["encoder_checkpoint_sha256"])
        for slot in protocol["slots"]
        if slot.get("encoder_checkpoint") is not None
    }
    installed = value.get("installed")
    if not isinstance(installed, list):
        raise ValueError("Installed checkpoint inventory is malformed")
    observed = set()
    for item in installed:
        if not isinstance(item, dict):
            raise ValueError("Installed checkpoint entry is malformed")
        path, digest, source = item.get("path"), item.get("sha256"), item.get("source")
        if not isinstance(path, str) or not isinstance(digest, str):
            raise ValueError("Installed checkpoint binding is malformed")
        if not isinstance(source, str) or not source.startswith("/kaggle/input/"):
            raise ValueError("Installed checkpoint source is not Kaggle input-bound")
        observed.add((path, digest))
    _require_equal(observed, expected, "Installed checkpoint bindings")
    return value


def _validate_shadow_selection(
    selection: dict[str, Any], execution: Path, slot: dict[str, Any]
) -> dict[str, Any]:
    expected = {
        "schema_version": 1,
        "task": "P3.05",
        "slot_id": EXPECTED_SLOT_ID,
        "status": "source_shadow_selection_completed",
        "protocol_sha256": EXPECTED_PROTOCOL_SHA256,
        "runner_sha256": EXPECTED_RUNNER_SHA256,
        "policy": slot["policy"],
        "pretraining_seed": slot["pretraining_seed"],
        "forecast_seed": slot["forecast_seed"],
        "outer_test_outcomes_opened": False,
        "final_refit_completed": False,
    }
    for key, expected_value in expected.items():
        _require_equal(selection.get(key), expected_value, f"Shadow selection {key}")
    selected_epoch = selection.get("selected_epoch")
    if not isinstance(selected_epoch, int) or not 0 <= selected_epoch < 120:
        raise ValueError("Selected shadow epoch is outside the frozen budget")
    selected_mean = _require_finite(selection.get("selected_mean_mae"), "Selected shadow mean")
    curve = selection.get("curve")
    if not isinstance(curve, list) or len(curve) <= selected_epoch:
        raise ValueError("Aggregate shadow curve does not contain the selected epoch")
    _require_equal(curve[selected_epoch].get("epoch"), selected_epoch, "Selected curve epoch")
    if abs(_require_finite(curve[selected_epoch].get("mean_mae"), "Selected curve mean") - selected_mean) > 1e-12:
        raise ValueError("Selected shadow mean does not match the aggregate curve")
    receipts = selection.get("shadow_receipts")
    if not isinstance(receipts, list) or len(receipts) != 3:
        raise ValueError("Shadow selection must bind exactly three receipts")
    if {item.get("rotation") for item in receipts if isinstance(item, dict)} != {0, 1, 2}:
        raise ValueError("Shadow selection rotations changed")
    for item in receipts:
        receipt_path = _resolve_bound_file(item.get("receipt"), execution, "shadow receipt")
        history_path = _resolve_bound_file(item.get("history"), execution, "shadow history")
        _require_digest(receipt_path, item.get("receipt_sha256"), "Shadow receipt")
        _require_digest(history_path, item.get("history_sha256"), "Shadow history")
        receipt = read_json(receipt_path)
        history = read_json(history_path)
        if not isinstance(receipt, dict) or not isinstance(history, list):
            raise ValueError("Shadow evidence is malformed")
        receipt_expected = {
            "schema_version": 1,
            "task": "P3.05",
            "status": "completed",
            "slot_id": EXPECTED_SLOT_ID,
            "rotation": item["rotation"],
            "protocol_sha256": EXPECTED_PROTOCOL_SHA256,
            "runner_sha256": EXPECTED_RUNNER_SHA256,
            "policy": slot["policy"],
            "pretraining_seed": slot["pretraining_seed"],
            "forecast_seed": slot["forecast_seed"],
            "selected_common_epoch": selected_epoch,
            "outer_test_outcomes_opened": False,
        }
        for key, expected_value in receipt_expected.items():
            _require_equal(receipt.get(key), expected_value, f"Shadow receipt {key}")
        if len(history) <= selected_epoch:
            raise ValueError("Shadow history does not contain the selected epoch")
        _require_equal(history[selected_epoch].get("epoch"), selected_epoch, "Shadow history epoch")
        score = _require_finite(
            history[selected_epoch].get("selection_mae"), "Shadow selection score"
        )
        if abs(
            _require_finite(
                receipt.get("selection_mae_at_common_epoch"), "Shadow receipt score"
            )
            - score
        ) > 1e-12:
            raise ValueError("Shadow receipt score does not match its history")
        checkpoint = _resolve_bound_file(receipt.get("checkpoint"), execution, "shadow checkpoint")
        _require_digest(checkpoint, receipt.get("checkpoint_sha256"), "Shadow checkpoint")
    return selection


def _validate_completed_slot(
    execution: Path, slot: dict[str, Any]
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    slot_root = execution / "slots" / EXPECTED_SLOT_ID
    slot_names = sorted(path.name for path in (execution / "slots").iterdir() if path.is_dir())
    _require_equal(slot_names, [EXPECTED_SLOT_ID], "Retained execution slot inventory")
    selection_path = slot_root / "shadow_selection.json"
    final_path = slot_root / "final_refit/attempt-001/receipt.json"
    summary_path = slot_root / "slot_summary.json"
    selection = read_json(selection_path)
    final = read_json(final_path)
    summary = read_json(summary_path)
    if not all(isinstance(value, dict) for value in (selection, final, summary)):
        raise ValueError("Completed slot receipts are malformed")
    _validate_shadow_selection(selection, execution, slot)
    final_expected = {
        "schema_version": 1,
        "task": "P3.05",
        "slot_id": EXPECTED_SLOT_ID,
        "status": "completed",
        "protocol_sha256": EXPECTED_PROTOCOL_SHA256,
        "runner_sha256": EXPECTED_RUNNER_SHA256,
        "policy": slot["policy"],
        "pretraining_seed": slot["pretraining_seed"],
        "forecast_seed": slot["forecast_seed"],
        "selected_common_epoch": selection["selected_epoch"],
        "selected_source_validation_mean_mae": selection["selected_mean_mae"],
        "epochs_run": selection["selected_epoch"] + 1,
        "selection_outcomes_used_for_refit_checkpoint": False,
        "outer_test_openings": 1,
        "outer_test_outcomes_opened": True,
    }
    for key, expected_value in final_expected.items():
        _require_equal(final.get(key), expected_value, f"Final receipt {key}")
    if not isinstance(final.get("test_clean"), dict) or not final["test_clean"]:
        raise ValueError("Final receipt has no retained outer-test summary")
    for path_key, digest_key, label in (
        ("checkpoint", "checkpoint_sha256", "final checkpoint"),
        ("history", "history_sha256", "final history"),
        ("predictions", "predictions_sha256", "final predictions"),
        ("distribution", "distribution_sha256", "final distribution"),
    ):
        path = _resolve_bound_file(final.get(path_key), execution, label)
        _require_digest(path, final.get(digest_key), label.capitalize())
    history = read_json(_resolve_bound_file(final["history"], execution, "final history"))
    if not isinstance(history, list) or len(history) != final["epochs_run"]:
        raise ValueError("Final history length does not match the frozen refit epoch count")
    summary_expected = {
        "schema_version": 1,
        "task": "P3.05",
        "slot_id": EXPECTED_SLOT_ID,
        "status": "completed",
        "protocol_sha256": EXPECTED_PROTOCOL_SHA256,
        "runner_sha256": EXPECTED_RUNNER_SHA256,
        "policy": slot["policy"],
        "pretraining_seed": slot["pretraining_seed"],
        "forecast_seed": slot["forecast_seed"],
        "selected_epoch": selection["selected_epoch"],
        "selected_mean_mae": selection["selected_mean_mae"],
        "final_refit_completed": True,
        "outer_test_outcomes_opened": True,
    }
    for key, expected_value in summary_expected.items():
        _require_equal(summary.get(key), expected_value, f"Slot summary {key}")
    _require_digest(
        selection_path, summary.get("shadow_selection_sha256"), "Slot summary shadow selection"
    )
    _require_digest(final_path, summary.get("final_refit_receipt_sha256"), "Slot summary final receipt")
    _require_equal(
        _resolve_bound_file(summary.get("shadow_selection"), execution, "summary shadow selection"),
        selection_path.resolve(),
        "Summary shadow-selection path",
    )
    _require_equal(
        _resolve_bound_file(summary.get("final_refit_receipt"), execution, "summary final receipt"),
        final_path.resolve(),
        "Summary final-receipt path",
    )
    if list(execution.rglob("policy_selection*.json")):
        raise ValueError("One-slot export must not contain policy selection")
    if list(execution.rglob("failure.json")):
        raise ValueError("Completed one-slot export contains retained failure receipts")
    return selection, final, summary


def _validate_failed_slot(
    execution: Path, slot: dict[str, Any]
) -> list[dict[str, Any]]:
    slot_root = execution / "slots" / EXPECTED_SLOT_ID
    failures = []
    for rotation in range(3):
        path = slot_root / "shadows" / f"rotation-{rotation}" / "attempt-001/failure.json"
        failure = read_json(path)
        if not isinstance(failure, dict):
            raise ValueError(f"Shadow failure {rotation} is malformed")
        expected = {
            "schema_version": 1,
            "task": "P3.05",
            "slot_id": EXPECTED_SLOT_ID,
            "rotation": rotation,
            "status": "failed_attempt_retained",
            "outer_test_outcomes_opened": False,
        }
        for key, expected_value in expected.items():
            _require_equal(failure.get(key), expected_value, f"Shadow failure {rotation} {key}")
        completed_epochs = failure.get("completed_epochs")
        if not isinstance(completed_epochs, int) or completed_epochs < 0:
            raise ValueError(f"Shadow failure {rotation} has invalid completed epochs")
        if not isinstance(failure.get("error_type"), str) or not failure["error_type"]:
            raise ValueError(f"Shadow failure {rotation} has no error type")
        if not isinstance(failure.get("error"), str) or not failure["error"]:
            raise ValueError(f"Shadow failure {rotation} has no error message")
        failures.append(
            {
                "rotation": rotation,
                "completed_epochs": completed_epochs,
                "error_type": failure["error_type"],
                "error": failure["error"],
                "path": str(path.relative_to(execution)),
                "sha256": sha256(path),
            }
        )
    forbidden = [
        slot_root / "shadow_selection.json",
        slot_root / "final_refit/attempt-001/receipt.json",
        slot_root / "slot_summary.json",
        execution / "p3_stage1_analysis.json",
    ]
    present = [str(path.relative_to(execution)) for path in forbidden if path.exists()]
    if present:
        raise ValueError(f"Failed P3 slot contains forbidden downstream artifacts: {present}")
    return failures


def _inventory(directory: Path) -> list[dict[str, object]]:
    return [
        {
            "path": str(path.relative_to(directory)),
            "bytes": path.stat().st_size,
            "sha256": sha256(path),
        }
        for path in sorted(directory.rglob("*"))
        if path.is_file()
    ]


def validate_export(export: Path) -> dict[str, Any]:
    export = export.resolve()
    if not export.is_dir():
        raise FileNotFoundError(f"Missing retained Kaggle export: {export}")
    protocol, slot = _protocol_slot()
    environment = read_json(export / "p3_kaggle_environment.json")
    if not isinstance(environment, dict):
        raise ValueError("Kaggle environment receipt is malformed")
    _require_equal(
        environment.get("kernel_source_sha256"),
        EXPECTED_KERNEL_SOURCE_SHA256,
        "Environment kernel source binding",
    )
    _require_equal(environment.get("cuda_available"), True, "Kaggle CUDA availability")
    names = environment.get("cuda_device_names")
    if not isinstance(names, list) or not names or not all(isinstance(name, str) for name in names):
        raise ValueError("Kaggle environment has no CUDA device inventory")
    execution_receipt = export / "kernel_execution.json"
    failure_receipt = export / "kernel_failure.json"
    if execution_receipt.exists() == failure_receipt.exists():
        raise ValueError("Export must contain exactly one terminal kernel receipt")
    inventory = _inventory(export)
    if failure_receipt.exists():
        failure = read_json(failure_receipt)
        if not isinstance(failure, dict):
            raise ValueError("Kernel failure receipt is malformed")
        expected = {
            "schema_version": 1,
            "status": "failed_attempt_retained",
            "source_commit": EXPECTED_COMMIT,
            "kernel_source_sha256": EXPECTED_KERNEL_SOURCE_SHA256,
            "slot_id": EXPECTED_SLOT_ID,
            "policy_selection_completed": False,
        }
        for key, expected_value in expected.items():
            _require_equal(failure.get(key), expected_value, f"Kernel failure {key}")
        if not isinstance(failure.get("stage"), str) or not failure["stage"]:
            raise ValueError("Kernel failure has no stage")
        if not isinstance(failure.get("error_type"), str) or not failure["error_type"]:
            raise ValueError("Kernel failure has no error type")
        if not isinstance(failure.get("error"), str) or not failure["error"]:
            raise ValueError("Kernel failure has no error message")
        report = {
            "schema_version": 1,
            "status": "failed_attempt_retained",
            "validated_at_utc": datetime.now(timezone.utc).isoformat(),
            "source_commit": EXPECTED_COMMIT,
            "kernel_source_sha256": EXPECTED_KERNEL_SOURCE_SHA256,
            "slot_id": EXPECTED_SLOT_ID,
            "failure_stage": failure["stage"],
            "outer_test_outcomes_opened": failure.get("outer_test_outcomes_opened"),
            "policy_selection_completed": False,
            "file_count": len(inventory),
            "inventory": inventory,
        }
        if failure["stage"] == "p3_transfer_slot":
            _require_equal(
                failure.get("outer_test_outcomes_opened"),
                False,
                "Failed P3 slot outer-test state",
            )
            input_verification = read_json(export / "p1_bound_input_verification.json")
            checkpoint_verification = read_json(export / "p3_checkpoint_verification.json")
            _validate_input_verification(input_verification)
            _validate_checkpoint_verification(checkpoint_verification, protocol)
            execution = export / OUTPUT_RELATIVE
            if not execution.is_dir():
                raise FileNotFoundError(f"Missing retained failed P3 execution tree: {execution}")
            shadow_failures = _validate_failed_slot(execution, slot)
            report.update(
                input_verification=input_verification,
                checkpoint_verification=checkpoint_verification,
                failed_shadow_rotations=shadow_failures,
                completed_shadow_fits=0,
                completed_final_slots=0,
            )
        return report
    kernel = read_json(execution_receipt)
    input_verification = read_json(export / "p1_bound_input_verification.json")
    checkpoint_verification = read_json(export / "p3_checkpoint_verification.json")
    if not isinstance(kernel, dict):
        raise ValueError("Kernel execution receipt is malformed")
    _validate_input_verification(input_verification)
    _validate_checkpoint_verification(checkpoint_verification, protocol)
    expected = {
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
    }
    for key, expected_value in expected.items():
        _require_equal(kernel.get(key), expected_value, f"Kernel execution {key}")
    execution = export / OUTPUT_RELATIVE
    if not execution.is_dir():
        raise FileNotFoundError(f"Missing retained P3 execution tree: {execution}")
    selection, final, summary = _validate_completed_slot(execution, slot)
    return {
        "schema_version": 1,
        "status": "passed",
        "validated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_commit": EXPECTED_COMMIT,
        "kernel_source_sha256": EXPECTED_KERNEL_SOURCE_SHA256,
        "protocol_sha256": EXPECTED_PROTOCOL_SHA256,
        "runner_sha256": EXPECTED_RUNNER_SHA256,
        "slot_id": EXPECTED_SLOT_ID,
        "policy": slot["policy"],
        "pretraining_seed": slot["pretraining_seed"],
        "forecast_seed": slot["forecast_seed"],
        "selected_epoch": selection["selected_epoch"],
        "selected_source_validation_mean_mae": selection["selected_mean_mae"],
        "test_clean": final["test_clean"],
        "completed_final_slots": 1,
        "completed_shadow_fits": 3,
        "outer_test_outcomes_opened": summary["outer_test_outcomes_opened"],
        "policy_selection_completed": False,
        "file_count": len(inventory),
        "inventory": inventory,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("export", type=Path)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    report = validate_export(args.export)
    rendered = json.dumps(report, indent=2, allow_nan=False) + "\n"
    if args.receipt is not None:
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        with args.receipt.open("x", encoding="utf-8") as handle:
            handle.write(rendered)
    sys.stdout.write(rendered)
    return 0 if report["status"] == "passed" else 2


if __name__ == "__main__":
    raise SystemExit(main())
