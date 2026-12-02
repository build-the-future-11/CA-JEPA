#!/usr/bin/env python3
"""Audit all six SKOV-3 raw-image prefixes through a frozen local segmenter.

Rejected cases remain explicit failures. Scores on accepted cases cannot promote
an incomplete pipeline. Targets are retained reference masks, never model inputs.
"""
import argparse
import csv
import hashlib
import io
import json
import shutil
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch
from PIL import Image

from ca_jepa.boundary_forecast import coarse_occupancy, forecast_boundary
from ca_jepa.image_residual import ResidualKernel
from ca_jepa.segmentation import CompactUNet, d4_predict, mask_quality_gate, normalize_microscopy, suppress_small_gap
from evaluate_external_future_shape import digest, metric_set, write
from evaluate_skov3_future_shape import numerical_features


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--checkpoint", type=Path,
                        default=Path("results/scratch_segmenter_v3_closure_aware_20261130/checkpoint.pt"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(2)
    study = Path("results/skov3_future_shape_transfer_20261127")
    source_receipt = json.loads((study / "receipt.json").read_text())
    for name in ("series.json", "predictions.npz"):
        if digest(study / name) != source_receipt["artifacts"][name]:
            raise ValueError("Changed reference study")
    checkpoint_path = args.checkpoint
    checkpoint_receipt = json.loads(checkpoint_path.with_name("receipt.json").read_text())
    if digest(checkpoint_path) != checkpoint_receipt["checkpoint_sha256"]:
        raise ValueError("Changed segmenter")
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
    archive_path = Path("data/external/source/huvec_skov3_21779854/dataset.zip")
    write(args.output / "protocol.json", {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "cohort": "All six historical SKOV-3 0/24 to 48-hour forecast cases",
        "pipeline": "Frozen checkpoint segmentation and QC; fixed linear erosion; equal numerical blend",
        "checkpoint_path": str(checkpoint_path),
        "arms": ["automatic masks + supplied reference prefix areas and frozen numerical (component isolation)",
                 "automatic masks + automatic areas + recomputed frozen numerical (fully automatic)",
                 "reference-mask hybrid (historical ceiling diagnostic)", "frozen numerical"],
        "failure_policy": "Any rejected prefix or nonpositive initial automatic area is a case failure; never drop silently",
        "primary_gate": "Complete prediction issuance required before any all-case efficacy claim",
        "limits": "Exposed development only; accepted-only metrics are conditional diagnostics",
        "checkpoint_sha256": digest(checkpoint_path), "source_sha256": digest(Path(__file__)),
        "image_archive_sha256": checkpoint["archive_sha256"],
    })
    print(json.dumps({"stage": "verifying_raw_archive"}), flush=True)
    if digest(archive_path) != checkpoint["archive_sha256"]:
        raise ValueError("Changed raw archive")
    model = CompactUNet(**checkpoint["model_config"])
    model.load_state_dict(checkpoint["model_state"], strict=True)
    model.eval()
    comparator = Path("results/future_shape_candidate_20261127")
    receipt = json.loads((comparator / "receipt.json").read_text())
    for name in ("numerical_model.npz", "target_shape_anchor.npy"):
        if digest(comparator / name) != receipt["artifacts"][name]:
            raise ValueError("Changed comparator")
    numerical_model = ResidualKernel.load(comparator / "numerical_model.npz")
    anchor = np.load(comparator / "target_shape_anchor.npy", allow_pickle=False)
    records = json.loads((study / "series.json").read_text())
    with Path("data_registry/huvec_skov3_endpoint_join.csv").open(newline="") as handle:
        all_rows = list(csv.DictReader(handle))
    lookup = {}
    for row in all_rows:
        if row["cell_line"] == "SKOV-3" and row["join_status"] == "joined":
            key = row["series_key"], int(row["timepoint_h"])
            if key in lookup:
                raise ValueError("Duplicate raw image join")
            lookup[key] = row
    with np.load(study / "predictions.npz", allow_pickle=False) as retained:
        targets, numerical, groups = retained["target"], retained["frozen_numerical"], retained["groups"]
    outputs = {name: np.full_like(targets, np.nan) for name in ("mask_bridge_hybrid", "fully_automatic_hybrid", "fully_automatic_numerical")}
    issued, frame_records = [], []
    with zipfile.ZipFile(archive_path) as archive:
        for index, record in enumerate(records):
            masks, qualities = [], []
            for time in (0, 24):
                row = lookup[record["series_key"], time]
                member = row["image_path"].split("!/")[1]
                payload = archive.read(member)
                if hashlib.sha256(payload).hexdigest() != row["image_sha256"]:
                    raise ValueError("Changed raw prefix frame")
                source = Image.open(io.BytesIO(payload)).convert("L")
                resized = source.resize((checkpoint["image_size"],) * 2, Image.Resampling.BILINEAR)
                image = torch.from_numpy(normalize_microscopy(np.asarray(resized)))[None, None]
                with torch.no_grad():
                    probability, disagreement = d4_predict(model, image)
                probability = suppress_small_gap(probability[0, 0].numpy(), threshold=checkpoint["threshold"],
                                                  min_area_fraction=checkpoint["postprocessing"]["min_gap_area_fraction"])
                quality = mask_quality_gate(probability, threshold=checkpoint["threshold"],
                                            disagreement=disagreement[0, 0].numpy(), **checkpoint["quality"])
                mask = Image.fromarray((probability >= checkpoint["threshold"]).astype(np.uint8) * 255)
                mask = np.asarray(mask.resize((256, 256), Image.Resampling.NEAREST)) > 127
                masks.append(mask); qualities.append(quality)
                frame_records.append({"case": record["series_key"], "time": time, "input_sha256": row["image_sha256"],
                                      "archive_member": member, "quality": quality, "automatic_area_percent": float(mask.mean() * 100)})
            masks = np.stack(masks)
            auto_areas = masks.mean((1, 2)) * 100
            row = {"case": record["series_key"], "group": str(groups[index]), "prefix_qc_pass": all(q["accepted"] for q in qualities),
                   "auto_areas": auto_areas.tolist(), "failures": []}
            if not row["prefix_qc_pass"]:
                row["failures"].append("prefix_mask_qc_rejected")
            else:
                boundary = coarse_occupancy(forecast_boundary(masks, record["area_percent_0_24_48"][:2], [0, 24], 48, "erosion_linear"))
                outputs["mask_bridge_hybrid"][index] = 0.5 * (boundary + numerical[index])
                if auto_areas[0] <= 0:
                    row["failures"].append("nonpositive_automatic_initial_area")
                else:
                    x = numerical_features(auto_areas)[None]
                    numeric = np.clip(numerical_model.predict(x, np.zeros((1, 1)), anchor[None]), 0, 1).reshape(8, 8)
                    boundary = coarse_occupancy(forecast_boundary(masks, auto_areas, [0, 24], 48, "erosion_linear"))
                    outputs["fully_automatic_numerical"][index] = numeric
                    outputs["fully_automatic_hybrid"][index] = 0.5 * (numeric + boundary)
            row["complete"] = not row["failures"]
            issued.append(row)
            print(json.dumps({"case": row["case"], "complete": row["complete"], "failures": row["failures"]}), flush=True)
    summary = {"status": "complete_raw_bridge_audit", "cases": len(records), "issued": issued,
               "protected_confirmation": False, "arms": {}}
    for name, values in outputs.items():
        accepted = np.isfinite(values).all((1, 2))
        count = int(accepted.sum())
        errors = np.abs(values[accepted] - targets[accepted]).mean((1, 2))
        summary["arms"][name] = {
            "accepted": count, "failed": len(records) - count, "coverage": count / len(records),
            "completeness_pass": bool(accepted.all()),
            "accepted_only_metrics": metric_set(targets[accepted], values[accepted], groups[accepted]) if count else None,
            "matched_numerical_metrics": metric_set(targets[accepted], numerical[accepted], groups[accepted]) if count else None,
            "all_case_mae_identification_bounds": [float(errors.sum() / len(records)),
                                                    float((errors.sum() + len(records) - count) / len(records))],
            "bounds_are_not_imputed_scores": True,
        }
    write(args.output / "frames.json", frame_records)
    write(args.output / "summary.json", summary)
    np.savez_compressed(args.output / "predictions.npz", target=targets, groups=groups, frozen_numerical=numerical, **outputs)
    shutil.copy2(__file__, args.output / Path(__file__).name)
    write(args.output / "receipt.json", {"status": summary["status"], "artifacts": {
        path.name: digest(path) for path in sorted(args.output.iterdir()) if path.is_file()}})
    print(json.dumps(summary["arms"], indent=2))


if __name__ == "__main__":
    main()
