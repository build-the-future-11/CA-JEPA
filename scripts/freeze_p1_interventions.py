#!/usr/bin/env python3
"""Freeze the exact inference-only P1.06 intervention protocol."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
P1_PROTOCOL = ROOT / "results/conference_ready_20261207/P1/protocol_v8/p1_protocol.json"
P1_SPLITS = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/p1_splits.json"
DATA_MANIFEST = ROOT / "data/public/processed_index_256/manifest.json"
MATRIX_RUNNER = ROOT / "scripts/run_p1_matrix.py"
INTERVENTION_RUNNER = ROOT / "scripts/run_p1_interventions.py"
DEFAULT_OUTPUT = ROOT / "results/conference_ready_20261207/P1/intervention_protocol_v1"
SEED = 90210


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_sha256(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def freeze(output: Path) -> dict[str, Any]:
    p1 = json.loads(P1_PROTOCOL.read_text(encoding="utf-8"))
    interventions = p1.get("post_matrix_interventions")
    expected = [
        "image_shuffled",
        "mean_image",
        "blurred_image",
        "missing_image",
        "repeated_first_frame",
        "time_permuted",
    ]
    if interventions != expected:
        raise ValueError("P1 protocol v8 intervention names or order changed")
    if p1.get("status") != "frozen_not_dispatched" or len(p1.get("slots", [])) != 125:
        raise ValueError("P1 protocol v8 is not the frozen 125-slot matrix")

    semantics = {
        "image_shuffled": {
            "scope": "held-out outer-test parent rows within one frozen slot",
            "operation": (
                "Sort parent IDs, map each recipient to the next parent cyclically, copy "
                "the donor image tensor at matching prefix positions, and apply the "
                "recipient image-availability mask."
            ),
            "preserved": [
                "recipient parent identity",
                "recipient times and masks",
                "recipient numerical history and metadata",
                "targets and target masks",
            ],
            "randomness": "none",
        },
        "mean_image": {
            "scope": "each held-out parent independently",
            "operation": (
                "Replace every available prefix image with that parent's pixelwise mean over available prefix images."
            ),
            "preserved": ["image-availability mask", "all non-image inputs", "targets"],
            "randomness": "none",
        },
        "blurred_image": {
            "scope": "each prefix image independently",
            "operation": (
                "Apply a 3-by-3 average pool with stride 1 and zero padding 1, then zero "
                "all unavailable image positions."
            ),
            "preserved": ["image-availability mask", "all non-image inputs", "targets"],
            "randomness": "none",
        },
        "missing_image": {
            "scope": "all held-out prefix images",
            "operation": (
                "Set image tensors and image masks to zero and set both image-availability "
                "predictor channels (context channel 0 and numerical channel 3) to zero."
            ),
            "preserved": [
                "numerical history channels 0 through 2",
                "times and metadata",
                "targets and target masks",
            ],
            "randomness": "none",
        },
        "repeated_first_frame": {
            "scope": "each held-out parent independently",
            "operation": (
                "Replace every available prefix image with the earliest available prefix image for that parent."
            ),
            "preserved": ["image-availability mask", "all non-image inputs", "targets"],
            "randomness": "none",
        },
        "time_permuted": {
            "scope": "available prefix images within each held-out parent independently",
            "operation": (
                "Permute available image tensors across their existing prefix positions "
                "using a parent-specific SHA-256-derived stream."
            ),
            "preserved": [
                "image-availability mask",
                "times",
                "numerical history and metadata",
                "targets and target masks",
            ],
            "randomness": (
                "deterministic CPU torch.Generator seeded by the first eight SHA-256 bytes "
                "of '90210:<parent-id>', reduced modulo 2^31"
            ),
        },
    }
    bindings = {
        "p1_protocol_sha256": file_sha256(P1_PROTOCOL),
        "p1_matrix_runner_sha256": file_sha256(MATRIX_RUNNER),
        "p1_splits_sha256": file_sha256(P1_SPLITS),
        "data_manifest_sha256": file_sha256(DATA_MANIFEST),
        "intervention_runner_sha256": file_sha256(INTERVENTION_RUNNER),
        "freeze_script_sha256": file_sha256(Path(__file__)),
    }
    protocol: dict[str, Any] = {
        "schema_version": 1,
        "project": "P1",
        "task": "P1.06",
        "revision": 1,
        "status": "frozen_not_dispatched",
        "frozen_date": "2026-12-13",
        "dependency": "P1.05 complete 125-slot matrix reconciliation",
        "claim_boundary": (
            "Inference-only source-cohort sensitivity analysis. These interventions cannot "
            "create independent replication, protected confirmation, or causal attribution."
        ),
        "bindings": bindings,
        "interventions": interventions,
        "transform_semantics": semantics,
        "seed": SEED,
        "execution": {
            "checkpoint_rule": "reuse each frozen P1.05 final-refit checkpoint byte-for-byte",
            "preprocessing_rule": "reuse the checkpoint-bound fitted standardizer",
            "clean_replay_rule": (
                "Before interventions, replay clean held-out inference and require identical "
                "row identities and failure flags with maximum eligible prediction drift 2e-5."
            ),
            "refit_allowed": False,
            "model_selection_allowed": False,
            "intervention_outcomes_may_change_protocol": False,
            "canonical_device": "CUDA",
            "canonical_precision": "BF16 autocast",
            "overwrite_allowed": False,
        },
        "analysis_boundary": (
            "P1.06 writes condition-level predictions and distribution tensors only. Parent-level "
            "contrasts, intervals, and decisions remain P1.07."
        ),
        "declared_slots": 125,
        "conditions_per_slot": 6,
        "declared_intervention_evaluations": 750,
        "outer_test_outcomes_opened_during_freeze": False,
    }
    protocol["protocol_content_sha256"] = canonical_sha256(protocol)

    if output.exists():
        raise FileExistsError(f"Refusing to overwrite frozen P1.06 protocol: {output}")
    output.mkdir(parents=True)
    protocol_path = output / "p1_interventions.json"
    protocol_path.write_text(json.dumps(protocol, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    receipt = {
        "schema_version": 1,
        "task": "P1.06",
        "status": "passed",
        "protocol_path": str(protocol_path.relative_to(ROOT)),
        "protocol_file_sha256": file_sha256(protocol_path),
        "protocol_content_sha256": protocol["protocol_content_sha256"],
        "declared_slots": 125,
        "conditions_per_slot": 6,
        "declared_intervention_evaluations": 750,
        "outcomes_opened_during_freeze": False,
        "dispatch_started": False,
        "checkpoint_refit_performed": False,
        "model_selection_performed": False,
        "claim_boundary": protocol["claim_boundary"],
    }
    (output / "receipt.json").write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return receipt


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    print(json.dumps(freeze(args.output.resolve()), indent=2))


if __name__ == "__main__":
    main()
