#!/usr/bin/env python3
"""Verify challenge custody, metrics, grouped fitting, and raw-pipeline failures."""
import argparse
import json
from pathlib import Path

import numpy as np

from evaluate_external_future_shape import digest, metric_set, paired_summary, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.output.exists():
        raise FileExistsError(args.output)
    studies = ["baseline_challenge_cache_20261201", "baseline_challenge_20261201",
               "neural_shape_challenge_20261201", "raw_image_bridge_20261201",
               "boundary_forecast_20261201", "boundary_hybrid_20261201"]
    artifacts = 0
    for folder in studies:
        directory = Path("results") / folder
        receipt = json.loads((directory / "receipt.json").read_text())
        for name, expected in receipt["artifacts"].items():
            if digest(directory / name) != expected:
                raise ValueError(f"Changed retained artifact: {directory / name}")
            artifacts += 1
    base = Path("results/baseline_challenge_20261201")
    neural = Path("results/neural_shape_challenge_20261201")
    baseline_summary = json.loads((base / "summary.json").read_text())
    neural_summary = json.loads((neural / "summary.json").read_text())
    with np.load(base / "predictions.npz", allow_pickle=False) as saved:
        data = {key: saved[key].copy() for key in saved.files}
    families = ["compact_convlstm", "compact_temporal_cnn", "numerical_mlp"]
    with np.load(neural / "predictions.npz", allow_pickle=False) as saved:
        for key in ("target", "groups", "domains"):
            if not np.array_equal(saved[key], data[key]):
                raise ValueError("Neural/baseline identity mismatch")
        for name in families:
            ensemble = np.mean([saved[f"{name}_seed{seed}"] for seed in (11, 23, 37)], axis=0)
            if not np.array_equal(ensemble, saved[name]):
                raise ValueError("Seed ensemble mismatch")
            data[name] = saved[name].copy()
    fits = json.loads((base / "fits.json").read_text()) + json.loads((neural / "training.json").read_text())
    for fit in fits:
        train, test = set(fit["training_groups"]), set(fit["test_groups"])
        if train & test or any(g.startswith("SKOV3::") for g in train):
            raise ValueError("Fitting leakage")
        if fit.get("reload_error", fit.get("reload_max_error")) != 0:
            raise ValueError("Reload failure")
    reports = {}
    for domain in sorted(np.unique(data["domains"])):
        selected = data["domains"] == domain
        target, groups = data["target"][selected], data["groups"][selected]
        scores = {}
        for name, values in data.items():
            if name in ("target", "groups", "domains"):
                continue
            score = metric_set(target, values[selected], groups)["shape_mae"]
            reference = (neural_summary if name in families else baseline_summary)["domains"][domain]["metrics"][name]["shape_mae"]
            if not np.isclose(score, reference, rtol=0, atol=1e-12):
                raise ValueError("Recomputed metric mismatch")
            scores[name] = score
        baseline = min((name for name in scores if name != "fixed_boundary_hybrid"), key=lambda name: (scores[name], name))
        candidate = data["fixed_boundary_hybrid"][selected]
        comparator = data[baseline][selected]
        delta = np.array([np.abs(candidate[groups == g] - target[groups == g]).mean() -
                          np.abs(comparator[groups == g] - target[groups == g]).mean() for g in np.unique(groups)])
        reports[domain] = {"ranking": sorted(scores.items(), key=lambda row: row[1]),
                           "strongest_observed_nonhybrid": baseline, "hybrid_minus_strongest": paired_summary(delta),
                           "paired_differences": delta.tolist(), "groups": np.unique(groups).tolist(),
                           "leave_one_unit_out_difference_range": [float(np.min([(delta.sum() - x) / (len(delta) - 1) for x in delta])),
                                                                   float(np.max([(delta.sum() - x) / (len(delta) - 1) for x in delta]))]}
    raw = json.loads(Path("results/raw_image_bridge_20261201/summary.json").read_text())
    for arm in raw["arms"].values():
        if arm["accepted"] + arm["failed"] != 6 or arm["completeness_pass"] != (arm["failed"] == 0):
            raise ValueError("Incorrect raw-image completeness")
    report = {"status": "passed", "bound_artifacts_verified": artifacts, "fit_records_checked": len(fits),
              "methods_recomputed": 29, "domains": reports, "raw_image_completeness": raw["arms"],
              "protected_confirmation": False, "global_strongest_claim_supported": False,
              "scope": "Integrity and descriptive challenge comparison, not independent efficacy"}
    write(args.output, report)
    print(json.dumps({"status": "passed", "artifacts": artifacts, "fits": len(fits), "methods": 29,
                      "strongest_by_domain": {d: r["strongest_observed_nonhybrid"] for d, r in reports.items()}}, indent=2))


if __name__ == "__main__":
    main()
