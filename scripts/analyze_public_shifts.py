#!/usr/bin/env python3
"""Audit completed public shifts and score each registered horizon separately.

This is postprocessing of frozen predictions, not a model-selection procedure.
Seed-average absolute errors and ensemble-mean predictions are different objects;
this report uses the former. Empty reference-label sets remain NOT_EVALUATED.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np

from ca_jepa.cli import source_digest, trajectory_digest
from ca_jepa.data import load_trajectories
from ca_jepa.metrics import paired_cluster_bootstrap, regression_metrics


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def score_rows(rows, horizon):
    selected = [row for row in rows if row["target_time"] == horizon]
    eligible = [row for row in selected if row["eligible"]]
    good = [row for row in eligible if not row["failure"] and row["prediction"] is not None
            and np.isfinite(row["prediction"])]
    errors = {}
    for row in good:
        errors.setdefault(row["group"], []).append(abs(row["prediction"] - row["target"]))
    groups = {group: float(np.mean(values)) for group, values in errors.items()}
    return {"status": "evaluated" if eligible else "NOT_EVALUATED",
            "registered_rows": len(selected), "eligible_labels": len(eligible),
            "failed_labels": len(eligible) - len(good), "group_mae": groups,
            "mae": float(np.mean(list(groups.values()))) if groups else None,
            "all_case_mae": float(np.mean(list(groups.values())))
            if groups and len(good) == len(eligible) else None}


def summarize_seeds(scores):
    keys = set(scores[0]["group_mae"])
    if any(set(score["group_mae"]) != keys for score in scores):
        raise ValueError("Seed-dependent scored group sets must not be silently intersected")
    groups = {group: float(np.mean([score["group_mae"][group] for score in scores]))
              for group in sorted(keys)}
    seed_maes = [score["mae"] for score in scores if score["mae"] is not None]
    return {"status": "evaluated" if groups else "NOT_EVALUATED", "seeds": len(scores),
            "eligible_labels_per_seed": [score["eligible_labels"] for score in scores],
            "failed_labels_per_seed": [score["failed_labels"] for score in scores],
            "mean_seed_mae": float(np.mean(seed_maes)) if seed_maes else None,
            "seed_sd": float(np.std(seed_maes, ddof=1)) if len(seed_maes) > 1 else None,
            "group_mae_averaged_over_seeds": groups}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="results/public_shifts")
    parser.add_argument("--protocol", default="protocols/public_index_final/audit.json")
    parser.add_argument("--dataset", default="data/public/processed_index")
    args = parser.parse_args()
    root = Path(args.root)
    protocol = json.loads(Path(args.protocol).read_text())
    source = source_digest()
    data = trajectory_digest(load_trajectories(args.dataset))
    if sha256(Path(args.dataset)/"manifest.json") != protocol["dataset_manifest_sha256"]:
        raise ValueError("Dataset manifest changed after protocol freeze")
    horizons = [24., 36.]
    report = {"evidence_type": "public_acquisition_index_development",
              "primary_horizon": 24., "secondary_horizon": 36.,
              "source_sha256": source, "dataset_content_sha256": data,
              "analysis_kind": "descriptive; no confirmatory independent-batch claim",
              "seed_aggregation": "mean absolute error across five seeds per movie",
              "validated_seed_receipts": 0, "folds": [], "pooled_by_axis": {}}
    pooled = {}
    for fold in protocol["folds"]:
        folder = root/fold["name"]
        frozen = json.loads((folder/"protocol.json").read_text())
        if frozen["source_sha256"] != source or frozen["dataset_content_sha256"] != data:
            raise ValueError("Fold source/data digest changed")
        if frozen["splits"] != fold["splits"]:
            raise ValueError("Fold assignments differ from registered protocol")
        snapshot = hashlib.sha256()
        for path in sorted((folder/"source_snapshot"/"ca_jepa").glob("*.py")):
            snapshot.update(path.name.encode())
            snapshot.update(path.read_bytes())
        if snapshot.hexdigest() != source:
            raise ValueError("Fold source snapshot differs")
        result = {"name": fold["name"], "axis": fold["axis"], "held_out": fold["held_out"],
                  "test_videos": len(fold["splits"]["test"]), "horizons": {}}
        predictions = {}
        for method in ("ca_jepa", "fixed_jepa"):
            predictions[method] = []
            for seed in frozen["config"]["seeds"]:
                run = folder/method/f"seed_{seed}"
                receipt = json.loads((run/"receipt.json").read_text())
                if (receipt["status"] != "completed" or receipt["source_sha256"] != source
                    or receipt["dataset_content_sha256"] != data
                    or receipt["protocol_sha256"] != sha256(folder/"protocol.json")
                    or receipt["checkpoint_sha256"] != sha256(run/"checkpoint.pt")
                    or (run/"failure.json").exists()):
                    raise ValueError(f"Invalid or conflicting run receipt: {run}")
                predictions[method].append(json.loads((run/"predictions_test_clean.json").read_text()))
                report["validated_seed_receipts"] += 1
        for column, horizon in enumerate(horizons):
            by_method = {method: summarize_seeds([score_rows(rows, horizon) for rows in runs])
                         for method, runs in predictions.items()}
            for method in ("persistence", "constant_rate", "gaussian_process"):
                with np.load(folder/f"{method}_predictions.npz", allow_pickle=False) as arrays:
                    metric = regression_metrics(arrays["prediction"][:, column:column+1],
                                                arrays["target"][:, column:column+1],
                                                arrays["mask"][:, column:column+1],
                                                arrays["groups"].tolist())
                by_method[method] = {"status": "evaluated" if metric["n_groups"] else "NOT_EVALUATED",
                                     "seeds": 1, "eligible_labels_per_seed": [metric["eligible_labels"]],
                                     "failed_labels_per_seed": [metric["failed_labels"]],
                                     "mean_seed_mae": metric["mae"], "seed_sd": None,
                                     "group_mae_averaged_over_seeds": metric["group_mae"]}
            a = by_method["ca_jepa"]["group_mae_averaged_over_seeds"]
            b = by_method["fixed_jepa"]["group_mae_averaged_over_seeds"]
            contrast = paired_cluster_bootstrap(a, b) if a and b else {"status": "NOT_EVALUATED"}
            result["horizons"][str(horizon)] = {"methods": by_method, "ca_minus_fixed": contrast}
            for method, summary in by_method.items():
                key = (fold["axis"], horizon, method)
                destination = pooled.setdefault(key, {})
                groups = summary["group_mae_averaged_over_seeds"]
                if destination.keys() & groups.keys():
                    raise ValueError("Movie appears twice on a pooled holdout axis")
                destination.update(groups)
        report["folds"].append(result)
    for axis in sorted({fold["axis"] for fold in protocol["folds"]}):
        report["pooled_by_axis"][axis] = {}
        for horizon in horizons:
            methods = {method: {"mae": float(np.mean(list(groups.values()))) if groups else None,
                                "eligible_videos": len(groups), "group_mae": groups}
                       for (item_axis, item_horizon, method), groups in pooled.items()
                       if item_axis == axis and item_horizon == horizon}
            a = methods["ca_jepa"]["group_mae"]
            b = methods["fixed_jepa"]["group_mae"]
            report["pooled_by_axis"][axis][str(horizon)] = {
                "methods": methods, "ca_minus_fixed": paired_cluster_bootstrap(a, b),
                "interval_caveat": "Movie-level descriptive bootstrap; biological independence unverified."}
    (root/"horizon_analysis.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
    print(json.dumps({"validated_seed_receipts": report["validated_seed_receipts"],
                      "folds": len(report["folds"]), "source_sha256": source}))


if __name__ == "__main__":
    main()
