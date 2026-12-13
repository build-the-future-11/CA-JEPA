#!/usr/bin/env python3
"""Freeze P2's 150-slot spectral-mechanism protocol without reading outcomes."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
P1_PROTOCOL = ROOT / "results/conference_ready_20261207/P1/protocol_v8/p1_protocol.json"
P1_SPLITS = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/p1_splits.json"
P2_CONTROL = ROOT / "results/conference_ready_20261207/P2/spatial_control_v1/receipt.json"
SUPERSEDED_PROTOCOL = ROOT / "results/conference_ready_20261207/P2/protocol_v1/p2_protocol.json"
SUPERSEDED_RECEIPT = ROOT / "results/conference_ready_20261207/P2/protocol_v1/receipt.json"
DEFAULT_OUTPUT = ROOT / "results/conference_ready_20261207/P2/protocol_v2"
SEEDS = [11, 23, 37, 51, 71]
ARMS = [
    "bounded_numerical",
    "bounded_temporal_ca_jepa",
    "composition_control_ca",
    "fourier_fixed_ca",
    "fourier_learned_ca",
    "spatial_filter_ca",
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_sha256(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def freeze(output: Path) -> dict[str, Any]:
    p1 = json.loads(P1_PROTOCOL.read_text())
    splits = json.loads(P1_SPLITS.read_text())
    control = json.loads(P2_CONTROL.read_text())
    superseded_protocol = json.loads(SUPERSEDED_PROTOCOL.read_text())
    superseded_receipt = json.loads(SUPERSEDED_RECEIPT.read_text())
    if p1.get("status") != "frozen_not_dispatched" or p1.get("declared_final_slots") != 125:
        raise ValueError("P2 requires the passed 125-slot P1 protocol")
    if control.get("status") != "passed" or not control.get("same_total_and_trainable_capacity"):
        raise ValueError("P2 requires the passed capacity-matched spatial control")
    if splits.get("outcome_blind") is not True or len(splits.get("folds", [])) != 5:
        raise ValueError("P2 requires five outcome-blind parent folds")
    if superseded_receipt.get("status") != "passed" or superseded_receipt.get(
        "dispatch_admitted"
    ):
        raise ValueError("P2 protocol v1 is not a passed undispatched predecessor")
    if superseded_receipt.get("protocol_file_sha256") != sha256(SUPERSEDED_PROTOCOL):
        raise ValueError("P2 protocol v1 receipt does not bind its protocol bytes")
    if superseded_protocol.get("protocol_content_sha256") != superseded_receipt.get(
        "protocol_content_sha256"
    ):
        raise ValueError("P2 protocol v1 content binding changed")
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
    if len(slots) != 150 or len({slot["slot_id"] for slot in slots}) != 150:
        raise ValueError("P2 must contain 150 unique final slots")
    protocol: dict[str, Any] = {
        "schema_version": 1,
        "project": "P2",
        "task": "P2.03",
        "revision": 2,
        "status": "frozen_not_dispatched",
        "frozen_date": "2026-12-13",
        "supersedes": "results/conference_ready_20261207/P2/protocol_v1/p2_protocol.json",
        "amendment": {
            "classification": "upstream pre-outcome numerical implementation correction",
            "change": (
                "Rebind to P1 protocol v8 and its explicit FP32 safe-gate BCE boundary. "
                "The six arms, folds, seeds, budgets, contrasts, endpoints, and dispatch "
                "blockers are unchanged."
            ),
            "scientific_design_changed": False,
            "completed_spectral_slots_before_amendment": 0,
            "outer_test_outcomes_opened_before_amendment": False,
        },
        "designation": "exposed source-development mechanism study",
        "research_question": (
            "Does phase-preserving multiband morphology improve forecasting beyond the same "
            "raw-image encoder and capacity-matched composition controls?"
        ),
        "claim_boundary": (
            "Frequencies are cycles per pixel. No biological wavelength, physical-scale, "
            "confirmation, or mechanistic-causality claim is authorized."
        ),
        "bindings": {
            "p1_protocol_sha256": sha256(P1_PROTOCOL),
            "p1_splits_sha256": sha256(P1_SPLITS),
            "p2_control_receipt_sha256": sha256(P2_CONTROL),
            "spectral_source_sha256": sha256(ROOT / "src/ca_jepa/spectral.py"),
            "model_source_sha256": sha256(ROOT / "src/ca_jepa/model.py"),
            "training_source_sha256": sha256(ROOT / "src/ca_jepa/training.py"),
            "freeze_script_sha256": sha256(Path(__file__)),
            "superseded_protocol_sha256": sha256(SUPERSEDED_PROTOCOL),
            "superseded_receipt_sha256": sha256(SUPERSEDED_RECEIPT),
        },
        "outer_folds": splits["folds"],
        "outer_test_outcomes_opened_during_freeze": False,
        "seeds": SEEDS,
        "arms": ARMS,
        "spectral_contract": {
            "input_resolution": [256, 256],
            "reflection_padding_pixels": 8,
            "fft_normalization": "ortho",
            "phase_preserved": True,
            "initial_cutoffs_cycles_per_pixel": [0.06, 0.18],
            "mask_temperature_cycles_per_pixel": 0.015,
            "fixed_spatial_sigmas_pixels": [1.0, 3.0],
            "token_dimension": 32,
            "gain_rule": "1 + 0.5 * tanh(logit)",
            "feature_projection_initialization": "zero",
        },
        "nested_selection": p1["nested_selection"],
        "final_refit": p1["final_refit"],
        "optimization": p1["optimization"],
        "paired_random_stream_rule": (
            "All image arms share fold/seed sampler and initialization streams wherever tensor "
            "shapes permit; numerical is the separately fitted anchor."
        ),
        "primary_contrast": "fourier_learned_ca minus bounded_temporal_ca_jepa",
        "hierarchical_secondary_contrasts": [
            "fourier_fixed_ca minus bounded_temporal_ca_jepa",
            "composition_control_ca minus bounded_temporal_ca_jepa",
            "spatial_filter_ca minus bounded_temporal_ca_jepa",
        ],
        "primary_endpoint": "parent-balanced outer-fold absolute wound-area error",
        "secondary_endpoints": [
            "NLL",
            "CRPS",
            "90% interval coverage and width",
            "band cutoffs",
            "bounded gains",
            "attention entropy",
            "projection norm",
            "phase-preserving reconstruction error",
            "blur and frequency-occlusion sensitivity",
            "failure and completeness",
        ],
        "reuse_policy": {
            "eligible_p1_slots": 50,
            "arms": ["bounded_numerical", "bounded_temporal_ca_jepa"],
            "rule": (
                "Reuse only after P1.05 and only when source, fold, seed, architecture, optimizer, "
                "random streams, selected epoch, and artifact hashes are identical."
            ),
            "reuse_assumed_during_freeze": False,
        },
        "execution": {
            "canonical": "admitted CUDA after P0.12 and P1.04",
            "fixed_band_replay": "second admitted CUDA host",
            "dispatch_admitted": False,
            "dispatch_blockers": ["P0.12", "P1.04"],
        },
        "declared_final_slots": len(slots),
        "declared_shadow_fits": len(slots) * 3,
        "declared_final_refits": len(slots),
        "slots": slots,
    }
    protocol["protocol_content_sha256"] = canonical_sha256(protocol)
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite P2 protocol: {output}")
    output.mkdir(parents=True)
    protocol_path = output / "p2_protocol.json"
    protocol_path.write_text(json.dumps(protocol, indent=2, allow_nan=False) + "\n")
    receipt = {
        "schema_version": 1,
        "task": "P2.03",
        "status": "passed",
        "protocol": str(protocol_path.relative_to(ROOT)),
        "protocol_file_sha256": sha256(protocol_path),
        "protocol_content_sha256": protocol["protocol_content_sha256"],
        "declared_final_slots": len(slots),
        "declared_shadow_fits": len(slots) * 3,
        "outer_test_outcomes_opened": False,
        "dispatch_admitted": False,
        "revision": 2,
        "supersedes_protocol_sha256": sha256(SUPERSEDED_PROTOCOL),
        "scientific_design_changed": False,
        "completed_spectral_slots_before_amendment": 0,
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
