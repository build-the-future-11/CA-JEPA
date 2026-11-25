#!/usr/bin/env python3
"""Evaluate a fixed, observed-prefix-only adaptation rule on trained CA-JEPA runs.

Example: PYTHONPATH=src .venv/bin/python scripts/run_adaptation.py \
    --run results/engineering_v1
The default windows are 1->2 fit, 2->5 check, then 5->{8,10} evaluation
for the supplied engineering protocol. Both forecast arms see the same prefix.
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

from ca_jepa.adaptation import adapt_prefix, reset_adapters
from ca_jepa.cli import source_digest, trajectory_digest
from ca_jepa.data import load_trajectories, make_batch, select_groups, assert_disjoint_groups
from ca_jepa.model import CAJEPA, ModelConfig
from ca_jepa.preprocessing import Standardizer
from ca_jepa.training import evaluate, json_write, seed_all, summarize_rows


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _prefix_digest(batch):
    digest = hashlib.sha256()
    for key in ("images", "image_mask", "numerical", "numerical_mask", "times", "metadata", "context", "cutoff"):
        values = batch[key].detach().cpu().numpy()
        digest.update(key.encode())
        digest.update(str(values.dtype).encode())
        digest.update(str(values.shape).encode())
        digest.update(values.tobytes())
    return digest.hexdigest()


def run(args):
    started = time.perf_counter()
    root = Path(args.run).resolve()
    protocol_path = root / "protocol.json"
    protocol = json.loads(protocol_path.read_text())
    cfg, splits = protocol["config"], protocol["splits"]
    assert_disjoint_groups(splits)
    source_hash = source_digest()
    if protocol.get("source_sha256") != source_hash:
        raise RuntimeError("Training source differs from current source; preserve run and use matching code")
    dataset = Path(args.dataset).resolve() if args.dataset else root / "dataset"
    trajectories = load_trajectories(dataset)
    dataset_hash = trajectory_digest(trajectories)
    if protocol.get("dataset_content_sha256") != dataset_hash:
        raise RuntimeError("Dataset content hash does not match the trained protocol")
    if set().union(*map(set, splits.values())) != {t.experiment_id for t in trajectories}:
        raise ValueError("Split manifest must cover exactly the supplied independent groups")
    original = float(cfg["cutoff"])
    extended = float(cfg.get("adapted_cutoff", cfg["future_times"][0]))
    fit_cutoff = float(cfg.get("adaptation_fit_cutoff", original / 2))
    suffix = [float(t) for t in cfg["future_times"] if t > extended]
    if not fit_cutoff < original < extended or not suffix:
        raise ValueError("Need fit cutoff < original cutoff < extended cutoff and unseen later outcomes")
    seeds = args.seeds or cfg["seeds"]
    if not set(seeds).issubset(set(cfg["seeds"])) or len(seeds) != len(set(seeds)):
        raise ValueError("Adaptation seeds must be a unique subset of the training protocol seeds")
    output = Path(args.output).resolve() if args.output else root / "adaptation"
    checkpoints = {}
    for seed in seeds:
        directory = root / "ca_jepa" / f"seed_{seed}"
        checkpoint, receipt_path = directory / "checkpoint.pt", directory / "receipt.json"
        receipt = json.loads(receipt_path.read_text())
        digest = _sha(checkpoint)
        if (receipt.get("status") != "completed" or receipt.get("checkpoint_sha256") != digest
                or receipt.get("source_sha256") != source_hash
                or receipt.get("dataset_content_sha256") != dataset_hash):
            raise RuntimeError(f"Seed {seed} checkpoint integrity or provenance mismatch")
        checkpoints[seed] = (checkpoint, digest)
    adaptation_protocol = {
        "evidence_type": cfg["evidence_type"], "training_protocol_sha256": _sha(protocol_path),
        "source_sha256": source_hash, "script_sha256": _sha(__file__),
        "dataset_content_sha256": dataset_hash,
        "checkpoints": {str(s): digest for s, (_, digest) in checkpoints.items()},
        "seeds": seeds, "roles": ["select", "calibration", "test"],
        "fit_window": {"cutoff": fit_cutoff, "targets": [original]},
        "reserved_check_window": {"cutoff": original, "targets": [extended]},
        "evaluation_window": {"cutoff": extended, "targets": suffix},
        "adaptation": {"steps": 5, "learning_rate": 1e-4, "penalty": .01, "relative_cap": .02},
        "selection_policy": "Fixed rule; reserved observed prefix only. No suffix-based tuning.",
        "claim_boundary": "Development adaptation evaluation; no biological confirmation or guaranteed improvement.",
    }
    output.mkdir(parents=True, exist_ok=True)
    destination_protocol = output / "protocol.json"
    if destination_protocol.exists():
        if json.loads(destination_protocol.read_text()) != adaptation_protocol:
            raise RuntimeError("Adaptation protocol changed; preserve prior results and choose another output")
    else:
        # Written before the first evaluation suffix is scored.
        json_write(destination_protocol, adaptation_protocol)
    all_receipts = []
    for seed in seeds:
        destination = output / f"seed_{seed}"
        receipt_path = destination / "receipt.json"
        if receipt_path.exists():
            saved = json.loads(receipt_path.read_text())
            if saved.get("protocol_sha256") != _sha(destination_protocol):
                raise RuntimeError("Existing adaptation seed receipt has a different protocol")
            all_receipts.append(saved)
            continue
        seed_all(seed)
        checkpoint_path, digest = checkpoints[seed]
        checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
        if checkpoint["method"] != "ca_jepa":
            raise ValueError("Adaptation runner expects CA-JEPA checkpoints")
        model = CAJEPA(ModelConfig(**checkpoint["model_config"]))
        model.load_state_dict(checkpoint["model_state"])
        scaler = Standardizer(**checkpoint["preprocessing"])
        seed_start = time.perf_counter()
        seed_receipt = {"seed": seed, "checkpoint_sha256": digest,
                        "protocol_sha256": _sha(destination_protocol), "roles": {}}
        for role in ("select", "calibration", "test"):
            rows = {"frozen": [], "adapted": []}
            audits = []
            for group in splits[role]:
                members = select_groups(trajectories, [group])
                fit = scaler.transform(make_batch(members, fit_cutoff, [original]))
                check = scaler.transform(make_batch(members, original, [extended]))
                forecast = scaler.transform(make_batch(members, extended, suffix))
                prefix_hash = _prefix_digest(forecast)
                reset_adapters(model)
                frozen_rows, frozen_diagnostics, _ = evaluate(model, forecast)
                adaptation = adapt_prefix(model, [fit], check, current_cutoff=extended,
                                          **adaptation_protocol["adaptation"])
                adapted_rows, adapted_diagnostics, _ = evaluate(model, forecast)
                if prefix_hash != _prefix_digest(forecast):
                    raise RuntimeError("Evaluation prefix changed between the frozen and adapted arms")
                frozen_score, adapted_score = summarize_rows(frozen_rows), summarize_rows(adapted_rows)
                delta = (adapted_score["all_case_mae"] - frozen_score["all_case_mae"]
                         if frozen_score["all_case_mae"] is not None and adapted_score["all_case_mae"] is not None else None)
                audits.append({"group": group, "seed": seed, "role": role, **adaptation,
                               "identical_evaluation_prefix_sha256": prefix_hash,
                               "frozen": frozen_score, "adapted": adapted_score,
                               "mae_difference_adapted_minus_frozen": delta,
                               "negative_transfer": delta > 0 if delta is not None else None,
                               "frozen_diagnostics": frozen_diagnostics,
                               "adapted_diagnostics": adapted_diagnostics})
                for arm, arm_rows in (("frozen", frozen_rows), ("adapted", adapted_rows)):
                    rows[arm].extend({**r, "arm": arm, "seed": seed, "role": role} for r in arm_rows)
                reset_adapters(model)
                for name, value in model.state_dict().items():
                    if not torch.equal(value, checkpoint["model_state"][name]):
                        raise RuntimeError(f"Global state changed during adaptation: {name}")
            for arm in rows:
                json_write(destination / f"predictions_{role}_{arm}.json", rows[arm])
            json_write(destination / f"audit_{role}.json", audits)
            valid_delta = [a["mae_difference_adapted_minus_frozen"] for a in audits
                           if a["mae_difference_adapted_minus_frozen"] is not None]
            seed_receipt["roles"][role] = {
                "frozen": summarize_rows(rows["frozen"]), "adapted": summarize_rows(rows["adapted"]),
                "groups": len(audits), "accepted": sum(a["accepted"] for a in audits),
                "skipped": sum(a["skipped"] for a in audits),
                "acceptance_fraction": sum(a["accepted"] for a in audits) / len(audits) if audits else None,
                "negative_transfer_groups": sum(d > 0 for d in valid_delta),
                "negative_transfer_denominator": len(valid_delta),
                "negative_transfer_fraction": float(np.mean(np.asarray(valid_delta) > 0)) if valid_delta else None,
                "mean_paired_mae_difference": float(np.mean(valid_delta)) if valid_delta else None,
                "max_relative_correction": max((a.get("max_relative_correction", 0) for a in audits), default=0),
            }
        seed_receipt.update(status="completed", elapsed_seconds=time.perf_counter() - seed_start)
        json_write(receipt_path, seed_receipt)
        all_receipts.append(seed_receipt)
        print(f"DONE adaptation seed={seed} test_delta={seed_receipt['roles']['test']['mean_paired_mae_difference']}", flush=True)
    summary = {"evidence_type": cfg["evidence_type"], "completed_seeds": len(all_receipts),
               "seeds": seeds, "protocol_sha256": _sha(destination_protocol), "roles": {}}
    for role in ("select", "calibration", "test"):
        rs = [r["roles"][role] for r in all_receipts]
        deltas = [r["mean_paired_mae_difference"] for r in rs if r["mean_paired_mae_difference"] is not None]
        frozen_maes = [r["frozen"]["all_case_mae"] for r in rs if r["frozen"]["all_case_mae"] is not None]
        adapted_maes = [r["adapted"]["all_case_mae"] for r in rs if r["adapted"]["all_case_mae"] is not None]
        summary["roles"][role] = {
            "mean_seed_mae_difference": float(np.mean(deltas)) if deltas else None,
            "seed_sd_mae_difference": float(np.std(deltas, ddof=1)) if len(deltas) > 1 else None,
            "mean_seed_frozen_mae": float(np.mean(frozen_maes)) if len(frozen_maes) == len(rs) else None,
            "mean_seed_adapted_mae": float(np.mean(adapted_maes)) if len(adapted_maes) == len(rs) else None,
            "accepted_group_seed_pairs": sum(r["accepted"] for r in rs),
            "group_seed_pairs": sum(r["groups"] for r in rs),
            "negative_transfer_group_seed_pairs": sum(r["negative_transfer_groups"] for r in rs),
            "negative_transfer_denominator": sum(r["negative_transfer_denominator"] for r in rs),
            "independent_groups": len(splits[role]),
            "note": "Seed repetitions do not increase the number of independent experiments.",
        }
    summary["elapsed_seconds"] = time.perf_counter() - started
    json_write(output / "summary.json", summary)
    print(json.dumps(summary, indent=2), flush=True)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, help="Completed suite directory containing protocol.json")
    parser.add_argument("--dataset", help="Verified trajectory directory; defaults to RUN/dataset")
    parser.add_argument("--output", help="New receipt directory; defaults to RUN/adaptation")
    parser.add_argument("--seeds", type=int, nargs="+", help="Subset of the protocol's trained seeds")
    args = parser.parse_args()
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
