#!/usr/bin/env python3
"""Compare frozen safe-gate policies without hiding unfavorable outcomes."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from ca_jepa.metrics import paired_cluster_bootstrap
from ca_jepa.training import json_write


POLICIES = ("conservative", "balanced", "permissive", "ablation")


def read(path: Path):
    return json.loads(path.read_text())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matrix")
    parser.add_argument("--retained-comparison", default="results/continuation_20261119/comparison_v3.json")
    args = parser.parse_args()
    root = Path(args.matrix)
    retained_path = Path(args.retained_comparison)
    result = {
        "status": "complete",
        "selection_rule": "lowest exact-ensemble MAE on the three selection movies; test is not used for policy choice",
        "claim_boundary": "Exploratory repeated use of five test movies and eight outcomes; seeds are not biological replicates.",
        "policies": {},
    }
    constant_groups = None
    for policy in POLICIES:
        directory = root / policy
        completion = read(directory / "summary.json")
        resolved = completion["completed_runs"] + len(completion["failed_runs"])
        if resolved != completion["planned_runs"]:
            raise RuntimeError(f"Unresolved policy matrix: {policy} ({resolved}/{completion['planned_runs']})")
        ensemble = read(directory / "ensemble_summary.json")
        method = ensemble["methods"]["safe_residual_ca_jepa"]
        clean = method["conditions"]["test_clean"]
        selection = method["conditions"]["select_clean"]
        baseline = read(directory / "baseline_results.json")["constant_rate"]
        if constant_groups is None:
            constant_groups = baseline["group_mae"]
        elif baseline["group_mae"] != constant_groups:
            raise RuntimeError("Constant-rate baseline changed across frozen policies")
        receipts = [read(p) for p in sorted((directory / "safe_residual_ca_jepa").glob("seed_*/receipt.json"))]
        gate = [r["evaluations"]["test_clean"]["diagnostics"]["mean_correction_gate"] for r in receipts]
        correction = [r["evaluations"]["test_clean"]["diagnostics"]["mean_absolute_applied_correction"] for r in receipts]
        result["policies"][policy] = {
            "planned": completion["planned_runs"],
            "completed": completion["completed_runs"],
            "failures": completion["failed_runs"],
            "selection_mae": selection["mae"],
            "test_mae": clean["mae"],
            "test_group_mae": clean["group_mae"],
            "constant_rate_mae": baseline["mae"],
            "test_minus_constant_rate": paired_cluster_bootstrap(clean["group_mae"], baseline["group_mae"]),
            "mean_seed_gate": float(np.mean(gate)) if gate else None,
            "maximum_seed_gate_mean": float(np.max(gate)) if gate else None,
            "mean_absolute_applied_correction": float(np.mean(correction)) if correction else None,
            "corruption_mae": {name: values["mae"] for name, values in method["conditions"].items() if name.startswith("test_")},
        }
    candidates = [p for p in POLICIES if result["policies"][p]["completed"]]
    selected = min(candidates, key=lambda p: (result["policies"][p]["selection_mae"], POLICIES.index(p)))
    result["selected_policy"] = selected
    result["selected_policy_test"] = result["policies"][selected]
    if retained_path.exists():
        retained = read(retained_path)
        residual_study = next(
            study for study in retained["studies"]
            if {"residual_ca_jepa", "residual_numerical"} <= set(study["methods"])
        )
        result["retained_comparators"] = {
            "residual_ca_jepa": residual_study["methods"]["residual_ca_jepa"]["conditions"]["test_clean"]["mae"],
            "residual_numerical": residual_study["methods"]["residual_numerical"]["conditions"]["test_clean"]["mae"],
        }
    json_write(root / "comparison.json", result)

    lines = [
        "# Safe evidence-gated residual matrix",
        "",
        result["claim_boundary"],
        "",
        "Policy choice uses only the exact ensemble score on the three selection movies. Test outcomes below are reported for every frozen policy.",
        "",
        "| Policy | Completed | Selection MAE | Test MAE | Versus constant rate | Mean gate | Mean applied correction |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for policy in POLICIES:
        item = result["policies"][policy]
        lines.append(
            f"| {policy} | {item['completed']}/{item['planned']} | {item['selection_mae']:.6f} | "
            f"{item['test_mae']:.6f} | {item['test_mae']-item['constant_rate_mae']:+.6f} | "
            f"{item['mean_seed_gate']:.6f} | {item['mean_absolute_applied_correction']:.6f} |"
        )
    chosen = result["policies"][selected]
    lines += [
        "",
        f"Selection-only policy choice: **{selected}**. Its test MAE is **{chosen['test_mae']:.6f}**, "
        f"compared with **{chosen['constant_rate_mae']:.6f}** for constant rate.",
        "",
        "A small difference on five reused test movies is not a replicated win or loss. All seed failures, input-corruption outcomes, gate activity, and predictions remain retained.",
    ]
    (root / "REPORT.md").write_text("\n".join(lines) + "\n")
    print(json.dumps({"selected_policy": selected, "test_mae": chosen["test_mae"], "constant_rate": chosen["constant_rate_mae"]}, indent=2))


if __name__ == "__main__":
    main()
