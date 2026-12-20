#!/usr/bin/env python3
"""Audit the terminal P3 Kaggle package without mutating retained evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import torch

from ca_jepa.study_runtime import verify_frozen_inputs


EXPECTED_SEEDS = (101, 211, 307, 401, 503)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def validate_run(study: Path, seed: int) -> dict[str, Any]:
    slot = study / "runs" / f"seed-{seed}"
    attempt = slot / "attempt-001"
    run = attempt / "run"
    completion = read_json(slot / "completion.json")
    result_path = attempt / "result.json"
    result = read_json(result_path)
    require(completion.get("status") == "passed", f"seed {seed}: completion is not passed")
    require(completion.get("selected_attempt") == 1, f"seed {seed}: unexpected selected attempt")
    require(completion.get("result_sha256") == sha256_file(result_path), f"seed {seed}: changed result receipt")
    require(result.get("status") == "passed" and result.get("returncode") == 0, f"seed {seed}: failed result")
    require(result.get("slot_id") == f"seed-{seed}" and result.get("attempt") == 1, f"seed {seed}: result identity")
    require(result.get("stdout_sha256") == sha256_file(attempt / "stdout.log"), f"seed {seed}: changed stdout")
    require(result.get("stderr_sha256") == sha256_file(attempt / "stderr.log"), f"seed {seed}: changed stderr")

    receipt_path = run / "receipt.json"
    history_path = run / "history.json"
    protocol = read_json(run / "protocol.json")
    receipt = read_json(receipt_path)
    history = read_json(history_path)
    require(receipt.get("status") == "completed" and receipt.get("seed") == seed, f"seed {seed}: receipt identity")
    epochs = receipt.get("epochs")
    require(isinstance(epochs, int) and epochs == 100, f"seed {seed}: unexpected epoch budget")
    require(isinstance(history, list) and len(history) == epochs, f"seed {seed}: incomplete history")
    require([row.get("epoch") for row in history] == list(range(1, epochs + 1)), f"seed {seed}: epoch sequence")
    for row in history:
        for key in ("learning_rate", "train_masked_mse", "validation_balanced_mse"):
            value = row.get(key)
            require(isinstance(value, (int, float)) and math.isfinite(value), f"seed {seed}: nonfinite {key}")
        groups = row.get("validation_group_mse")
        require(isinstance(groups, dict) and set(groups) == {"A2058", "G361"}, f"seed {seed}: validation groups")
        require(all(isinstance(value, (int, float)) and math.isfinite(value) for value in groups.values()), f"seed {seed}: group MSE")

    selected = min(history, key=lambda row: row["validation_balanced_mse"])
    require(receipt.get("selected_epoch") == selected["epoch"], f"seed {seed}: selected epoch")
    selected_mse = receipt.get("selected_validation_balanced_mse")
    require(isinstance(selected_mse, (int, float)), f"seed {seed}: selected MSE type")
    require(math.isclose(selected_mse, selected["validation_balanced_mse"], abs_tol=1e-15), f"seed {seed}: selected MSE")

    best_path = run / "best.pt"
    last_path = run / "last.pt"
    require(receipt.get("best_checkpoint_sha256") == sha256_file(best_path), f"seed {seed}: changed best checkpoint")
    require(receipt.get("last_checkpoint_sha256") == sha256_file(last_path), f"seed {seed}: changed last checkpoint")
    best = torch.load(best_path, map_location="cpu", weights_only=True)
    last = torch.load(last_path, map_location="cpu", weights_only=True)
    expected_keys = {
        "data_sha256",
        "decoder_state",
        "encoder_state",
        "epoch",
        "optimizer_state",
        "seed",
        "validation_balanced_mse",
    }
    require(set(best) == expected_keys and set(last) == expected_keys, f"seed {seed}: checkpoint schema")
    require(best["seed"] == seed and best["epoch"] == selected["epoch"], f"seed {seed}: best checkpoint identity")
    require(last["seed"] == seed and last["epoch"] == epochs, f"seed {seed}: last checkpoint identity")
    require(math.isclose(best["validation_balanced_mse"], selected_mse, abs_tol=1e-15), f"seed {seed}: best score")
    require(
        math.isclose(last["validation_balanced_mse"], history[-1]["validation_balanced_mse"], abs_tol=1e-15),
        f"seed {seed}: last score",
    )
    require(best["data_sha256"] == protocol.get("data_sha256"), f"seed {seed}: checkpoint data digest")
    require(bool(best["encoder_state"]) and bool(best["decoder_state"]), f"seed {seed}: empty model state")

    return {
        "seed": seed,
        "epochs": epochs,
        "selected_epoch": selected["epoch"],
        "selected_validation_balanced_mse": selected_mse,
        "final_validation_balanced_mse": history[-1]["validation_balanced_mse"],
        "seconds": receipt.get("seconds"),
        "history_sha256": sha256_file(history_path),
        "receipt_sha256": sha256_file(receipt_path),
        "best_checkpoint_sha256": receipt["best_checkpoint_sha256"],
        "last_checkpoint_sha256": receipt["last_checkpoint_sha256"],
    }


def audit(study: Path, repository_root: Path, archive: Path | None = None) -> dict[str, Any]:
    input_problems = verify_frozen_inputs(study, repository_root)
    require(not input_problems, "Frozen input verification failed: " + "; ".join(input_problems))
    matrix = read_json(study / "matrix.json")
    observed_seeds = tuple(int(slot["slot_id"].removeprefix("seed-")) for slot in matrix.get("slots", []))
    require(observed_seeds == EXPECTED_SEEDS, f"Unexpected seed matrix: {observed_seeds}")
    reconciliation_path = study / "reconciliation.json"
    reconciliation = read_json(reconciliation_path)
    require(reconciliation.get("status") == "complete", "Study reconciliation is not complete")
    require(reconciliation.get("declared_slots") == 5 and reconciliation.get("completed_slots") == 5, "Study is not 5/5")
    require(reconciliation.get("completed") == [f"seed-{seed}" for seed in EXPECTED_SEEDS], "Completed seed identities differ")
    execution_path = study / "kaggle_execution_receipt.json"
    execution = read_json(execution_path)
    require(execution.get("status") == "completed" and execution.get("completed_slots") == 5, "Kaggle execution receipt")
    require(execution.get("cuda_device") == "Tesla T4", "Unadmitted accelerator")

    runs = [validate_run(study, seed) for seed in EXPECTED_SEEDS]
    selected_scores = [run["selected_validation_balanced_mse"] for run in runs]
    receipt = {
        "schema_version": 1,
        "status": "verified_complete",
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "study": study.name,
        "source_revision": execution.get("revision"),
        "designation": "representation development only",
        "completed_slots": len(runs),
        "declared_slots": len(EXPECTED_SEEDS),
        "reconciliation_sha256": sha256_file(reconciliation_path),
        "kaggle_execution_receipt_sha256": sha256_file(execution_path),
        "runs": runs,
        "selected_validation_balanced_mse": {
            "mean": statistics.fmean(selected_scores),
            "sample_standard_deviation": statistics.stdev(selected_scores),
            "minimum": min(selected_scores),
            "maximum": max(selected_scores),
        },
        "truth_boundary": "Five self-supervised representation-development seeds completed; no forecasting, segmentation, or protected-confirmation efficacy is established.",
    }
    if archive is not None:
        receipt["downloaded_archive"] = {
            "path": archive.name,
            "bytes": archive.stat().st_size,
            "sha256": sha256_file(archive),
        }
    return receipt


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, required=True)
    parser.add_argument("--repository-root", type=Path, default=Path("."))
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    receipt = audit(args.study, args.repository_root, args.archive)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
