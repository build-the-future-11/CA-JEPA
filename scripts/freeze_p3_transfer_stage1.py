#!/usr/bin/env python3
"""Freeze P3's first-fold 80-slot transfer stage without reading outcomes."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import torch

from ca_jepa.model import CAJEPA, ModelConfig
from ca_jepa.training import METHODS


ROOT = Path(__file__).resolve().parents[1]
P1_PROTOCOL = ROOT / "results/conference_ready_20261207/P1/protocol_v8/p1_protocol.json"
P1_SPLITS = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/p1_splits.json"
P1_REGISTRY = ROOT / "configs/conference_ready/p1_model_registry.json"
P3_STUDY = ROOT / "results/conference_ready_20261207/P3/pretraining_five_seed_kaggle_v2"
SUPERSEDED_PROTOCOL = ROOT / "results/conference_ready_20261207/P3/transfer_stage1_v1/p3_transfer_stage1.json"
SUPERSEDED_RECEIPT = ROOT / "results/conference_ready_20261207/P3/transfer_stage1_v1/receipt.json"
DEFAULT_OUTPUT = ROOT / "results/conference_ready_20261207/P3/transfer_stage1_v2"
PRETRAINING_SEEDS = [101, 211, 307, 401, 503]
FORECAST_SEEDS = [11, 23, 37, 51, 71]
POLICIES = ["frozen", "full_finetune", "last_two_stages"]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_sha256(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def source_tree_sha256() -> str:
    digest = hashlib.sha256()
    for path in sorted((ROOT / "src/ca_jepa").glob("*.py")):
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def p1_model_config(base: dict[str, Any], method: str) -> ModelConfig:
    values = dict(base)
    values["widths"] = tuple(values["widths"])
    spec = METHODS[method]
    values["gate_mode"] = spec.get("gate_mode", "learned")
    for flag in (
        "residual_prior",
        "safe_residual_gate",
        "temporal_delta_fusion",
        "exact_safe_median",
        "learned_numerical_anchor",
        "temporal_rate_normalization",
    ):
        values[flag] = bool(spec.get(flag, False))
    return ModelConfig(**values)


def checkpoint_records() -> list[dict[str, Any]]:
    records = []
    data_binding = None
    registry = json.loads(P1_REGISTRY.read_text())
    config = p1_model_config(registry["model_config"], "bounded_temporal_ca_jepa")
    expected = CAJEPA(config).encoder.state_dict()
    for seed in PRETRAINING_SEEDS:
        run = P3_STUDY / f"runs/seed-{seed}/attempt-001/run"
        receipt = json.loads((run / "receipt.json").read_text())
        checkpoint = run / "best.pt"
        digest = sha256(checkpoint)
        if receipt.get("status") != "completed" or receipt.get("seed") != seed:
            raise ValueError(f"P3 pretraining seed {seed} is not complete")
        if receipt.get("best_checkpoint_sha256") != digest:
            raise ValueError(f"P3 checkpoint receipt mismatch for seed {seed}")
        payload = torch.load(checkpoint, map_location="cpu", weights_only=True)
        encoder = payload.get("encoder_state", {})
        if encoder.keys() != expected.keys() or any(encoder[key].shape != expected[key].shape for key in expected):
            raise ValueError(f"P3 checkpoint is not the exact P1 encoder for seed {seed}")
        if data_binding is None:
            data_binding = payload.get("data_sha256")
        if not data_binding or payload.get("data_sha256") != data_binding:
            raise ValueError("P3 checkpoints do not share one admitted pretraining-data binding")
        records.append(
            {
                "pretraining_seed": seed,
                "path": str(checkpoint.relative_to(ROOT)),
                "sha256": digest,
                "selected_epoch": receipt["selected_epoch"],
                "validation_balanced_mse": receipt["selected_validation_balanced_mse"],
                "pretraining_data_sha256": data_binding,
            }
        )
    return records


def freeze(output: Path) -> dict[str, Any]:
    p1 = json.loads(P1_PROTOCOL.read_text())
    p1_splits = json.loads(P1_SPLITS.read_text())
    reconciliation = json.loads((P3_STUDY / "reconciliation.json").read_text())
    execution = json.loads((P3_STUDY / "kaggle_execution_receipt.json").read_text())
    superseded_protocol = json.loads(SUPERSEDED_PROTOCOL.read_text())
    superseded_receipt = json.loads(SUPERSEDED_RECEIPT.read_text())
    if p1.get("status") != "frozen_not_dispatched" or p1.get("bindings", {}).get("source_tree_sha256") != source_tree_sha256():
        raise ValueError("Current source is not bound by the P1 protocol")
    if reconciliation.get("status") != "complete" or reconciliation.get("completed_slots") != 5:
        raise ValueError("P3.03 five-seed matrix is not reconciled")
    if execution.get("status") != "completed" or execution.get("completed_slots") != 5:
        raise ValueError("P3.03 Kaggle execution receipt is incomplete")
    if superseded_receipt.get("status") != "passed" or superseded_receipt.get("dispatch_started"):
        raise ValueError("P3 transfer protocol v1 is not an undispatched passed predecessor")
    if superseded_receipt.get("protocol_file_sha256") != sha256(SUPERSEDED_PROTOCOL):
        raise ValueError("P3 transfer protocol v1 receipt does not bind its protocol bytes")
    if superseded_protocol.get("protocol_content_sha256") != superseded_receipt.get(
        "protocol_content_sha256"
    ):
        raise ValueError("P3 transfer protocol v1 content binding changed")
    outer = next(fold for fold in p1_splits["folds"] if fold["outer_fold"] == 0)
    checkpoints = checkpoint_records()
    checkpoint_by_seed = {item["pretraining_seed"]: item for item in checkpoints}
    slots = []
    for policy in POLICIES:
        trainability = {"frozen": "frozen", "full_finetune": "all", "last_two_stages": "last_two_stages"}[policy]
        for pretraining_seed in PRETRAINING_SEEDS:
            for forecast_seed in FORECAST_SEEDS:
                checkpoint = checkpoint_by_seed[pretraining_seed]
                slots.append(
                    {
                        "slot_id": f"outer-0-{policy}-pre-{pretraining_seed}-forecast-{forecast_seed}",
                        "outer_fold": 0,
                        "policy": policy,
                        "encoder_trainable_policy": trainability,
                        "pretraining_seed": pretraining_seed,
                        "forecast_seed": forecast_seed,
                        "encoder_checkpoint": checkpoint["path"],
                        "encoder_checkpoint_sha256": checkpoint["sha256"],
                        "pretraining_data_sha256": checkpoint["pretraining_data_sha256"],
                    }
                )
    for forecast_seed in FORECAST_SEEDS:
        slots.append(
            {
                "slot_id": f"outer-0-scratch-forecast-{forecast_seed}",
                "outer_fold": 0,
                "policy": "scratch",
                "encoder_trainable_policy": "all",
                "pretraining_seed": None,
                "forecast_seed": forecast_seed,
                "encoder_checkpoint": None,
                "encoder_checkpoint_sha256": None,
                "pretraining_data_sha256": None,
            }
        )
    if len(slots) != 80 or len({slot["slot_id"] for slot in slots}) != 80:
        raise ValueError("P3 stage one must contain 80 unique final slots")
    protocol: dict[str, Any] = {
        "schema_version": 1,
        "project": "P3",
        "task": "P3.04",
        "revision": 2,
        "status": "frozen_not_dispatched",
        "frozen_date": "2026-12-13",
        "supersedes": "results/conference_ready_20261207/P3/transfer_stage1_v1/p3_transfer_stage1.json",
        "amendment": {
            "classification": "upstream pre-outcome numerical implementation correction",
            "change": (
                "Rebind to P1 protocol v8 and its explicit FP32 safe-gate BCE boundary. "
                "The transfer matrix, checkpoints, policies, seeds, budgets, selection, and "
                "outer-test rules are unchanged."
            ),
            "scientific_design_changed": False,
            "completed_transfer_slots_before_amendment": 0,
            "outer_test_outcomes_opened_before_amendment": False,
        },
        "designation": "representation-transfer development only",
        "research_question": "Does source-separated QPI pretraining improve matched P1 forecasting across pretraining seeds?",
        "claim_boundary": "First exposed GigaDB development fold only; no confirmation, clinical or independent-replication claim.",
        "bindings": {
            "p1_protocol_sha256": sha256(P1_PROTOCOL),
            "p1_splits_sha256": sha256(P1_SPLITS),
            "p1_model_registry_sha256": sha256(P1_REGISTRY),
            "p3_pretraining_protocol_sha256": sha256(P3_STUDY / "protocol.json"),
            "p3_reconciliation_sha256": sha256(P3_STUDY / "reconciliation.json"),
            "p3_execution_receipt_sha256": sha256(P3_STUDY / "kaggle_execution_receipt.json"),
            "source_tree_sha256": source_tree_sha256(),
            "freeze_script_sha256": sha256(Path(__file__)),
            "superseded_protocol_sha256": sha256(SUPERSEDED_PROTOCOL),
            "superseded_receipt_sha256": sha256(SUPERSEDED_RECEIPT),
        },
        "outer_fold": 0,
        "outer_test_experiment_ids": outer["test_experiment_ids"],
        "outer_test_outcomes_opened_during_freeze": False,
        "inner_folds": outer["inner_folds"],
        "forecast_method": "bounded_temporal_ca_jepa",
        "policies": {
            "scratch": "random P1 initialization with all online parameters trainable",
            "frozen": "selected pretrained encoder frozen; downstream P1 modules trainable",
            "full_finetune": "selected pretrained encoder and downstream P1 modules trainable",
            "last_two_stages": "only the final two residual encoder stages and latent projection trainable, plus downstream P1 modules",
        },
        "pretraining_checkpoints": checkpoints,
        "forecast_seeds": FORECAST_SEEDS,
        "nested_training": p1["nested_selection"],
        "final_refit": p1["final_refit"],
        "optimization": p1["optimization"],
        "policy_selection": {
            "eligible_data": "equal-weight mean of the three source inner-fold parent-balanced validation MAEs in outer fold zero",
            "unit": "pretraining policy averaged across all five pretraining seeds and five matched forecast seeds",
            "rule": "select the lowest finite mean; ties within 1e-12 choose frozen, then last_two_stages, then full_finetune",
            "scratch_role": "matched reference, not an eligible pretrained policy",
            "outer_test_use": "forbidden during policy selection",
            "failed_slot_rule": "retain failure; a policy with any unresolved or nonfinite slot is ineligible",
        },
        "required_post_stage_controls": [
            "training-set mean reconstruction",
            "visible-pixel mean",
            "random frozen encoder",
            "shuffled pretraining images",
            "matched-update scratch training",
        ],
        "declared_final_slots": 80,
        "declared_shadow_fits": 240,
        "declared_final_refits": 80,
        "slots": slots,
    }
    protocol["protocol_content_sha256"] = canonical_sha256(protocol)
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite P3 stage-one freeze: {output}")
    output.mkdir(parents=True)
    protocol_path = output / "p3_transfer_stage1.json"
    protocol_path.write_text(json.dumps(protocol, indent=2, allow_nan=False) + "\n")
    receipt = {
        "schema_version": 1,
        "task": "P3.04",
        "status": "passed",
        "protocol": str(protocol_path.relative_to(ROOT)),
        "protocol_file_sha256": sha256(protocol_path),
        "protocol_content_sha256": protocol["protocol_content_sha256"],
        "declared_final_slots": len(slots),
        "declared_shadow_fits": 240,
        "pretraining_checkpoints": len(checkpoints),
        "outer_test_outcomes_opened": False,
        "dispatch_started": False,
        "revision": 2,
        "supersedes_protocol_sha256": sha256(SUPERSEDED_PROTOCOL),
        "scientific_design_changed": False,
        "completed_transfer_slots_before_amendment": 0,
    }
    (output / "receipt.json").write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n")
    return receipt


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    print(json.dumps(freeze(args.output.resolve()), indent=2))


if __name__ == "__main__":
    main()
