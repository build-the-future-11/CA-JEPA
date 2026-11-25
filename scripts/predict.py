#!/usr/bin/env python3
"""Issue auditable forecasts from a trusted, weights-only local checkpoint.

Forecast cutoffs/times use the dataset's coordinate system, named by --clock-unit. Future
labels may be absent: ``eligible=false`` is distinct from a failed prediction.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

import torch

from ca_jepa.adaptation import adapt_prefix, reset_adapters
from ca_jepa.cli import source_digest
from ca_jepa.data import load_trajectories, make_batch, select_groups
from ca_jepa.model import CAJEPA, ModelConfig
from ca_jepa.preprocessing import Standardizer
from ca_jepa.training import evaluate, json_write, seed_all
from ca_jepa.vision_baselines import ConvLSTMForecaster


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(args):
    checkpoint_path = Path(args.checkpoint).resolve()
    output = Path(args.output).resolve()
    metadata_path = output.with_name(output.stem + "_metadata.json")
    frozen_path = output.with_name(output.stem + "_frozen.json")
    for path in (output, metadata_path, frozen_path) if args.adapt else (output, metadata_path):
        if path.exists():
            raise FileExistsError(f"Issued predictions are immutable; choose a new output: {path}")
    checkpoint_hash = sha256(checkpoint_path)
    receipt_path = checkpoint_path.parent / "receipt.json"
    receipt = json.loads(receipt_path.read_text()) if receipt_path.exists() else {}
    if receipt and receipt.get("checkpoint_sha256") != checkpoint_hash:
        raise RuntimeError("Checkpoint bytes differ from the training receipt")
    current_source = source_digest()
    if receipt.get("source_sha256") and receipt["source_sha256"] != current_source:
        raise RuntimeError("Current implementation differs from the checkpoint's training source")
    # Never fall back to arbitrary pickle execution for an unsupported checkpoint.
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
    seed_all(int(checkpoint["seed"]))
    config = ModelConfig(**checkpoint["model_config"])
    if checkpoint["method"] == "convlstm":
        model = ConvLSTMForecaster(config.metadata_dim, hurdle=config.hurdle)
        model.config = config
        if args.adapt:
            raise ValueError("The ConvLSTM comparator has no CA-JEPA dynamics adapters")
    else:
        model = CAJEPA(config)
    model.load_state_dict(checkpoint["model_state"])
    model.eval()
    scaler = Standardizer(**checkpoint["preprocessing"])
    trajectories = load_trajectories(args.dataset, verify=True)
    all_groups = sorted({tr.experiment_id for tr in trajectories})
    groups = args.groups or all_groups
    if not set(groups).issubset(set(all_groups)) or len(groups) != len(set(groups)):
        raise ValueError("Requested group list must be unique and present in the verified dataset")
    if args.adapt:
        check_cutoff = args.check_cutoff
        if check_cutoff is None:
            check_cutoff = receipt.get("configuration", {}).get("cutoff")
        if check_cutoff is None:
            raise ValueError("Adaptation needs --check-cutoff, or a training receipt declaring the original cutoff")
        fit_cutoff = args.fit_cutoff if args.fit_cutoff is not None else float(check_cutoff) / 2
        if not fit_cutoff < check_cutoff < args.cutoff:
            raise ValueError("Adaptation requires fit cutoff < check cutoff < forecast cutoff")
    def batch_for(members, cutoff, times):
        batch = scaler.transform(make_batch(members, cutoff, times))
        if checkpoint["method"] == "no_descriptor":
            batch["metadata"].zero_()
        return batch
    predictions, frozen_predictions, audits, diagnostics = [], [], [], []
    for group in groups:
        members = select_groups(trajectories, [group])
        batch = batch_for(members, args.cutoff, args.future_times)
        if isinstance(model, CAJEPA):
            reset_adapters(model)
        if args.adapt:
            frozen, _, _ = evaluate(model, batch)
            frozen_predictions.extend(frozen)
            fit = batch_for(members, fit_cutoff, [check_cutoff])
            check = batch_for(members, check_cutoff, [args.cutoff])
            audits.append({"group": group, **adapt_prefix(model, [fit], check, current_cutoff=args.cutoff)})
        rows, diagnostic, _ = evaluate(model, batch)
        predictions.extend(rows)
        diagnostics.append({"group": group, **diagnostic})
        if isinstance(model, CAJEPA):
            reset_adapters(model)
        if any(not torch.equal(value, checkpoint["model_state"][name]) for name, value in model.state_dict().items()):
            raise RuntimeError("Inference/adaptation changed global model state")
    metadata = {
        "status": "completed", "checkpoint": str(checkpoint_path), "checkpoint_sha256": checkpoint_hash,
        "source_sha256": current_source, "script_sha256": sha256(__file__),
        "dataset_manifest_sha256": sha256(Path(args.dataset) / "manifest.json"),
        "issued_at_utc": datetime.now(timezone.utc).isoformat(),
        "cutoff": args.cutoff, "forecast_times": args.future_times,
        "clock_unit": args.clock_unit, "clock_unit_provenance": "caller_declaration",
        "method": checkpoint["method"], "seed": checkpoint["seed"], "groups": groups,
        "training_evidence_type": receipt.get("evidence_type", "unverified_checkpoint_provenance"),
        "adaptation_requested": args.adapt, "adaptation": audits, "diagnostics": diagnostics,
        "claim_boundary": "Model forecasts; no independent biological or clinical validation is implied.",
    }
    if args.adapt:
        metadata["adaptation_windows"] = {"fit": [fit_cutoff, check_cutoff], "check": [check_cutoff, args.cutoff]}
        json_write(frozen_path, frozen_predictions)
    json_write(output, predictions)
    json_write(metadata_path, metadata)
    print(json.dumps({"predictions": str(output), "metadata": str(metadata_path),
                      "rows": len(predictions), "failed_rows": sum(r["failure"] for r in predictions)}, indent=2))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--cutoff", required=True, type=float)
    parser.add_argument("--future-times", required=True, type=float, nargs="+")
    parser.add_argument("--clock-unit", default="dataset_coordinate",
                        help="Name the dataset coordinate; use acquisition_index for the bundled public data. This does not verify a physical clock.")
    parser.add_argument("--groups", nargs="+")
    parser.add_argument("--adapt", action="store_true")
    parser.add_argument("--fit-cutoff", type=float)
    parser.add_argument("--check-cutoff", type=float)
    return run(parser.parse_args())


if __name__ == "__main__":
    sys.exit(main())
