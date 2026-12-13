#!/usr/bin/env python3
"""Freeze the exact P1 125-slot nested-development protocol revision 8."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SPLITS = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/p1_splits.json"
PARENT_RECEIPT = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/receipt.json"
MODEL_REGISTRY = ROOT / "configs/conference_ready/p1_model_registry.json"
MODEL_RECEIPT = ROOT / "results/conference_ready_20261207/P1/model_registry_v3/receipt.json"
DATA_MANIFEST = ROOT / "data/public/processed_index_256/manifest.json"
SUPERSEDED_PROTOCOL = ROOT / "results/conference_ready_20261207/P1/protocol_v7/p1_protocol.json"
SUPERSEDED_RECEIPT = ROOT / "results/conference_ready_20261207/P1/protocol_v7/receipt.json"
DEFAULT_OUTPUT = ROOT / "results/conference_ready_20261207/P1/protocol_v8"

ARMS = [
    "bounded_numerical",
    "bounded_static_ca_jepa",
    "bounded_temporal_ca_jepa",
    "cnn_gru",
    "convlstm",
]
SEEDS = [11, 23, 37, 51, 71]


def file_sha256(path: Path) -> str:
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


def freeze(output: Path) -> dict:
    splits = json.loads(SPLITS.read_text())
    parent_receipt = json.loads(PARENT_RECEIPT.read_text())
    model_registry = json.loads(MODEL_REGISTRY.read_text())
    model_receipt = json.loads(MODEL_RECEIPT.read_text())
    data_manifest = json.loads(DATA_MANIFEST.read_text())
    superseded_protocol = json.loads(SUPERSEDED_PROTOCOL.read_text())
    superseded_receipt = json.loads(SUPERSEDED_RECEIPT.read_text())

    if parent_receipt["status"] != "passed" or parent_receipt["verified_parent_count"] != 31:
        raise ValueError("P1.01 parent admission is not passed for all 31 experiments")
    if splits["status"] != "passed" or len(splits["folds"]) != 5:
        raise ValueError("P1.01 does not contain five passed outer folds")
    if model_receipt["status"] != "passed":
        raise ValueError("P1.02 model registry receipt is not passed")
    if model_registry["model_config"].get("metadata_dim") != 3:
        raise ValueError("P1 model registry must match the three-feature trajectory metadata")
    if model_registry["model_config"].get("context_dim") != 1:
        raise ValueError("P1 model registry must match the one-feature causal context")
    if model_receipt["registry_sha256"] != file_sha256(MODEL_REGISTRY):
        raise ValueError("P1.02 receipt does not bind the current model registry")
    registered = [entry["id"] for entry in model_registry["learned_arms"]]
    if registered != ARMS:
        raise ValueError(f"P1 arm registry changed: {registered}")
    if model_registry["matrix"]["seeds"] != SEEDS:
        raise ValueError("P1 seed registry changed")
    if len(data_manifest["records"]) != 31:
        raise ValueError("P1 source manifest is not the 31-experiment cohort")
    if superseded_receipt.get("status") != "passed" or superseded_receipt.get("dispatch_started"):
        raise ValueError("P1 protocol v7 is not an undispatched passed predecessor")
    if superseded_receipt.get("protocol_file_sha256") != file_sha256(SUPERSEDED_PROTOCOL):
        raise ValueError("P1 protocol v7 receipt does not bind its protocol bytes")
    if superseded_protocol.get("protocol_content_sha256") != superseded_receipt.get(
        "protocol_content_sha256"
    ):
        raise ValueError("P1 protocol v7 content binding changed")

    slots = [
        {
            "slot_id": f"outer-{fold['outer_fold']}-{arm}-seed-{seed}",
            "outer_fold": fold["outer_fold"],
            "arm": arm,
            "seed": seed,
        }
        for fold in splits["folds"]
        for arm in ARMS
        for seed in SEEDS
    ]
    if len(slots) != 125 or len({slot["slot_id"] for slot in slots}) != 125:
        raise ValueError("P1 matrix must contain 125 unique final slots")

    bindings = {
        "parent_receipt_sha256": file_sha256(PARENT_RECEIPT),
        "splits_sha256": file_sha256(SPLITS),
        "model_registry_sha256": file_sha256(MODEL_REGISTRY),
        "model_receipt_sha256": file_sha256(MODEL_RECEIPT),
        "data_manifest_sha256": file_sha256(DATA_MANIFEST),
        "source_tree_sha256": source_tree_sha256(),
        "freeze_script_sha256": file_sha256(Path(__file__)),
        "superseded_protocol_sha256": file_sha256(SUPERSEDED_PROTOCOL),
        "superseded_receipt_sha256": file_sha256(SUPERSEDED_RECEIPT),
    }
    protocol: dict[str, Any] = {
        "schema_version": 1,
        "project": "P1",
        "task": "P1.03",
        "revision": 8,
        "status": "frozen_not_dispatched",
        "frozen_date": "2026-12-13",
        "supersedes": "results/conference_ready_20261207/P1/protocol_v7/p1_protocol.json",
        "amendment": {
            "classification": "pre-outcome numerical implementation correction",
            "trigger": (
                "Kaggle kernel version 5 admitted the exact frozen cache and dual T4 BF16, "
                "then failed before either pilot arm completed because probability-space "
                "safe-gate BCE entered CUDA autocast."
            ),
            "change": (
                "Run safe-gate probability-space BCE explicitly in FP32 outside autocast, "
                "as already required by the frozen precision rule."
            ),
            "scientific_design_changed": False,
            "data_changed": False,
            "arms_changed": False,
            "seeds_changed": False,
            "optimization_budget_changed": False,
            "endpoints_changed": False,
            "outer_test_rules_changed": False,
            "completed_scientific_slots_before_amendment": 0,
            "outer_test_outcomes_opened_before_amendment": False,
        },
        "research_question": (
            "Does the causal image branch improve future wound-area prediction over an "
            "equal-information numerical anchor on source-verified independent experiments?"
        ),
        "claim_boundary": (
            "Exposed GigaDB development only. This protocol cannot create independent "
            "replication, protected confirmation, or verified common physical time."
        ),
        "bindings": bindings,
        "data": {
            "dataset": "GigaDB 10.5524/100118",
            "image_resolution": [256, 256],
            "parents": 31,
            "clock": "acquisition index",
            "outer_folds": 5,
            "inner_folds_per_outer": 3,
            "parent_overlap_allowed": False,
            "outcomes_used_to_construct_folds": False,
        },
        "arms": ARMS,
        "seeds": SEEDS,
        "optimization": {
            "optimizer": "AdamW",
            "learning_rate": 0.0002,
            "controller_learning_rate": 0.0005,
            "maximum_epochs": 120,
            "update_blocks_per_epoch": 4,
            "batch_size": 4,
            "gradient_clip": 1.0,
            "selection_eligible_after_epoch": 12,
            "aggregate_patience": 25,
            "precision": "BF16 autocast with FP32 loss on admitted CUDA hardware",
            "random_stream_rule": "arm, outer fold and seed determine all model and sampler streams",
        },
        "nested_selection": {
            "shadow_models_per_final_slot": 3,
            "shadow_split_rule": (
                "For inner rotation k, inner fold k is select. The other two inner "
                "folds alternate fit and meta roles by epoch. No outer-test parent is opened."
            ),
            "shadow_training_rule": (
                "Advance the three rotations synchronously. At each epoch compute "
                "parent-balanced select MAE for every rotation and its equal-weight mean."
            ),
            "checkpoint_rule": (
                "Choose the earliest eligible epoch with the lowest finite equal-weight "
                "mean inner-fold parent-balanced MAE; ties go to the earlier epoch. Stop "
                "after 25 later aggregate epochs without improvement or at epoch 120."
            ),
            "hyperparameter_rule": (
                "No target-dependent architecture, optimizer, augmentation, or loss search "
                "is permitted. The inner loop selects only the common epoch."
            ),
            "failed_shadow_rule": (
                "A nonfinite or infrastructure-failed shadow is retained. A final slot is "
                "a scientific failure unless all three rotations produce a finite common-epoch curve."
            ),
        },
        "final_refit": {
            "parents": "all parents outside the outer test fold",
            "fit_meta_schedule": (
                "At epoch e, inner fold e mod 3 is meta and the other two are fit; "
                "the assignment rotates every epoch so every parent is used without "
                "opening the outer test fold."
            ),
            "epochs": "selected common epoch plus one, using zero-based epoch numbering",
            "checkpoint": "last epoch only; no refit checkpoint is selected by an outcome",
            "outer_test_openings": 1,
        },
        "endpoints": {
            "primary": "parent-balanced absolute wound-area error",
            "primary_contrast": "bounded_temporal_ca_jepa minus bounded_numerical",
            "secondary": [
                "negative log likelihood",
                "CRPS",
                "90 percent coverage and interval width",
                "horizon-specific MAE",
                "forecast failure rate",
                "paired harm",
                "calibration",
                "worst cell-line/treatment contrast",
            ],
            "practical_margin": (
                "No efficacy promotion margin is inherited from historical 0.01. "
                "P1 may yield retain-numerical, negative, or inconclusive development decisions."
            ),
        },
        "deterministic_baselines": [
            "constant_rate",
            "nonincreasing_rate",
            "nested_ridge",
            "nested_rbf",
        ],
        "post_matrix_interventions": [
            "image_shuffled",
            "mean_image",
            "blurred_image",
            "missing_image",
            "repeated_first_frame",
            "time_permuted",
        ],
        "compute": {
            "canonical_device": "one admitted CUDA GPU per active slot",
            "pilot_slot_ids": [
                "outer-0-bounded_numerical-seed-11",
                "outer-0-bounded_temporal_ca_jepa-seed-11",
            ],
            "maximum_concurrency_before_pilot_pass": 1,
            "maximum_concurrency_after_pilot_pass": 2,
            "local_mps_or_cpu": "engineering smoke only; cannot satisfy P1.04 or P1.05",
        },
        "failure_and_integrity_rules": [
            "write protocol and immutable input hashes before dispatch",
            "never overwrite an attempt",
            "retain scientific, infrastructure and interruption failures separately",
            "changed code, data, parent, fold or model hash blocks resume",
            "every declared slot must end completed or retained as a declared failure",
            "no outer-test result may change the protocol, epoch rule or refit schedule",
        ],
        "declared_final_slots": 125,
        "slots": slots,
    }
    protocol["protocol_content_sha256"] = canonical_sha256(protocol)

    if output.exists():
        raise FileExistsError(f"Refusing to overwrite frozen protocol: {output}")
    output.mkdir(parents=True)
    (output / "p1_protocol.json").write_text(
        json.dumps(protocol, indent=2, allow_nan=False) + "\n"
    )
    receipt = {
        "schema_version": 1,
        "task": "P1.03",
        "status": "passed",
        "protocol_path": str((output / "p1_protocol.json").relative_to(ROOT)),
        "protocol_file_sha256": file_sha256(output / "p1_protocol.json"),
        "protocol_content_sha256": protocol["protocol_content_sha256"],
        "declared_final_slots": len(slots),
        "declared_shadow_fits": len(slots) * 3,
        "declared_final_refits": len(slots),
        "pilot_slot_ids": protocol["compute"]["pilot_slot_ids"],
        "outcomes_opened_during_freeze": False,
        "dispatch_started": False,
        "revision": 8,
        "supersedes_protocol_sha256": file_sha256(SUPERSEDED_PROTOCOL),
        "amendment_classification": protocol["amendment"]["classification"],
        "scientific_design_changed": False,
        "completed_scientific_slots_before_amendment": 0,
        "claim_boundary": protocol["claim_boundary"],
    }
    (output / "receipt.json").write_text(
        json.dumps(receipt, indent=2, allow_nan=False) + "\n"
    )
    return receipt


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    print(json.dumps(freeze(args.output.resolve()), indent=2))


if __name__ == "__main__":
    main()
