#!/usr/bin/env python3
"""Freeze P4 source-development folds, rule grid, controls, and endpoints."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
P4_PARITY = ROOT / "results/conference_ready_20261207/P4/mass_parity_v1/receipt.json"
P1_SPLITS = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/p1_splits.json"
CACHE = ROOT / "results/baseline_challenge_cache_20261201/cache.npz"
CACHE_RECEIPT = ROOT / "results/baseline_challenge_cache_20261201/receipt.json"
DEFAULT_OUTPUT = ROOT / "results/conference_ready_20261207/P4/protocol_v1"
CONFIGURATIONS = [(damping, geometry) for damping in (0.5, 0.8, 0.95, 1.0) for geometry in (0.0, 0.5, 1.0)]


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
    parity = json.loads(P4_PARITY.read_text())
    splits = json.loads(P1_SPLITS.read_text())
    cache_receipt = json.loads(CACHE_RECEIPT.read_text())
    if parity.get("status") != "passed" or parity.get("maximum_mass_error", 1) > parity.get("tolerance", 0):
        raise ValueError("P4.01 mathematical parity is not passed")
    if cache_receipt.get("status") != "verified_development_cache":
        raise ValueError("P4 source cache is not verified")
    if cache_receipt.get("artifacts", {}).get("cache.npz") != sha256(CACHE):
        raise ValueError("P4 source cache bytes changed")
    with np.load(CACHE, allow_pickle=False) as archive:
        groups = archive["groups"].astype(str)
        domains = archive["domains"].astype(str)
    gigadb_groups = sorted(set(groups[domains == "GigaDB"]))
    if len(gigadb_groups) != 28 or any(not group.startswith("GigaDB::") for group in gigadb_groups):
        raise ValueError("P4 requires the 28 eligible GigaDB shape parents")
    eligible_ids = {group.removeprefix("GigaDB::") for group in gigadb_groups}
    folds = []
    seen = []
    for outer in splits["folds"]:
        test = sorted(eligible_ids.intersection(outer["test_experiment_ids"]))
        train = sorted(eligible_ids.difference(test))
        if not test or set(train) & set(test):
            raise ValueError(f"Invalid P4 outer fold {outer['outer_fold']}")
        seen.extend(test)
        folds.append(
            {
                "outer_fold": outer["outer_fold"],
                "train_parent_ids": train,
                "test_parent_ids": test,
            }
        )
    if sorted(seen) != sorted(eligible_ids) or len(seen) != len(set(seen)):
        raise ValueError("Every eligible P4 parent must appear in exactly one outer test fold")
    protocol: dict[str, Any] = {
        "schema_version": 1,
        "project": "P4",
        "task": "P4.02",
        "status": "frozen_not_dispatched",
        "frozen_date": "2026-12-12",
        "designation": "exposed source development only",
        "research_question": "Can a causal mass-conserving geometric front improve future 8x8 occupancy over fixed controls on held-out GigaDB parents?",
        "claim_boundary": "All outcomes are exposed development evidence; HUVEC and SKOV3 are stress cohorts, not protected confirmation.",
        "bindings": {
            "p4_parity_receipt_sha256": sha256(P4_PARITY),
            "p1_splits_sha256": sha256(P1_SPLITS),
            "cache_receipt_sha256": sha256(CACHE_RECEIPT),
            "cache_sha256": sha256(CACHE),
            "lean_front_source_sha256": sha256(ROOT / "src/ca_jepa/lean_front.py"),
            "boundary_source_sha256": sha256(ROOT / "src/ca_jepa/boundary_forecast.py"),
            "freeze_script_sha256": sha256(Path(__file__)),
        },
        "data": {
            "primary_domain": "GigaDB",
            "eligible_parents": 28,
            "case_rows": int((domains == "GigaDB").sum()),
            "parent_definition": "source-verified independent GigaDB experiment",
            "clock": "acquisition index, not physical time",
            "external_stress_domains": ["HUVEC", "SKOV3"],
            "external_stress_use": "fixed selected source rule only; no retuning or promotion",
        },
        "outer_folds": folds,
        "candidate_grid": [
            {"damping": damping, "geometry_weight": geometry}
            for damping, geometry in CONFIGURATIONS
        ],
        "selection": {
            "rule": "within each outer fold choose the lowest parent-balanced training MAE; exact ties use ascending damping then geometry weight",
            "outcomes_available_to_selection": "outer-train parents only",
            "outer_test_openings": 1,
            "failed_case_rule": "retain and count as incomplete; no complete-case substitution",
        },
        "comparators": [
            "persistence",
            "linear erosion",
            "exponential fallback",
            "late-linear fallback secondary",
            "KPP occupancy surrogate",
            "nested numerical ridge",
            "nested numerical RBF",
            "frozen historical numerical model",
            "uniform-mass control",
            "shifted-shape control",
        ],
        "nondeployable_diagnostics": ["oracle reference mask"],
        "primary_endpoint": "parent-balanced mean absolute error across 64 occupancy cells",
        "primary_contrast": "source-selected LeanFront minus fixed linear erosion",
        "secondary_endpoints": [
            "mass error",
            "centered spatial error",
            "IoU at 0.5",
            "failure and completeness",
            "worst-parent harm",
        ],
        "forbidden_endpoint": "physical Hausdorff distance until physical scale is independently verified",
        "resampling": {
            "unit": "parent",
            "bootstrap_resamples": 20000,
            "seed": 20261203,
            "reporting": "paired parent differences with percentile interval and all parent values",
        },
        "execution": {
            "primary": "local CPU only after P0.12",
            "independent_replay": "separate clean CPU host",
            "determinism_tolerance": 1e-12,
            "dispatch_admitted": False,
            "dispatch_blocker": "P0.12 independent restore and baseline freeze is not passed",
        },
        "outcomes_opened_during_freeze": False,
    }
    protocol["protocol_content_sha256"] = canonical_sha256(protocol)
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite P4 protocol: {output}")
    output.mkdir(parents=True)
    protocol_path = output / "p4_protocol.json"
    protocol_path.write_text(json.dumps(protocol, indent=2, allow_nan=False) + "\n")
    receipt = {
        "schema_version": 1,
        "task": "P4.02",
        "status": "passed",
        "protocol": str(protocol_path.relative_to(ROOT)),
        "protocol_file_sha256": sha256(protocol_path),
        "protocol_content_sha256": protocol["protocol_content_sha256"],
        "eligible_parents": len(eligible_ids),
        "outer_folds": len(folds),
        "candidate_configurations": len(CONFIGURATIONS),
        "outcomes_opened_during_freeze": False,
        "dispatch_admitted": False,
        "dispatch_blocker": protocol["execution"]["dispatch_blocker"],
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
