#!/usr/bin/env python3
"""Frozen raw-image evaluation on all six forecasts and 56 new BBBC images."""
import argparse
import csv
import hashlib
import io
import json
import shutil
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch
from PIL import Image

from ca_jepa.bound_hybrid import load_model, numerical_features
from ca_jepa.boundary_forecast import coarse_occupancy
from ca_jepa.lean_front import LeanFront
from ca_jepa.segmentation import CompactUNet, binary_mask_metrics, d4_predict, mask_quality_gate, normalize_microscopy, suppress_small_gap
from ca_jepa.shape_audit_metrics import shape_diagnostics
from evaluate_external_future_shape import digest, write
from run_completion_diagnostics import transform

VARIANTS = ["identity", "gamma_0.7", "illumination_gradient", "resolution64", "resolution96", "rotate90", "crop_pad_10pct"]


def prepare_prefixes(archive_path=Path("data/external/source/huvec_skov3_21779854/dataset.zip")):
    study = Path("results/skov3_future_shape_transfer_20261127")
    receipt = json.loads((study / "receipt.json").read_text())
    for name in ("series.json", "predictions.npz"):
        if digest(study / name) != receipt["artifacts"][name]:
            raise ValueError("Changed forecast target study")
    records = json.loads((study / "series.json").read_text())
    with Path("data_registry/huvec_skov3_endpoint_join.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    lookup = {(r["series_key"], int(r["timepoint_h"])): r for r in rows
              if r["cell_line"] == "SKOV-3" and r["join_status"] == "joined"}
    tensors, bindings = [], []
    with zipfile.ZipFile(archive_path) as archive:
        for record in records:
            for t in (0, 24):
                row = lookup[record["series_key"], t]
                member = row["image_path"].split("!/")[1]
                payload = archive.read(member)
                if hashlib.sha256(payload).hexdigest() != row["image_sha256"]:
                    raise ValueError("Changed causal raw image")
                raw = Image.open(io.BytesIO(payload)).convert("L")
                bindings.append({"case": record["series_key"], "time": t, "member": member, "sha256": row["image_sha256"]})
                tensors.append([normalize_microscopy(np.asarray(transform(raw, v).resize((128, 128), Image.Resampling.BILINEAR)))
                                for v in VARIANTS])
    with np.load(study / "predictions.npz", allow_pickle=False) as data:
        target, groups, numerical = data["target"], data["groups"], data["frozen_numerical"]
    return np.array(tensors), records, bindings, target, groups, numerical


def segment_batch(model, images, checkpoint):
    masks, records = [], []
    with torch.inference_mode():
        for batch in torch.from_numpy(images).unsqueeze(1).split(8):
            probabilities, disagreements = d4_predict(model, batch)
            for p, d in zip(probabilities[:, 0].numpy(), disagreements[:, 0].numpy()):
                processed = suppress_small_gap(p, threshold=checkpoint["threshold"],
                    min_area_fraction=checkpoint["postprocessing"]["min_gap_area_fraction"])
                quality = mask_quality_gate(processed, threshold=checkpoint["threshold"], disagreement=d, **checkpoint["quality"])
                quality["raw_uncertain_fraction"] = float(np.mean(np.abs(p - checkpoint["threshold"]) <= .1))
                quality["suppressed"] = bool(np.any(p != processed))
                masks.append(processed >= checkpoint["threshold"])
                records.append(quality)
    return np.stack(masks), records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, default=Path("results/raw_automation_mps_20261203"))
    parser.add_argument("--checkpoint-folder", type=Path, action="append")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--raw-archive", type=Path, default=Path("data/external/source/huvec_skov3_21779854/dataset.zip"))
    args = parser.parse_args()
    folders = args.checkpoint_folder
    if folders is None:
        summary = json.loads((args.study / "summary.json").read_text())
        if summary["completed_fits"] != summary["declared_fits"] or summary["declared_fits"] != 12:
            raise ValueError("Full declared fit matrix is not complete")
        folders = [Path("results/scratch_segmenter_v4_resolution_20261201")] + [args.study / r["fit"] for r in summary["fits"]]
    args.output.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    front_summary = json.loads(Path("results/lean_front_20261203/summary.json").read_text())
    configuration = front_summary["source_selected_transfer_configuration"]
    write(args.output / "protocol.json", {"created_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "Frozen development transfer; no new fitting or thresholds", "protected_confirmation": False,
        "checkpoints": {str(p / "checkpoint.pt"): digest(p / "checkpoint.pt") for p in folders},
        "source_selected_front": configuration, "image_variants": VARIANTS, "bbbc_images": 56,
        "failure": "QC rejects remain NaN whole forecasts; report group-weighted [0,1] loss bounds",
        "segmentation": "Per-image and per-subset descriptives; biological units unknown, no image-level inferential interval",
        "measurement_sensitivity": "Retain primary and every available alternate manual mask",
        "sources": {str(p): digest(p) for p in [Path(__file__), Path("src/ca_jepa/segmentation.py"), Path("src/ca_jepa/shape_audit_metrics.py")]}})
    cache = Path("data_registry/bbbc019_automation_20261203")
    receipt = json.loads((cache / "receipt.json").read_text())
    for name, expected in receipt["artifacts"].items():
        if digest(cache / name) != expected:
            raise ValueError("Changed BBBC admission")
    with np.load(cache / "cache.npz", allow_pickle=False) as data:
        b_images, b_masks, b_alternatives = [data[k] for k in ("images", "masks", "alternatives")]
    b_rows = json.loads((cache / "manifest.json").read_text())
    prefixes, cases, bindings, target, groups, numerical = prepare_prefixes(args.raw_archive)
    write(args.output / "prefix_bindings.json", bindings)
    numerical_model, anchor = load_model(Path("results/future_shape_candidate_20261127"))
    front, linear = LeanFront(*configuration), LeanFront()
    all_summaries = {}
    for folder in folders:
        out = args.output / folder.name
        out.mkdir()
        cp = folder / "checkpoint.pt"
        cp_receipt = json.loads((folder / "receipt.json").read_text())
        if digest(cp) != cp_receipt["checkpoint_sha256"]:
            raise ValueError("Changed checkpoint")
        checkpoint = torch.load(cp, map_location="cpu", weights_only=True)
        if checkpoint["image_size"] != 128:
            raise ValueError("This evaluation cache is 128 pixels")
        model = CompactUNet(**checkpoint["model_config"])
        model.load_state_dict(checkpoint["model_state"], strict=True)
        model.eval()
        started = time.monotonic()
        masks, quality = segment_batch(model, b_images, checkpoint)
        bb_rows = []
        for i, (pred, q, row) in enumerate(zip(masks, quality, b_rows)):
            bb_rows.append({"image": row["image"], "subset": row["subset"], **q,
                **binary_mask_metrics(pred, b_masks[i], threshold=.5),
                "area_error": float(pred.mean() - b_masks[i].mean()),
                "alternate_dice": binary_mask_metrics(pred, b_alternatives[i], threshold=.5)["dice"] if row["reannotation"] else None})
        b_report = {}
        for subset in sorted({r["subset"] for r in b_rows}):
            rows = [r for r in bb_rows if r["subset"] == subset]
            b_report[subset] = {"images": len(rows), "image_mean_dice": float(np.mean([r["dice"] for r in rows])),
                "image_mean_area_mae": float(np.mean([abs(r["area_error"]) for r in rows])),
                "accepted_images": sum(r["accepted"] for r in rows),
                "alternate_mask_images": sum(r["alternate_dice"] is not None for r in rows),
                "alternate_minus_primary_dice": float(np.mean([r["alternate_dice"] - r["dice"] for r in rows if r["alternate_dice"] is not None])),
                "all_case_dice_risk_bounds": [float(np.mean([1 - r["dice"] if r["accepted"] else bound for r in rows])) for bound in (0., 1.)]}
        write(out / "bbbc_rows.json", bb_rows)
        np.savez_compressed(out / "bbbc_masks.npz", masks=masks)
        forecasts, image_quality, measured_areas, segmentation_errors = {}, {}, {}, {}
        runtimes = {}
        for v, variant in enumerate(VARIANTS):
            start = time.perf_counter()
            predicted, qualities = segment_batch(model, prefixes[:, v], checkpoint)
            if variant == "rotate90":
                predicted = np.rot90(predicted, -1, axes=(1, 2)).copy()
            full_masks = np.repeat(np.repeat(predicted, 2, axis=1), 2, axis=2).reshape(6, 2, 256, 256)
            qualities = [qualities[i:i + 2] for i in range(0, 12, 2)]
            areas = full_masks.mean((2, 3)) * 100
            outputs = {name: np.full_like(target, np.nan) for name in
                       ("automatic_front", "automatic_linear", "automatic_hybrid", "automatic_numerical", "reference_area_hybrid")}
            for i, masks_i in enumerate(full_masks):
                if not all(q["accepted"] for q in qualities[i]):
                    continue
                outputs["automatic_front"][i] = coarse_occupancy(front.predict(masks_i, areas[i], [0, 24], 48))
                boundary = coarse_occupancy(linear.predict(masks_i, areas[i], [0, 24], 48))
                outputs["automatic_linear"][i] = boundary
                reference_boundary = coarse_occupancy(linear.predict(masks_i, cases[i]["area_percent_0_24_48"][:2], [0, 24], 48))
                outputs["reference_area_hybrid"][i] = .5 * (reference_boundary + numerical[i])
                if areas[i, 0] > 0:
                    numeric = np.clip(numerical_model.predict(numerical_features(areas[i])[None], np.zeros((1, 1)), anchor[None]), 0, 1).reshape(8, 8)
                    outputs["automatic_numerical"][i] = numeric
                    outputs["automatic_hybrid"][i] = .5 * (boundary + numeric)
            runtimes[variant] = time.perf_counter() - start
            forecasts[variant] = {m: shape_diagnostics(p, target, groups) for m, p in outputs.items()}
            image_quality[variant] = qualities
            measured_areas[variant] = areas.tolist()
            ref_areas = np.array([c["area_percent_0_24_48"][:2] for c in cases])
            segmentation_errors[variant] = {"area_mae_percentage_points": float(np.abs(areas - ref_areas).mean()),
                "area_bias_percentage_points": float((areas - ref_areas).mean()), "frames": 12}
            np.savez_compressed(out / f"{variant}.npz", target=target, groups=groups, masks=full_masks, **outputs)
        report = {"checkpoint_sha256": digest(cp), "bbbc": b_report, "forecast": forecasts,
                  "area_errors": segmentation_errors, "warm_seconds_per_six_cases": runtimes,
                  "elapsed_seconds": time.monotonic() - started, "protected_confirmation": False}
        write(out / "image_quality.json", image_quality)
        write(out / "areas.json", measured_areas)
        write(out / "summary.json", report)
        all_summaries[folder.name] = report
        write(args.output / "progress.json", {k: {"elapsed_seconds": r["elapsed_seconds"], "identity": r["forecast"]["identity"]} for k, r in all_summaries.items()})
        print(json.dumps({"completed": folder.name, "seconds": report["elapsed_seconds"], "bbbc": b_report,
                          "identity": forecasts["identity"]["automatic_hybrid"]}), flush=True)
    write(args.output / "summary.json", all_summaries)
    shutil.copy2(__file__, args.output / Path(__file__).name)
    write(args.output / "receipt.json", {"status": "completed_frozen_raw_image_audit", "models": len(all_summaries),
        "artifacts": {str(p.relative_to(args.output)): digest(p) for p in sorted(args.output.rglob("*")) if p.is_file()}})


if __name__ == "__main__":
    main()
