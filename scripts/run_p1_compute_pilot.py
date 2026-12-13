#!/usr/bin/env python3
"""Run P1's two-arm, outer-test-sealed CUDA qualification pilot.

This is a compute qualification, not one of the 125 scientific refits.  It
uses the frozen full-resolution architecture, one declared inner rotation and
the canonical optimizer/batch/update settings for two epochs.  Only the inner
selection fold is evaluated; outer-test labels are never loaded into a batch.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time
from typing import Any

import numpy as np
import torch

from ca_jepa.biological import bind_parents, read_units
from ca_jepa.data import load_trajectories, make_batch, select_groups
from ca_jepa.model import CAJEPA, ModelConfig
from ca_jepa.preprocessing import Standardizer
from ca_jepa.training import evaluate, move_batch, seed_all, train_run


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "results/conference_ready_20261207/P1/protocol_v8/p1_protocol.json"
PROTOCOL_RECEIPT = ROOT / "results/conference_ready_20261207/P1/protocol_v8/receipt.json"
SPLITS = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/p1_splits.json"
UNITS = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/biological_units.json"
MODEL_REGISTRY = ROOT / "configs/conference_ready/p1_model_registry.json"
MODEL_RECEIPT = ROOT / "results/conference_ready_20261207/P1/model_registry_v3/receipt.json"
DATASET = ROOT / "data/public/processed_index_256"
PILOT_ARMS = ("bounded_numerical", "bounded_temporal_ca_jepa")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def source_tree_sha256() -> str:
    digest = hashlib.sha256()
    for path in sorted((ROOT / "src/ca_jepa").glob("*.py")):
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def verify_inputs() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    protocol = read_json(PROTOCOL)
    receipt = read_json(PROTOCOL_RECEIPT)
    registry = read_json(MODEL_REGISTRY)
    model_receipt = read_json(MODEL_RECEIPT)
    if receipt.get("status") != "passed" or receipt.get("dispatch_started"):
        raise ValueError("P1.03 must be passed and undispatched")
    if receipt.get("protocol_file_sha256") != sha256(PROTOCOL):
        raise ValueError("P1 protocol receipt does not bind the protocol bytes")
    if protocol.get("protocol_content_sha256") != receipt.get("protocol_content_sha256"):
        raise ValueError("P1 protocol content binding changed")
    bindings = protocol.get("bindings", {})
    expected = {
        "parent_receipt_sha256": ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/receipt.json",
        "splits_sha256": SPLITS,
        "model_registry_sha256": MODEL_REGISTRY,
        "model_receipt_sha256": MODEL_RECEIPT,
        "data_manifest_sha256": DATASET / "manifest.json",
        "freeze_script_sha256": ROOT / "scripts/freeze_p1_protocol.py",
    }
    for key, path in expected.items():
        if bindings.get(key) != sha256(path):
            raise ValueError(f"Frozen P1 binding changed: {key}")
    if bindings.get("source_tree_sha256") != source_tree_sha256():
        raise ValueError("Frozen P1 source tree changed")
    if model_receipt.get("status") != "passed" or model_receipt.get("registry_sha256") != sha256(MODEL_REGISTRY):
        raise ValueError("P1 model registry receipt is stale")
    if registry["model_config"].get("metadata_dim") != 3 or registry["model_config"].get("context_dim") != 1:
        raise ValueError("P1 registry does not match the trajectory input contract")
    expected_slots = {f"outer-0-{arm}-seed-11" for arm in PILOT_ARMS}
    if set(protocol["compute"]["pilot_slot_ids"]) != expected_slots:
        raise ValueError("P1 pilot slot identities changed")
    return protocol, read_json(SPLITS), registry


def pilot_split_payload(split_payload: dict[str, Any], units: list[Any]) -> dict[str, list[str]]:
    fold = next(item for item in split_payload["folds"] if item["outer_fold"] == 0)
    inner = sorted(fold["inner_folds"], key=lambda item: item["inner_fold"])
    if [item["inner_fold"] for item in inner] != [0, 1, 2]:
        raise ValueError("Outer fold zero must have the three frozen inner rotations")
    parent = {unit.acquisition_id: unit.parent_key for unit in units}

    def bind(values: list[str]) -> list[str]:
        if not set(values).issubset(parent):
            raise ValueError("Frozen split contains an unmapped acquisition")
        return [parent[value] for value in values]

    # Rotation zero selects on inner fold zero.  The training harness swaps the
    # other two disjoint folds between fit and meta roles each epoch.
    result = {
        "fit": bind(inner[1]["select_experiment_ids"]),
        "meta": bind(inner[2]["select_experiment_ids"]),
        "select": bind(inner[0]["select_experiment_ids"]),
        "calibration": [],
        "test": bind(fold["test_experiment_ids"]),
    }
    role_sets = {key: set(value) for key, value in result.items() if key != "calibration"}
    if role_sets["fit"] & role_sets["meta"] or role_sets["fit"] & role_sets["select"] or role_sets["meta"] & role_sets["select"]:
        raise ValueError("Inner pilot roles overlap")
    if role_sets["test"] & (role_sets["fit"] | role_sets["meta"] | role_sets["select"]):
        raise ValueError("Outer-test parents overlap development roles")
    return result


def pilot_configuration(
    model_config: dict[str, Any], *, device: str, precision: str, engineering_smoke: bool
) -> dict[str, Any]:
    pilot_model = model_config if not engineering_smoke else {
        "metadata_dim": model_config["metadata_dim"],
        "context_dim": model_config["context_dim"],
        "time_unit": model_config["time_unit"],
        "max_step": model_config["max_step"],
        "stem_stride": model_config["stem_stride"],
        "encoder_chunk_size": model_config["encoder_chunk_size"],
        "residual_bound": model_config["residual_bound"],
        "safe_gate_max": model_config["safe_gate_max"],
        "temporal_delta_max": model_config["temporal_delta_max"],
    }
    return {
        "evidence_type": (
            "engineering_smoke_only" if engineering_smoke else "p1_cuda_compute_qualification_not_scientific"
        ),
        "capacity": "compact" if engineering_smoke else "full",
        "epochs": 1 if engineering_smoke else 2,
        "warmup_epochs": 1,
        "steps_per_epoch": 1 if engineering_smoke else 4,
        "batch_size": 2 if engineering_smoke else 4,
        "patience": 0,
        "selection_start_epoch": 0,
        "learning_rate": 0.0002,
        "controller_lr": 0.0005,
        "cpu_threads": 1,
        "cutoff": 12.0,
        "future_times": [24.0, 36.0],
        "hurdle": True,
        "device": device,
        "precision": precision,
        "evaluation_roles": ["select"],
        "model": pilot_model,
    }


def precision_parity(
    checkpoint_path: Path,
    receipt: dict[str, Any],
    trajectories: list[Any],
    select_ids: list[str],
    device: str,
) -> dict[str, Any]:
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
    seed_all(int(checkpoint["seed"]))
    model = CAJEPA(ModelConfig(**checkpoint["model_config"]))
    model.load_state_dict(checkpoint["model_state"])
    model.to(device).eval()
    scaler = Standardizer(**checkpoint["preprocessing"])
    batch = scaler.transform(
        make_batch(select_groups(trajectories, select_ids), cutoff=12.0, future_times=[24.0, 36.0])
    )
    batch = move_batch(batch, device)
    predictions: dict[str, np.ndarray] = {}
    for precision in ("fp32", "bf16"):
        with torch.autocast(
            device_type=torch.device(device).type,
            dtype=torch.bfloat16,
            enabled=precision == "bf16",
        ):
            rows, _, _ = evaluate(model, batch)
        predictions[precision] = np.asarray(
            [row["prediction"] for row in rows if row["eligible"] and not row["failure"]],
            dtype=np.float64,
        )
    if not len(predictions["fp32"]) or predictions["fp32"].shape != predictions["bf16"].shape:
        raise RuntimeError("Precision parity did not produce matched eligible forecasts")
    delta = np.abs(predictions["fp32"] - predictions["bf16"])
    max_absolute = float(delta.max())
    return {
        "status": "passed" if np.isfinite(delta).all() and max_absolute <= 0.02 else "failed",
        "eligible_predictions": int(len(delta)),
        "max_absolute_prediction_difference": max_absolute,
        "mean_absolute_prediction_difference": float(delta.mean()),
        "fixed_tolerance": 0.02,
        "checkpoint_sha256": receipt["checkpoint_sha256"],
    }


def run(output: Path, *, device: str, precision: str, engineering_smoke: bool) -> dict[str, Any]:
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite pilot attempt: {output}")
    if engineering_smoke:
        if device != "cpu" or precision != "fp32":
            raise ValueError("Engineering smoke is fixed to CPU FP32")
    elif device != "cuda" or precision != "bf16":
        raise ValueError("Canonical P1.04 qualification requires CUDA BF16")

    protocol, frozen_splits, registry = verify_inputs()
    units = read_units(UNITS)
    trajectories = bind_parents(load_trajectories(DATASET, verify=True), units)
    if {len(trajectory.metadata) for trajectory in trajectories} != {3}:
        raise ValueError("Trajectory metadata dimension changed")
    splits = pilot_split_payload(frozen_splits, units)
    config = pilot_configuration(
        registry["model_config"], device=device, precision=precision, engineering_smoke=engineering_smoke
    )
    output.mkdir(parents=True)
    started = time.perf_counter()
    arms: dict[str, Any] = {}
    try:
        for arm in PILOT_ARMS:
            arm_output = output / arm / "attempt-001"
            arm_started = time.perf_counter()
            receipt = train_run(trajectories, splits, config, arm, 11, arm_output)
            elapsed = time.perf_counter() - arm_started
            declared = next(item for item in registry["learned_arms"] if item["id"] == arm)
            if not engineering_smoke and receipt["parameters_total"] != declared["expected_parameters"]:
                raise ValueError(f"Pilot parameter mismatch for {arm}")
            parity = (
                {"status": "not_run", "reason": "CPU smoke cannot qualify BF16 parity"}
                if engineering_smoke
                else precision_parity(arm_output / "checkpoint.pt", receipt, trajectories, splits["select"], device)
            )
            arms[arm] = {
                "status": "completed",
                "slot_id": f"outer-0-{arm}-seed-11",
                "rotation": 0,
                "receipt": str((arm_output / "receipt.json").relative_to(ROOT)),
                "checkpoint_sha256": receipt["checkpoint_sha256"],
                "parameters_total": receipt["parameters_total"],
                "parameters_optimized": receipt["parameters_optimized"],
                "epochs_run": receipt["epochs_run"],
                "wall_seconds": elapsed,
                "cuda_peak_memory_bytes": receipt["cuda_peak_memory_bytes"],
                "precision_parity": parity,
                "projected_single_120_epoch_shadow_gpu_hours": elapsed * (120 / config["epochs"]) / 3600,
            }
    except Exception as error:
        failure = {
            "schema_version": 1,
            "task": "P1.04",
            "status": "failed_attempt_retained",
            "error_type": type(error).__name__,
            "error": str(error),
            "completed_arms": arms,
            "outer_test_outcomes_opened": False,
        }
        (output / "failure.json").write_text(json.dumps(failure, indent=2, allow_nan=False) + "\n")
        raise

    per_shadow_hours = sum(
        arm["projected_single_120_epoch_shadow_gpu_hours"] for arm in arms.values()
    ) / len(arms)
    canonical = not engineering_smoke
    parity_passed = all(arm["precision_parity"]["status"] == "passed" for arm in arms.values())
    summary = {
        "schema_version": 1,
        "task": "P1.04",
        "status": "passed" if canonical and parity_passed else "engineering_smoke_completed",
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "claim_boundary": (
            "Compute qualification only. No outer-test outcome was opened and no scientific efficacy result was produced."
        ),
        "protocol": str(PROTOCOL.relative_to(ROOT)),
        "protocol_sha256": sha256(PROTOCOL),
        "model_registry_sha256": sha256(MODEL_REGISTRY),
        "data_manifest_sha256": sha256(DATASET / "manifest.json"),
        "runner_sha256": sha256(Path(__file__)),
        "source_tree_sha256": source_tree_sha256(),
        "device": device,
        "precision": precision,
        "pilot_epochs": config["epochs"],
        "update_blocks_per_epoch": config["steps_per_epoch"],
        "outer_test_outcomes_opened": False,
        "evaluated_roles": ["select"],
        "arms": arms,
        "total_wall_seconds": time.perf_counter() - started,
        "projected_mean_single_120_epoch_shadow_gpu_hours": per_shadow_hours,
        "projected_375_shadow_gpu_hours": per_shadow_hours * 375,
        "monetary_cost": "not_calculated_without_an_admitted_provider_rate",
        "next_dispatch_concurrency": 2 if canonical and parity_passed else 0,
    }
    (output / "p1_compute_pilot.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--device", choices=("cuda", "cpu"), default="cuda")
    parser.add_argument("--precision", choices=("bf16", "fp32"), default="bf16")
    parser.add_argument("--engineering-smoke", action="store_true")
    args = parser.parse_args()
    result = run(
        args.output.resolve(),
        device=args.device,
        precision=args.precision,
        engineering_smoke=args.engineering_smoke,
    )
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
