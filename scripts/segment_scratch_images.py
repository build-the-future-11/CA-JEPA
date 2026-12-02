#!/usr/bin/env python3
"""Apply a trusted local compact segmenter and fail closed on QC rejection."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import torch
from PIL import Image

from ca_jepa.segmentation import (
    CompactUNet,
    d4_predict,
    mask_quality_gate,
    normalize_microscopy,
    suppress_small_gap,
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--input", type=Path, nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "candidates").mkdir()
    (args.output / "admitted").mkdir()

    checkpoint = torch.load(args.checkpoint, map_location="cpu", weights_only=False)
    required = {
        "model_state",
        "model_config",
        "image_size",
        "threshold",
        "postprocessing",
        "quality",
        "claim_boundary",
    }
    if not required <= set(checkpoint):
        raise ValueError("Checkpoint lacks the frozen inference contract")
    model = CompactUNet(**checkpoint["model_config"])
    model.load_state_dict(checkpoint["model_state"], strict=True)
    model.eval()
    records = []
    for path in args.input:
        record: dict[str, object] = {"path": str(path)}
        try:
            record["input_sha256"] = sha256_file(path)
            with Image.open(path) as source:
                original_size = source.size
                grayscale = source.convert("L").resize(
                    (checkpoint["image_size"], checkpoint["image_size"]), Image.Resampling.BILINEAR
                )
            image = torch.from_numpy(normalize_microscopy(np.asarray(grayscale))).unsqueeze(0).unsqueeze(0)
            with torch.no_grad():
                probability_tensor, disagreement_tensor = d4_predict(model, image)
                probability = probability_tensor[0, 0].numpy()
                disagreement = disagreement_tensor[0, 0].numpy()
            probability = suppress_small_gap(
                probability,
                threshold=checkpoint["threshold"],
                min_area_fraction=checkpoint["postprocessing"]["min_gap_area_fraction"],
            )
            quality = mask_quality_gate(
                probability,
                threshold=checkpoint["threshold"],
                disagreement=disagreement,
                **checkpoint["quality"],
            )
            candidate = Image.fromarray((probability >= checkpoint["threshold"]).astype(np.uint8) * 255)
            candidate = candidate.resize(original_size, Image.Resampling.NEAREST)
            candidate_name = f"{path.stem}-{record['input_sha256'][:12]}.png"
            candidate_path = args.output / "candidates" / candidate_name
            candidate.save(candidate_path)
            record.update({"status": "admitted" if quality["accepted"] else "rejected", "quality": quality})
            record["candidate_mask"] = str(candidate_path)
            if quality["accepted"]:
                admitted_path = args.output / "admitted" / candidate_name
                candidate.save(admitted_path)
                record["admitted_mask"] = str(admitted_path)
        except Exception as error:  # Preserve per-file failure instead of dropping the case.
            record.update({"status": "failed", "failure_reason": f"{type(error).__name__}: {error}"})
        records.append(record)
    summary = {
        "checkpoint": str(args.checkpoint),
        "checkpoint_sha256": sha256_file(args.checkpoint),
        "claim_boundary": checkpoint["claim_boundary"],
        "counts": {status: sum(row["status"] == status for row in records) for status in ("admitted", "rejected", "failed")},
        "records": records,
    }
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary["counts"], indent=2))


if __name__ == "__main__":
    main()
