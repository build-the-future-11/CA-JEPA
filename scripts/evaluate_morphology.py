#!/usr/bin/env python3
"""Evaluate retained count/event heads without training or checkpoint selection.

Use the suite's immutable source snapshot, for example:
PYTHONPATH=results/engineering_v1/source_snapshot .venv/bin/python \
    scripts/evaluate_morphology.py --suite results/engineering_v1
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np
import torch

from ca_jepa.cli import source_digest, trajectory_digest
from ca_jepa.data import load_trajectories, make_batch, select_groups
from ca_jepa.metrics import hierarchical_group_means, regression_metrics
from ca_jepa.model import CAJEPA, ModelConfig
from ca_jepa.preprocessing import Standardizer
from ca_jepa.training import json_write, seed_all


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(args):
    started = time.perf_counter()
    root = Path(args.suite).resolve()
    protocol = json.loads((root / "protocol.json").read_text())
    cfg, splits = protocol["config"], protocol["splits"]
    source_hash = source_digest()
    if source_hash != protocol["source_sha256"]:
        raise RuntimeError("Use PYTHONPATH pointing to the suite's matching source_snapshot")
    dataset = Path(args.dataset).resolve() if args.dataset else root / "dataset"
    trajectories = load_trajectories(dataset, verify=True)
    data_hash = trajectory_digest(trajectories)
    if data_hash != protocol["dataset_content_sha256"]:
        raise RuntimeError("Evaluation dataset differs from the frozen suite protocol")
    raw = make_batch(select_groups(trajectories, splits["test"]), cfg["cutoff"], cfg["future_times"])
    output = Path(args.output).resolve() if args.output else root / "morphology"
    if (output / "summary.json").exists():
        raise FileExistsError("Morphology evaluation exists; use a new output directory")
    count_mask = raw["count_mask"].cpu().numpy().astype(bool)
    counts = raw["count"].cpu().numpy()
    observed = counts[count_mask]
    if not np.isfinite(observed).all() or np.any(observed < 0):
        raise ValueError("Observed count labels must be finite and nonnegative")
    provenance = {
        "evidence_type": cfg["evidence_type"], "protocol_sha256": sha(root / "protocol.json"),
        "source_sha256": source_hash, "script_sha256": sha(__file__),
        "dataset_content_sha256": data_hash, "role": "test", "cutoff": cfg["cutoff"],
        "future_times": cfg["future_times"], "independent_groups": len(set(raw["group_ids"])),
        "eligible_count_labels": int(count_mask.sum()), "missing_count_labels": int((~count_mask).sum()),
        "count_estimator": "max(expm1(predicted log1p count),0), a point estimate; not a predictive mean",
        "presence_estimator": "sigmoid(presence_logit), scored against observed count>0",
        "checkpoint_selection": "Retained primary-outcome-selected checkpoint; no morphology-driven selection or refitting",
    }
    if not len(observed):
        summary = {**provenance, "status": "unavailable", "reason": "No eligible count/event annotations in the test resource",
                   "methods": {}, "event_discrimination_status": "unavailable_without_count_annotations",
                   "completed_evaluations": 0, "elapsed_seconds": time.perf_counter() - started}
        json_write(output / "summary.json", summary)
        print(json.dumps(summary, indent=2))
        return 0
    classes = sorted(set((observed > 0).astype(int).tolist()))
    provenance.update(count_min=float(observed.min()), count_max=float(observed.max()),
                      count_mean=float(observed.mean()), event_classes_present=classes,
                      event_discrimination_status="untested_single_class" if len(classes) < 2 else "not_estimated_by_this_report",
                      event_limitation="All eligible counts are positive; discrimination and zero-cell performance are untested."
                      if classes == [1] else "Brier scoring alone does not establish event discrimination or calibration.")
    methods = args.methods or ["ca_jepa", "fixed_jepa"]
    if not set(methods).issubset({"ca_jepa", "fixed_jepa"}):
        raise ValueError("This report compares the retained CA-JEPA and fixed-JEPA heads")
    seeds = cfg["seeds"]
    summaries, all_rows = {}, []
    for method in methods:
        seed_summaries = []
        for seed in seeds:
            directory = root / method / f"seed_{seed}"
            receipt = json.loads((directory / "receipt.json").read_text())
            checkpoint_path = directory / "checkpoint.pt"
            checkpoint_hash = sha(checkpoint_path)
            if (receipt.get("status") != "completed" or receipt.get("checkpoint_sha256") != checkpoint_hash
                    or receipt.get("source_sha256") != source_hash or receipt.get("dataset_content_sha256") != data_hash):
                raise RuntimeError(f"Invalid retained checkpoint provenance: {method} seed {seed}")
            seed_all(seed)
            checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
            if checkpoint["method"] != method or checkpoint["seed"] != seed:
                raise RuntimeError("Checkpoint identity differs from its directory/receipt")
            model = CAJEPA(ModelConfig(**checkpoint["model_config"]))
            model.load_state_dict(checkpoint["model_state"])
            model.eval()
            batch = Standardizer(**checkpoint["preprocessing"]).transform(raw)
            with torch.no_grad():
                forecast = model(batch)
            log_count = forecast["count_log"].cpu().numpy()
            presence = forecast["presence_logit"].sigmoid().cpu().numpy()
            available = forecast["available"][:, 0, None].cpu().numpy()
            with np.errstate(over="ignore", invalid="ignore"):
                count_prediction = np.maximum(np.expm1(log_count), 0.)
            count_prediction = np.where(available, count_prediction, np.nan)
            presence = np.where(available, presence, np.nan)
            count_failure = ~np.isfinite(count_prediction)
            event_failure = ~np.isfinite(presence)
            count_metrics = regression_metrics(count_prediction, counts, count_mask, raw["group_ids"],
                                               raw["specimen_ids"], raw["field_ids"])
            count_metrics["all_case_mae"] = count_metrics["mae"] if count_metrics["failed_labels"] == 0 else None
            event_valid = count_mask & ~event_failure
            brier_values = np.where(event_valid, (presence - (counts > 0)) ** 2, 0.)
            group_brier = hierarchical_group_means(brier_values, event_valid, raw["group_ids"],
                                                   raw["specimen_ids"], raw["field_ids"])
            event_failures = int((count_mask & event_failure).sum())
            brier = float(np.mean(list(group_brier.values()))) if group_brier else None
            seed_summary = {"method": method, "seed": seed, "checkpoint_sha256": checkpoint_hash,
                            "count": count_metrics, "event_brier": brier, "group_event_brier": group_brier,
                            "all_case_event_brier": brier if not event_failures else None,
                            "event_eligible_labels": int(count_mask.sum()), "event_failed_labels": event_failures}
            seed_summaries.append(seed_summary)
            rows = []
            for i, group in enumerate(raw["group_ids"]):
                for h, future_time in enumerate(raw["future_times"][i].tolist()):
                    row = {"method": method, "seed": seed, "group": group,
                           "specimen": raw["specimen_ids"][i], "field": raw["field_ids"][i],
                           "cutoff": float(raw["cutoff"][i]), "target_time": future_time,
                           "eligible": bool(count_mask[i, h]), "count_failed": bool(count_failure[i, h]),
                           "event_failed": bool(event_failure[i, h]),
                           "count_target": float(counts[i, h]) if count_mask[i, h] else None,
                           "presence_target": int(counts[i, h] > 0) if count_mask[i, h] else None,
                           "count_log_prediction": float(log_count[i, h]) if np.isfinite(log_count[i, h]) else None,
                           "count_point_prediction": float(count_prediction[i, h]) if not count_failure[i, h] else None,
                           "presence_probability": float(presence[i, h]) if not event_failure[i, h] else None}
                    rows.append(row)
            all_rows.extend(rows)
            json_write(output / method / f"seed_{seed}_predictions.json", rows)
            json_write(output / method / f"seed_{seed}_metrics.json", seed_summary)
        maes = [r["count"]["all_case_mae"] for r in seed_summaries]
        briers = [r["all_case_event_brier"] for r in seed_summaries]
        summaries[method] = {"seeds": len(seed_summaries), "independent_groups": provenance["independent_groups"],
                             "mean_seed_count_mae": float(np.mean(maes)) if all(x is not None for x in maes) else None,
                             "seed_sd_count_mae": float(np.std(maes, ddof=1)) if len(maes) > 1 and all(x is not None for x in maes) else None,
                             "mean_seed_event_brier": float(np.mean(briers)) if all(x is not None for x in briers) else None,
                             "seed_sd_event_brier": float(np.std(briers, ddof=1)) if len(briers) > 1 and all(x is not None for x in briers) else None,
                             "seed_metrics": seed_summaries}
    summary = {**provenance, "status": "completed", "completed_evaluations": len(methods) * len(seeds),
               "methods": summaries, "elapsed_seconds": time.perf_counter() - started,
               "claim_boundary": "Secondary descriptive head evaluation; no new training or biological validation."}
    json_write(output / "predictions.json", all_rows)
    json_write(output / "summary.json", summary)
    print(json.dumps({key: value for key, value in summary.items() if key != "methods"}, indent=2))
    for method, metrics in summaries.items():
        print(json.dumps({"method": method, **{k: v for k, v in metrics.items() if k != "seed_metrics"}}, indent=2))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", required=True)
    parser.add_argument("--dataset")
    parser.add_argument("--output")
    parser.add_argument("--methods", nargs="+", choices=("ca_jepa", "fixed_jepa"))
    return run(parser.parse_args())


if __name__ == "__main__":
    sys.exit(main())
