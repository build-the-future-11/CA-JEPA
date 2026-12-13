#!/usr/bin/env python3
"""Freeze exact source-only selection rules for P1's four registered baselines."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
P1_PROTOCOL = ROOT / "results/conference_ready_20261207/P1/protocol_v8/p1_protocol.json"
P1_SPLITS = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/p1_splits.json"
MODEL_REGISTRY = ROOT / "configs/conference_ready/p1_model_registry.json"
DATA_MANIFEST = ROOT / "data/public/processed_index_256/manifest.json"
BASELINE_RUNNER = ROOT / "scripts/run_p1_baselines.py"
MATRIX_RUNNER = ROOT / "scripts/run_p1_matrix.py"
DEFAULT_OUTPUT = ROOT / "results/conference_ready_20261207/P1/baseline_protocol_v1"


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
    registry = json.loads(MODEL_REGISTRY.read_text(encoding="utf-8"))
    names = [item["id"] for item in registry["deterministic_and_kernel_baselines"]]
    if names != p1.get("deterministic_baselines"):
        raise ValueError("P1 protocol and model registry baseline identities differ")
    if names != ["constant_rate", "nonincreasing_rate", "nested_ridge", "nested_rbf"]:
        raise ValueError("P1 registered baseline order changed")
    if len(p1.get("slots", [])) != 125 or p1.get("status") != "frozen_not_dispatched":
        raise ValueError("P1 protocol v8 is not the frozen 125-slot design")

    protocol: dict[str, Any] = {
        "schema_version": 1,
        "project": "P1",
        "task": "P1.05",
        "component": "deterministic_and_kernel_baselines",
        "revision": 1,
        "status": "frozen_not_dispatched",
        "frozen_date": "2026-12-13",
        "dependency": "all 125 learned P1.05 slots reconcile before any baseline outer fold opens",
        "claim_boundary": (
            "Source-cohort development comparators only. Baseline results cannot create "
            "independent replication, protected confirmation, or physical-time claims."
        ),
        "bindings": {
            "p1_protocol_sha256": file_sha256(P1_PROTOCOL),
            "p1_splits_sha256": file_sha256(P1_SPLITS),
            "model_registry_sha256": file_sha256(MODEL_REGISTRY),
            "data_manifest_sha256": file_sha256(DATA_MANIFEST),
            "matrix_runner_sha256": file_sha256(MATRIX_RUNNER),
            "baseline_runner_sha256": file_sha256(BASELINE_RUNNER),
            "freeze_script_sha256": file_sha256(Path(__file__)),
        },
        "baselines": names,
        "data_contract": {
            "cutoff": 12.0,
            "future_times": [24.0, 36.0],
            "outer_folds": 5,
            "inner_folds_per_outer": 3,
            "selection_uses_outer_test": False,
            "parent_overlap_allowed": False,
        },
        "methods": {
            "constant_rate": {
                "implementation": "ca_jepa.baselines.constant_rate",
                "fit": "per-parent least-squares linear rate from observed prefix only",
                "hyperparameters": None,
            },
            "nonincreasing_rate": {
                "implementation": "ca_jepa.baselines.exponential_decay",
                "fit": "per-parent log-linear prefix fit with slope clamped at zero maximum",
                "epsilon": 1e-6,
                "hyperparameters": None,
            },
            "nested_ridge": {
                "implementation": "ca_jepa.baselines.RidgeResidualBaseline",
                "penalty_grid": [0.01, 0.1, 1.0, 10.0, 100.0],
                "selection": "three frozen inner rotations; mean parent-balanced MAE",
                "tie_break": "largest penalty",
                "final_fit": "all outer-development parents",
            },
            "nested_rbf": {
                "implementation": "ca_jepa.baselines.GaussianProcessBaseline",
                "length_scale_grid": [0.25, 0.5, 1.0, 2.0, 4.0],
                "noise_grid": [0.001, 0.01, 0.1],
                "selection": "three frozen inner rotations; mean parent-balanced MAE",
                "tie_break": "largest length scale, then largest noise",
                "final_fit": "all outer-development parents",
            },
        },
        "scoring": {
            "selection_endpoint": "parent-balanced absolute wound-area error",
            "ineligible_targets": "excluded only by the frozen target mask",
            "nonfinite_prediction": "candidate hyperparameter receives infinite selection score",
            "outer_openings": "one per baseline family and outer fold after complete learned matrix",
        },
        "execution": {
            "device": "CPU",
            "precision": "repository tensor dtype and NumPy float64 linear algebra",
            "overwrite_allowed": False,
            "declared_outer_folds": 5,
            "declared_baseline_families": 4,
            "declared_outer_evaluations": 20,
        },
        "outer_test_outcomes_opened_during_freeze": False,
    }
    protocol["protocol_content_sha256"] = canonical_sha256(protocol)
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite frozen P1 baseline protocol: {output}")
    output.mkdir(parents=True)
    protocol_path = output / "p1_baselines.json"
    protocol_path.write_text(json.dumps(protocol, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    receipt = {
        "schema_version": 1,
        "task": "P1.05",
        "component": "deterministic_and_kernel_baselines",
        "status": "passed",
        "protocol_path": str(protocol_path.relative_to(ROOT)),
        "protocol_file_sha256": file_sha256(protocol_path),
        "protocol_content_sha256": protocol["protocol_content_sha256"],
        "declared_outer_folds": 5,
        "declared_baseline_families": 4,
        "declared_outer_evaluations": 20,
        "outcomes_opened_during_freeze": False,
        "dispatch_started": False,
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
