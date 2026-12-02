#!/usr/bin/env python3
"""HUVEC-selected causal boundary forecasts, followed by exposed SKOV-3 scoring."""
from __future__ import annotations

import argparse
import io
import json
import shutil
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

from ca_jepa.boundary_forecast import METHODS, coarse_occupancy, forecast_boundary
from evaluate_external_future_shape import REFERENCE_SHA256, digest, metric_set, paired_summary, write


def load_domain(study: Path, archive: zipfile.ZipFile, domain: str):
    receipt = json.loads((study / "receipt.json").read_text())
    for name in ("series.json", "mask_bindings.json", "predictions.npz", "summary.json"):
        if digest(study / name) != receipt["artifacts"][name]:
            raise ValueError(f"Changed retained artifact: {study / name}")
    records = json.loads((study / "series.json").read_text())
    bindings = json.loads((study / "mask_bindings.json").read_text())
    lookup = {(b["series_key"], int(b["timepoint_h"])): b for b in bindings}
    times = [0, 8, 12] if domain == "HUVEC" else [0, 24]
    future = 24 if domain == "HUVEC" else 48
    area_key = "area_percent_0_8_12_24" if domain == "HUVEC" else "area_percent_0_24_48"
    predictions = {method: [] for method in METHODS}
    for record in records:
        masks = []
        for time in times:
            binding = lookup[(record["series_key"], time)]
            payload = archive.read(binding["archive_member"])
            import hashlib
            if hashlib.sha256(payload).hexdigest() != binding["mask_sha256"]:
                raise ValueError("Changed prefix mask")
            image = Image.open(io.BytesIO(payload))
            mask = (np.asarray(image) > 0).astype(np.uint8) * 255
            resized = Image.fromarray(mask).resize((256, 256), Image.Resampling.NEAREST)
            masks.append(np.asarray(resized) > 127)
        # Future entries in the historical record never enter the forecasting API.
        areas = np.array(record[area_key][:len(times)])
        for method in METHODS:
            field = forecast_boundary(np.stack(masks), areas, np.array(times), future, method)
            predictions[method].append(coarse_occupancy(field))
    predictions = {k: np.stack(v) for k, v in predictions.items()}
    # Read retained outcomes only after every causal prediction has been produced.
    with np.load(study / "predictions.npz", allow_pickle=False) as retained:
        target = retained["target"].copy()
        groups = retained["groups"].astype(str)
        numerical = retained["numerical" if domain == "HUVEC" else "frozen_numerical"].copy()
    if list(groups) != [r["analysis_unit"] for r in records]:
        raise ValueError("Retained prediction ordering differs from series ordering")
    predictions["frozen_numerical"] = numerical
    return predictions, target, groups


def score(predictions, target, groups):
    units = sorted(np.unique(groups))
    per_unit = {
        str(unit): {name: float(np.abs(values[groups == unit] - target[groups == unit]).mean())
                    for name, values in predictions.items()}
        for unit in units
    }
    return {
        "metrics": {name: metric_set(target, values, groups) for name, values in predictions.items()},
        "per_unit": per_unit,
        "comparisons": {name: paired_summary(np.array([
            per_unit[str(unit)][name] - per_unit[str(unit)]["frozen_numerical"] for unit in units
        ])) for name in METHODS},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=Path("/private/tmp/huvec_skov3_reference_standard_21779854.zip"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output
    output.mkdir(parents=True, exist_ok=False)
    source = Path("src/ca_jepa/boundary_forecast.py")
    protocol = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "status": "declared_before_new_boundary_scores_after_historical_outcome_exposure",
        "methods": list(METHODS),
        "selection": "Minimum HUVEC acquisition-balanced MAE; lexical tie break. No SKOV-3 selection.",
        "primary": "HUVEC-selected method versus unchanged frozen numerical on all six SKOV-3 units",
        "secondary": "All six rules reported, HUVEC leave-one-acquisition-out selection diagnostic",
        "inputs": "Verified deposited reference prefix masks, scalar prefix areas, physical observation times",
        "scope": "Forecast-component development; reference masks are not automatically segmented raw images",
        "protected_confirmation": False,
        "source_sha256": digest(source),
        "runner_sha256": digest(Path(__file__)),
        "reference_sha256": REFERENCE_SHA256,
    }
    write(output / "protocol.json", protocol)
    if digest(args.archive) != REFERENCE_SHA256:
        raise ValueError("Reference archive changed")
    reports = {}
    input_bindings = {}
    with zipfile.ZipFile(args.archive) as archive:
        for domain, folder in (
            ("HUVEC", "external_future_shape_20261127"),
            ("SKOV3", "skov3_future_shape_transfer_20261127"),
        ):
            study = Path("results") / folder
            input_bindings[str(study / "receipt.json")] = digest(study / "receipt.json")
            predictions, target, groups = load_domain(study, archive, domain)
            report = score(predictions, target, groups)
            if domain == "HUVEC":
                selected = min(METHODS, key=lambda m: (report["metrics"][m]["shape_mae"], m))
                selection = {"method": selected, "selection_domain": "HUVEC", "skov3_scored": False}
                write(output / "selection.json", selection)
                crossfit = np.zeros_like(target)
                folds = []
                for held in sorted(np.unique(groups)):
                    training = [g for g in report["per_unit"] if g != held]
                    method = min(METHODS, key=lambda m: (
                        np.mean([report["per_unit"][g][m] for g in training]), m))
                    crossfit[groups == held] = predictions[method][groups == held]
                    folds.append({"held_out": str(held), "training_groups": training, "method": method})
                report["crossfit_selection"] = {"folds": folds, "metrics": metric_set(target, crossfit, groups)}
            report["selected_method"] = selected
            report["primary_comparison"] = report["comparisons"][selected]
            reports[domain] = report
            np.savez_compressed(output / f"{domain}_predictions.npz", target=target, groups=groups, **predictions)
            write(output / f"{domain}_summary.json", report)
    summary = {
        "status": "complete_exposed_development_boundary_study", "selected_method": selected,
        "protected_confirmation": False, "raw_image_end_to_end_validated": False,
        "domains": reports, "input_receipts": input_bindings,
    }
    write(output / "summary.json", summary)
    shutil.copy2(source, output / source.name)
    shutil.copy2(__file__, output / Path(__file__).name)
    write(output / "receipt.json", {
        "status": summary["status"],
        "artifacts": {p.name: digest(p) for p in sorted(output.iterdir()) if p.is_file()},
    })
    print(json.dumps({"selected": selected, "domains": {
        domain: {"mae": {m: v["shape_mae"] for m, v in report["metrics"].items()},
                 "primary_comparison": report["primary_comparison"]} for domain, report in reports.items()
    }}, indent=2))


if __name__ == "__main__":
    main()
