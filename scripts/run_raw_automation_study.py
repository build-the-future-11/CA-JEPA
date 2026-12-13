#!/usr/bin/env python3
"""Twelve matched source-only segmentation fits with preserved factor ablations."""
from __future__ import annotations

import argparse
import json
import platform
import resource
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch

from ca_jepa.robust_segmentation import acquisition_weights, area_aware_loss, robust_photometry
from ca_jepa.segmentation import CompactUNet, binary_mask_metrics, grouped_mean, mask_quality_gate, suppress_small_gap
from evaluate_external_future_shape import digest, write
from train_scratch_segmenter import augment_batch, load_manifest, materialize, predict, score_partition


def selection(probabilities, targets, groups):
    trials = []
    for threshold in (.35, .5, .65, .8):
        for minimum in (0., .02, .05):
            maps = [suppress_small_gap(p, threshold=threshold, min_area_fraction=minimum) for p in probabilities]
            dice = grouped_mean([binary_mask_metrics(p, y, threshold=threshold)["dice"]
                                 for p, y in zip(maps, targets)], groups)
            area = grouped_mean([abs(float((p >= threshold).mean()) - float(y.mean()))
                                 for p, y in zip(maps, targets)], groups)
            trials.append({"threshold": threshold, "minimum": minimum, "group_dice": dice,
                           "group_area_mae": area, "objective": 1 - dice + area})
    return min(trials, key=lambda t: (t["objective"], t["minimum"], t["threshold"])), trials


def save_predictions(path, probabilities, disagreements, targets, rows, indices, checkpoint):
    records, masks = [], []
    for p, disagreement, target, i in zip(probabilities, disagreements, targets, indices):
        processed = suppress_small_gap(p, threshold=checkpoint["threshold"],
                                       min_area_fraction=checkpoint["postprocessing"]["min_gap_area_fraction"])
        quality = mask_quality_gate(processed, threshold=checkpoint["threshold"], disagreement=disagreement,
                                    **checkpoint["quality"])
        mask = processed >= checkpoint["threshold"]
        masks.append(mask)
        records.append({"frame": rows[i]["frame_id"], "group": rows[i]["movie_id"],
                        "image_sha256": rows[i]["image_sha256"], **quality,
                        **binary_mask_metrics(processed, target, threshold=checkpoint["threshold"]),
                        "area_error": float(mask.mean() - target.mean()),
                        "target_area": float(target.mean()), "predicted_area": float(mask.mean())})
    np.savez_compressed(path.with_suffix(".npz"), masks=np.stack(masks), indices=np.array(indices))
    write(path.with_suffix(".json"), records)
    return {"group_area_mae": grouped_mean([abs(r["area_error"]) for r in records], [r["group"] for r in records]),
            "group_area_bias": grouped_mean([r["area_error"] for r in records], [r["group"] for r in records]),
            "all_case_dice_risk_bounds": [
                grouped_mean([(1 - r["dice"]) if r["accepted"] else bound for r in records],
                             [r["group"] for r in records]) for bound in (0., 1.)]}


def run_fit(folder, images, masks, rows, indices, args, seed, robust, area, archive_hash, manifest_hash):
    folder.mkdir()
    started = time.monotonic()
    torch.manual_seed(seed)
    generator = torch.Generator().manual_seed(seed + 1)
    # Separate stream ensures both factor arms see identical geometric batches.
    illumination_generator = torch.Generator().manual_seed(seed + 1001)
    model = CompactUNet(base_channels=8).to(args.device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=.002, weight_decay=1e-4)
    training, validation, transfer = indices
    weights = acquisition_weights([rows[i]["movie_id"] for i in training.tolist()])
    valid_weights = acquisition_weights([rows[i]["movie_id"] for i in validation.tolist()])
    history, best, selected = [], float("inf"), None
    for epoch in range(args.epochs):
        model.train()
        losses, norms = [], []
        order = torch.randperm(len(training), generator=generator)
        for positions in order.split(args.batch_size):
            batch = training[positions]
            x, y = augment_batch(images[batch], masks[batch], generator)
            if robust:
                x = robust_photometry(x, illumination_generator)
            per_image = area_aware_loss(model(x.to(args.device)), y.to(args.device), area_weight=float(area))
            # Fixed global weights yield an acquisition-balanced expected
            # minibatch objective. Batch-local renormalization would bias it.
            loss = (per_image * weights[positions].to(args.device)).mean()
            if not torch.isfinite(loss):
                raise FloatingPointError("Nonfinite objective")
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
            optimizer.step()
            losses.append(float(loss.detach()))
            norms.append(float(norm))
        model.eval()
        values = []
        with torch.no_grad():
            for batch in validation.split(args.batch_size):
                # Common selection objective for every arm, independent of its
                # training loss: base segmentation plus absolute soft area error.
                values.append(area_aware_loss(model(images[batch].to(args.device)), masks[batch].to(args.device)).cpu())
        score = float((torch.cat(values) * valid_weights).mean())
        record = {"epoch": epoch, "training_batch_mean_loss": float(np.mean(losses)),
                  "acquisition_validation_objective": score, "gradient_norm_min": min(norms),
                  "gradient_norm_max": max(norms), "elapsed_seconds": time.monotonic() - started}
        history.append(record)
        write(folder / "history.json", history)
        print(json.dumps({"fit": folder.name, **record}), flush=True)
        if score < best:
            best = score
            selected = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
            selected_epoch = epoch
    model = model.cpu()
    model.load_state_dict(selected)
    vp, vd = predict(model, images, validation, args.batch_size)
    vt = [masks[i, 0].numpy() for i in validation.tolist()]
    vg = [rows[i]["movie_id"] for i in validation.tolist()]
    choice, trials = selection(vp, vt, vg)
    processed = [suppress_small_gap(p, threshold=choice["threshold"], min_area_fraction=choice["minimum"]) for p in vp]
    uncertainty = [float(np.mean(np.abs(p - choice["threshold"]) <= .1)) for p in processed]
    quality = {"uncertainty_margin": .1, "max_uncertain_fraction": float(np.quantile(uncertainty, .95) + 1e-8),
               "max_components": 8, "max_mean_disagreement": float(np.quantile([p.mean() for p in vd], .95) + 1e-8)}
    quality["max_uncertain_fraction"] = min(1., quality["max_uncertain_fraction"])
    checkpoint = {"model_state": selected, "model_config": {"input_channels": 1, "base_channels": 8},
                  "image_size": 128, "threshold": choice["threshold"],
                  "postprocessing": {"min_gap_area_fraction": choice["minimum"]}, "quality": quality,
                  "archive_sha256": archive_hash, "manifest_sha256": manifest_hash,
                  "selected_epoch": selected_epoch, "seed": seed, "robust_augmentation": robust,
                  "area_loss_weight": float(area), "protected_confirmation": False}
    torch.save(checkpoint, folder / "checkpoint.pt")
    # Persist source selection and the checkpoint before any transfer scoring.
    write(folder / "selection.json", {"choice": choice, "trials": trials, "selected_epoch": selected_epoch,
                                     "checkpoint_sha256": digest(folder / "checkpoint.pt")})
    tp, td = predict(model, images, transfer, args.batch_size)
    tt = [masks[i, 0].numpy() for i in transfer.tolist()]
    tg = [rows[i]["movie_id"] for i in transfer.tolist()]
    reports = {}
    for name, p, d, y, g, idx in (("source_validation", vp, vd, vt, vg, validation),
                                  ("skov3_transfer", tp, td, tt, tg, transfer)):
        reports[name] = score_partition(p, d, y, g, threshold=choice["threshold"],
            min_gap_area_fraction=choice["minimum"], max_uncertain_fraction=quality["max_uncertain_fraction"],
            max_mean_disagreement=quality["max_mean_disagreement"])
        reports[name].update(save_predictions(folder / name, p, d, y, rows, idx.tolist(), checkpoint))
    reloaded = CompactUNet(base_channels=8)
    reloaded.load_state_dict(torch.load(folder / "checkpoint.pt", weights_only=True)["model_state"])
    reloaded.eval()
    with torch.no_grad():
        reload_error = float((reloaded(images[transfer[:2]]) - model(images[transfer[:2]])).abs().max())
    if reload_error:
        raise ValueError("Checkpoint reload mismatch")
    summary = {"status": "completed_exposed_development_fit", "seed": seed, "robust": robust, "area": area,
               "selected_epoch": selected_epoch, "selected_validation_objective": best,
               "parameters": sum(p.numel() for p in model.parameters()), "reload_max_error": reload_error,
               "elapsed_seconds": time.monotonic() - started, "reports": reports}
    write(folder / "summary.json", summary)
    write(folder / "receipt.json", {"status": summary["status"], "checkpoint_sha256": digest(folder / "checkpoint.pt"),
                                   "artifacts": {p.name: digest(p) for p in sorted(folder.iterdir()) if p.is_file()}})
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--epochs", type=int, default=12)
    parser.add_argument("--batch-size", type=int, default=24)
    parser.add_argument("--device", choices=("cpu", "mps"), default="cpu")
    parser.add_argument("--verified-cache-only", action="store_true",
                        help="Refit from the hash-bound image/mask cache without reopening the 3.4 GB source ZIP")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    if args.epochs < 1 or args.batch_size < 1:
        raise ValueError("Positive training budget required")
    if shutil.disk_usage(args.output).free < 250 * 2**20:
        raise RuntimeError("Insufficient space for compact study plus reserve")
    torch.set_num_threads(2)
    if args.device == "mps" and not torch.backends.mps.is_available():
        raise RuntimeError("Requested MPS GPU unavailable; no silent device fallback")
    torch.use_deterministic_algorithms(True, warn_only=args.device == "mps")
    manifest = Path("data_registry/huvec_skov3_segmentation_manifest.csv")
    archive = Path("data/external/source/huvec_skov3_21779854/dataset.zip")
    previous = Path("results/scratch_segmenter_v4_resolution_20261201/protocol.json")
    fixed = json.loads(previous.read_text())
    matrix = [(seed, robust, area) for seed in (11, 23, 37) for robust, area in ((False, False), (True, False), (False, True), (True, True))]
    files = [Path(__file__), Path("src/ca_jepa/robust_segmentation.py"), Path("src/ca_jepa/segmentation.py"),
             Path("scripts/train_scratch_segmenter.py")]
    protocol = {"created_utc": datetime.now(timezone.utc).isoformat(), "scope": "Exposed development; raw-image automation priority",
                "protected_confirmation": False, "epochs": args.epochs, "batch_size": args.batch_size,
                "device": args.device, "bitwise_refit_guarantee": args.device == "cpu",
                "input_mode": "verified_cache" if args.verified_cache_only else "verified_archive_and_cache",
                "gpu_limit": "MPS index_put backward warns of nondeterminism; fixed seeds do not promise bitwise refits",
                "seeds": [11, 23, 37], "arms": ["control", "robust_only", "area_only", "robust_area"],
                "primary_candidate": "robust_area", "primary_seed": 11, "matched_comparator": "control",
                "split": "Exact fixed HUVEC train/validation groups from v4; seeds change initialization, not partitions",
                "common_repairs": ["acquisition-balanced training", "acquisition-balanced checkpoint selection",
                                   "source-only Dice-plus-area threshold objective"],
                "selection": "minimum group validation base loss plus area; 12 threshold/minimum-area trials",
                "no_target_selection": "No SKOV-3 or BBBC labels enter training, checkpoint or threshold choice",
                "budgets": {"epochs": args.epochs, "batch_size": args.batch_size, "lr": .002, "weight_decay": .0001,
                            "gradient_clip": 1., "image_size": 128, "threads": 2},
                "source_hashes": {str(p): digest(p) for p in files}, "fixed_split_sha256": digest(previous),
                "matrix": [{"seed": s, "robust": r, "area": a} for s, r, a in matrix],
                "source_validation_is_selection_not_test": True, "environment": {"python": platform.python_version(),
                    "torch": torch.__version__, "numpy": np.__version__}}
    write(args.output / "protocol.json", protocol)
    for path in files:
        shutil.copy2(path, args.output / path.name)
    if digest(manifest) != fixed["manifest_sha256"]:
        raise ValueError("Source data digest mismatch")
    if not args.verified_cache_only and digest(archive) != fixed["archive_sha256"]:
        raise ValueError("Source archive digest mismatch")
    rows = load_manifest(manifest)
    cache = args.output.parent / "raw_automation_cache_20261203"
    if cache.exists():
        receipt = json.loads((cache / "receipt.json").read_text())
        if (receipt["archive_sha256"] != fixed["archive_sha256"] or receipt["manifest_sha256"] != fixed["manifest_sha256"]
                or digest(cache / "images.npz") != receipt["cache_sha256"]):
            raise ValueError("Changed raw training cache")
        with np.load(cache / "images.npz", allow_pickle=False) as data:
            images, masks = torch.from_numpy(data["images"]), torch.from_numpy(data["masks"].astype(np.float32))
    else:
        if args.verified_cache_only:
            raise FileNotFoundError("Verified-cache-only mode requires the retained training cache")
        images, masks = materialize(archive, rows, 128)
        cache.mkdir()
        np.savez_compressed(cache / "images.npz", images=images.numpy(), masks=masks.numpy().astype(bool))
        write(cache / "receipt.json", {"archive_sha256": fixed["archive_sha256"], "manifest_sha256": fixed["manifest_sha256"],
                                       "cache_sha256": digest(cache / "images.npz"), "image_size": 128})
    train, valid = set(fixed["training_groups"]), set(fixed["validation_groups"])
    if train & valid:
        raise ValueError("Fixed groups overlap")
    indices = [torch.tensor([i for i, row in enumerate(rows) if row["cell_line"] == "HUVEC" and row["movie_id"] in group])
               for group in (train, valid)]
    indices.append(torch.tensor([i for i, row in enumerate(rows) if row["cell_line"] == "SKOV-3"]))
    write(args.output / "splits.json", {"training": indices[0].tolist(), "validation": indices[1].tolist(),
                                      "transfer": indices[2].tolist(), "training_groups": sorted(train), "validation_groups": sorted(valid)})
    outcomes = []
    for seed, robust, area in matrix:
        name = f"seed{seed}_robust{int(robust)}_area{int(area)}"
        try:
            result = run_fit(args.output / name, images, masks, rows, indices, args, seed, robust, area,
                             fixed["archive_sha256"], fixed["manifest_sha256"])
            outcomes.append({"fit": name, **result})
        except Exception as error:
            write(args.output / name / "failure.json", {"status": "failed", "error": f"{type(error).__name__}: {error}"})
            outcomes.append({"fit": name, "status": "failed", "error": str(error)})
        write(args.output / "progress.json", outcomes)
    summary = {"declared_fits": len(matrix), "completed_fits": sum(r["status"] == "completed_exposed_development_fit" for r in outcomes),
               "fits": outcomes, "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
               "protected_confirmation": False}
    write(args.output / "summary.json", summary)
    print(json.dumps({k: v for k, v in summary.items() if k != "fits"}), flush=True)


if __name__ == "__main__":
    main()
