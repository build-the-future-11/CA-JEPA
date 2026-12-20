"""Validate the terminal P1 CUDA pilot as compute qualification, not a matrix fit."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


PILOT_ROOT = Path("results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/version_06_exact_cache_pass")
PILOT_OUTPUT = PILOT_ROOT / "results/conference_ready_20261207/P1/compute_pilot_cuda_kaggle_v1"
TERMINAL = Path(
    "results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/attempt_09_exact_cache_pilot_terminal_pass.json"
)
P1_PROTOCOL = Path("results/conference_ready_20261207/P1/protocol_v8/p1_protocol.json")
MODEL_REGISTRY = Path("configs/conference_ready/p1_model_registry.json")
DATA_MANIFEST = Path("data/public/processed_index_256/manifest.json")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return value


def validate(root: Path) -> list[dict[str, Any]]:
    root = root.resolve()
    terminal_path = root / TERMINAL
    output = root / PILOT_OUTPUT
    summary_path = output / "p1_compute_pilot.json"
    terminal = read_json(terminal_path)
    if terminal.get("submission_state") != "terminal_complete_reconciled":
        raise ValueError("P1 pilot terminal submission is not reconciled")
    if terminal.get("completed_pilot_slots") != 2 or terminal.get("completed_scientific_matrix_slots") != 0:
        raise ValueError("P1 pilot terminal slot counts changed")
    if terminal.get("outer_test_outcomes_opened") is not False:
        raise ValueError("P1 pilot terminal record unexpectedly opened outer outcomes")
    summary = read_json(summary_path)
    if summary.get("status") != "passed" or summary.get("outer_test_outcomes_opened") is not False:
        raise ValueError("P1 pilot summary is not passed and outcome-blind")
    if terminal.get("artifacts", {}).get("pilot_summary_sha256") != sha256(summary_path):
        raise ValueError("P1 pilot summary digest changed")
    bindings = {
        "protocol_sha256": root / P1_PROTOCOL,
        "model_registry_sha256": root / MODEL_REGISTRY,
        "data_manifest_sha256": root / DATA_MANIFEST,
    }
    for key, path in bindings.items():
        if summary.get(key) != sha256(path):
            raise ValueError(f"P1 pilot summary binding changed: {key}")
    bound_paths = [terminal_path, summary_path, *bindings.values()]
    terminal_artifacts = {
        "artifact_manifest_sha256": root / PILOT_ROOT / "artifact_sha256.txt",
        "kernel_execution_sha256": root / PILOT_ROOT / "kernel_execution.json",
        "environment_sha256": root / PILOT_ROOT / "p1_kaggle_environment.json",
        "kernel_log_sha256": root / PILOT_ROOT / "kernel.log",
    }
    for key, path in terminal_artifacts.items():
        if terminal.get("artifacts", {}).get(key) != sha256(path):
            raise ValueError(f"P1 pilot terminal artifact changed: {key}")
        bound_paths.append(path)

    rows = []
    methods = ("bounded_numerical", "bounded_temporal_ca_jepa")
    for method in methods:
        run = output / method / "attempt-001"
        receipt_path = run / "receipt.json"
        receipt = read_json(receipt_path)
        terminal_key = f"{method.replace('_ca_jepa', '')}_receipt_sha256"
        if terminal.get("artifacts", {}).get(terminal_key) != sha256(receipt_path):
            raise ValueError(f"P1 pilot receipt digest changed: {method}")
        if (
            receipt.get("status") != "completed"
            or receipt.get("evidence_type") != "p1_cuda_compute_qualification_not_scientific"
            or receipt.get("method") != method
            or receipt.get("seed") != 11
            or receipt.get("device") != "cuda"
            or receipt.get("precision") != "bf16"
            or receipt.get("epochs_run") != 2
            or receipt.get("configuration", {}).get("evaluation_roles") != ["select"]
            or set(receipt.get("predictions", {})) != {"select_clean"}
            or set(receipt.get("evaluations", {})) != {"select_clean"}
        ):
            raise ValueError(f"P1 pilot receipt contract changed: {method}")
        checkpoint = run / "checkpoint.pt"
        checkpoint_digest = sha256(checkpoint)
        if (
            receipt.get("checkpoint_sha256") != checkpoint_digest
            or summary.get("arms", {}).get(method, {}).get("checkpoint_sha256") != checkpoint_digest
            or terminal.get("remote_qualification", {}).get(method, {}).get("checkpoint_sha256") != checkpoint_digest
        ):
            raise ValueError(f"P1 pilot checkpoint binding changed: {method}")
        artifacts = [
            receipt_path,
            checkpoint,
            run / "history.json",
            run / "training_progress.json",
            run / "predictions_select_clean.json",
            run / "distribution_select_clean.npz",
            *bound_paths,
        ]
        if any(not path.is_file() for path in artifacts):
            raise FileNotFoundError(f"P1 pilot artifact is missing: {method}")
        rows.append({"method": method, "run": run, "receipt": receipt, "artifacts": artifacts})
    return rows
