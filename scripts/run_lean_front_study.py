#!/usr/bin/env python3
"""Source-selected compact forecasting with exact optimization verification."""
import argparse
import importlib.util
import json
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ca_jepa.boundary_forecast import METHODS, coarse_occupancy, forecast_boundary
from ca_jepa.lean_front import LeanFront, select_front
from ca_jepa.metrics import paired_cluster_bootstrap
from ca_jepa.shape_audit_metrics import paired_harm, shape_diagnostics
from evaluate_external_future_shape import digest, write
from run_baseline_challenge import group_folds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    cache = Path("results/baseline_challenge_cache_20261201")
    receipt = json.loads((cache / "receipt.json").read_text())
    for name, expected in receipt["artifacts"].items():
        if digest(cache / name) != expected:
            raise ValueError("Changed prefix cache")
    configurations = [(d, w) for d in (.5, .8, .95, 1.) for w in (0., .5, 1.)]
    sources = [Path(__file__), Path("src/ca_jepa/lean_front.py"), Path("src/ca_jepa/boundary_forecast.py"),
               Path("src/ca_jepa/shape_audit_metrics.py")]
    write(args.output / "protocol.json", {"created_utc": datetime.now(timezone.utc).isoformat(),
        "configurations": configurations, "scope": "Post-exposure development, no confirmation",
        "selection": "Choose on source training acquisitions in five outer folds; all-source choice transferred to SKOV3",
        "primary": "source-selected LeanFront versus fixed linear erosion; historical numerical secondary",
        "ablations": ["remove geometry with same selected damping", "remove damping with same selected geometry",
                      "uniform full-image control at identical mass", "spatial shift at identical mass"],
        "domain_sensitivity": "Fit choice on GigaDB only for HUVEC; HUVEC only for GigaDB; neither is pristine",
        "source_hashes": {str(p): digest(p) for p in sources}, "cache_receipt_sha256": digest(cache / "receipt.json")})
    with np.load(cache / "cache.npz", allow_pickle=False) as archive:
        data = {k: archive[k].copy() for k in archive.files}
    target, groups, domains = [data[k] for k in ("target", "groups", "domains")]
    inputs = [[data[k][i] for k in ("masks", "areas", "times", "future")] for i in range(len(target))]
    candidates = np.stack([np.stack([coarse_occupancy(LeanFront(*c).predict(*x)) for x in inputs]) for c in configurations])
    predictions = {"frozen_numerical": data["numerical"], "linear_erosion": candidates[configurations.index((1., 1.))]}
    for key in ("lean_front", "no_geometry", "no_damping", "leave_source_domain_out"):
        predictions[key] = np.full_like(target, np.nan)
    source = np.flatnonzero(domains != "SKOV3")
    transfer = np.flatnonzero(domains == "SKOV3")
    folds, selection = group_folds(source, groups, domains, 5), []
    for test in folds + [transfer]:
        train = source[~np.isin(source, test)]
        if set(groups[test]) & set(groups[train]):
            raise ValueError("Leaked acquisition")
        chosen, scores = select_front(candidates[:, train], target[train], groups[train], domains[train], configurations)
        damping, geometry = configurations[chosen]
        predictions["lean_front"][test] = candidates[chosen, test]
        predictions["no_geometry"][test] = candidates[configurations.index((damping, 0.)), test]
        predictions["no_damping"][test] = candidates[configurations.index((1., geometry)), test]
        selection.append({"training_groups": sorted(set(groups[train])), "test_groups": sorted(set(groups[test])),
                          "configuration": configurations[chosen], "scores": scores})
    write(args.output / "selection.json", selection)
    for domain in ("GigaDB", "HUVEC", "SKOV3"):
        train = np.flatnonzero((domains != domain) & (domains != "SKOV3"))
        test = np.flatnonzero(domains == domain)
        chosen, _ = select_front(candidates[:, train], target[train], groups[train], domains[train], configurations)
        predictions["leave_source_domain_out"][test] = candidates[chosen, test]
    predictions["uniform_mass_control"] = np.broadcast_to(predictions["lean_front"].mean((1, 2), keepdims=True), target.shape).copy()
    predictions["shifted_shape_control"] = np.roll(predictions["lean_front"], 4, axis=2)
    reports = {}
    for domain in sorted(set(domains)):
        use = domains == domain
        report = {"metrics": {m: shape_diagnostics(p[use], target[use], groups[use]) for m, p in predictions.items()}, "contrasts": {}}
        for baseline in predictions:
            if baseline == "lean_front":
                continue
            contrast = paired_harm(predictions["lean_front"][use], predictions[baseline][use], target[use], groups[use])
            diff = contrast["paired_group_differences"]
            contrast["bootstrap"] = paired_cluster_bootstrap(diff, {g: 0. for g in diff}, n_resamples=20000, seed=20261203)
            report["contrasts"][baseline] = contrast
        reports[domain] = report
    # Validate optimized code against preserved historical source, not a rewrite.
    legacy_path = Path("results/boundary_forecast_20261201/boundary_forecast.py")
    spec = importlib.util.spec_from_file_location("legacy_boundary", legacy_path)
    legacy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(legacy)
    maximum = 0.
    for method in METHODS:
        for x in inputs:
            maximum = max(maximum, float(np.max(np.abs(forecast_boundary(*x, method) - legacy.forecast_boundary(*x, method)))))
    if maximum:
        raise ValueError("Historical forecast changed")
    # Alternate order to reduce warm-up/order bias; actual paths, all 68 cases.
    timings = {"legacy": [], "optimized": []}
    for repeat in range(3):
        for label in (("legacy", "optimized") if repeat % 2 == 0 else ("optimized", "legacy")):
            function = legacy.forecast_boundary if label == "legacy" else forecast_boundary
            start = time.perf_counter()
            for x in inputs:
                function(*x, "erosion_linear")
            timings[label].append(time.perf_counter() - start)
    timing = {"seconds_per_68_case_pass": timings, "median_speedup": float(np.median(timings["legacy"]) / np.median(timings["optimized"])),
              "legacy_source_sha256": digest(legacy_path), "forecast_arrays_checked": len(inputs) * len(METHODS),
              "maximum_absolute_change": maximum, "scope": "Same host, concurrent workload; not production throughput"}
    np.savez_compressed(args.output / "predictions.npz", target=target, groups=groups, domains=domains,
                        configuration_predictions=candidates, **predictions)
    summary = {"status": "completed_exposed_lean_front_study", "configurations": configurations,
               "source_selected_transfer_configuration": selection[-1]["configuration"], "cases": len(target),
               "groups": len(set(groups)), "domains": reports, "optimization": timing, "protected_confirmation": False}
    write(args.output / "summary.json", summary)
    for p in sources:
        shutil.copy2(p, args.output / p.name)
    write(args.output / "receipt.json", {"artifacts": {p.name: digest(p) for p in sorted(args.output.iterdir()) if p.is_file()}})
    print(json.dumps({"selected": selection[-1]["configuration"], "optimization": timing,
                      "mae": {d: {m: r["conditional_shape_mae"] for m, r in report["metrics"].items()} for d, report in reports.items()}}, indent=2))


if __name__ == "__main__":
    main()
