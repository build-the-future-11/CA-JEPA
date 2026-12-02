#!/usr/bin/env python3
"""Prepare shared tensors and fixed folds, without claiming official-model execution."""
import argparse
import importlib.util
import json
import shutil
from pathlib import Path

import numpy as np

from ca_jepa.bound_hybrid import digest
from ca_jepa.video_benchmark_adapter import encode_prefix, validate_folds
from run_baseline_challenge import group_folds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    cache = Path("results/baseline_challenge_cache_20261201")
    receipt = json.loads((cache / "receipt.json").read_text())
    for name in ("cache.npz", "cases.json"):
        if digest(cache / name) != receipt["artifacts"][name]:
            raise ValueError("Changed development cache or case identity")
    with np.load(cache / "cache.npz", allow_pickle=False) as data:
        inputs = encode_prefix(*(data[key] for key in ("masks", "areas", "times", "future")))
        groups, domains = data["groups"], data["domains"]
        source = np.flatnonzero(domains != "SKOV3")
        transfer = np.flatnonzero(domains == "SKOV3")
        folds = group_folds(source, groups, domains, 5) + [transfer]
        records = []
        for i, test in enumerate(folds):
            train = source[~np.isin(source, test)]
            if set(groups[train]) & set(groups[test]) or np.any(domains[train] == "SKOV3"):
                raise ValueError("Invalid source/transfer separation")
            records.append({"fold": i, "train": train.tolist(), "test": test.tolist(),
                            "training_groups": sorted(set(groups[train])), "test_groups": sorted(set(groups[test]))})
        validate_folds(json.loads((cache / "cases.json").read_text()), records)
        np.savez_compressed(args.output / "prefix_tensors.npz", inputs=inputs, groups=groups, domains=domains)
        # Outcomes remain separate from the inference adapter. All are already exposed development data.
        np.save(args.output / "development_targets.npy", data["target"], allow_pickle=False)
    (args.output / "folds.json").write_text(json.dumps(records, indent=2) + "\n")
    dependencies = {name: importlib.util.find_spec(name) is not None for name in
                    ("torch", "timm", "einops", "pytorch_lightning", "fvcore")}
    plan = {
        "status": "adapter_and_folds_prepared_official_training_unexecuted",
        "cases": len(inputs), "input_shape": list(inputs.shape), "source_cases": len(source),
        "transfer_cases": len(transfer), "official_fits_executed": 0,
        "seeds": [11, 23, 37], "final_fits_planned": 36, "epochs_per_fit": 120,
        "learning_rate": .001, "optimizer": "AdamW", "weight_decay": .0001,
        "batch_size": 16, "hyperparameter_search_trials": 0,
        "loss": "Acquisition-balanced, equal-domain MSE on pooled last output occupancy channel",
        "selection": "Fixed settings, retain all seeds; source-only family comparison; no target tuning",
        "adaptation": "Official widths/depths, 2 observed frames, 4 shared input channels; not original video-task replication",
        "artifact_policy": "Retain every final checkpoint, losses, nonzero-gradient check, failure, and prediction replay",
        "dependencies_present": dependencies, "project_free_bytes": shutil.disk_usage(args.output).free,
        "resource_admission": "NOT_ADMITTED: official dependencies absent; peak memory, runtime and complete retained-checkpoint storage unqualified",
        "protected_confirmation": False,
        "cache_sha256": digest(cache / "cache.npz"),
        "adapter_sha256": digest(Path("src/ca_jepa/video_benchmark_adapter.py")),
        "runner_sha256": digest(Path(__file__)),
        "artifacts": {name: digest(args.output / name) for name in
                      ("prefix_tensors.npz", "development_targets.npy", "folds.json")},
    }
    (args.output / "preparation.json").write_text(json.dumps(plan, indent=2) + "\n")
    print(json.dumps({key: plan[key] for key in ("status", "cases", "input_shape", "official_fits_executed",
                                                "dependencies_present", "project_free_bytes")}))


if __name__ == "__main__":
    main()
