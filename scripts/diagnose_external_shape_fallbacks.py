#!/usr/bin/env python3
"""Post-transfer-failure diagnostic of causal prefix-shape fallbacks.

The frozen learned anatomy candidate is not altered.  These deterministic
rules use only 0/8/12-hour masks and are exploratory on a previously examined
cohort; favorable results cannot be promoted as confirmation.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
import shutil
import zipfile

import numpy as np
from PIL import Image

from evaluate_external_future_shape import coarse, metric_set, paired_summary, write


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_mask(archive: zipfile.ZipFile, binding: dict) -> np.ndarray:
    payload = archive.read(binding["archive_member"])
    if hashlib.sha256(payload).hexdigest() != binding["mask_sha256"]:
        raise ValueError(f"Bound mask changed: {binding['archive_member']}")
    return np.asarray(Image.open(io.BytesIO(payload))) > 0


def scaled_last(last: np.ndarray, factor: float) -> np.ndarray:
    return np.clip(last * factor, 0, 1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--external-study", type=Path, default=Path("results/external_future_shape_20261127"))
    parser.add_argument(
        "--archive",
        type=Path,
        default=Path("/private/tmp/huvec_skov3_reference_standard_21779854.zip"),
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    study = args.external_study.resolve()
    archive_path = args.archive.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)

    receipt = json.loads((study / "receipt.json").read_text())
    if receipt.get("status") != "complete_external_retrospective_transfer_check":
        raise ValueError("Frozen external transfer result is incomplete")
    for name in ["protocol.json", "summary.json", "mask_bindings.json", "series.json", "predictions.npz"]:
        if digest(study / name) != receipt["artifacts"][name]:
            raise ValueError(f"External transfer artifact changed: {name}")
    if digest(archive_path) != receipt["reference_standard_sha256"]:
        raise ValueError("Reference-standard archive changed")

    protocol = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "status": "frozen_after_learned_transfer_failure_before_fallback_scoring",
        "scope": "Post-failure exploratory mechanism diagnostic on the same 15 HUVEC series and 11 acquisition units",
        "failure_trigger": "Frozen GigaDB anatomy model shape MAE 0.094036 versus frozen numerical 0.075718",
        "primary_fallback": (
            "exponential_scaled_last: retain the 12-hour coarse wound location and scale its occupancy by the "
            "nonincreasing 8-to-12-hour area ratio projected across the 12-to-24-hour interval"
        ),
        "secondary_rules": [
            "last_prefix_shape",
            "late_linear_scaled_last",
            "global_linear_scaled_last",
            "late_pixel_velocity",
            "global_pixel_linear",
            "equal_weight_exponential_and_frozen_numerical",
        ],
        "selection_policy": "No rule is selected or fitted from 24-hour outcomes; all named rules are reported",
        "primary_metric": "Analysis-unit-balanced 8x8 shape occupancy MAE",
        "comparison": "Each causal fallback minus the previously frozen numerical transfer prediction",
        "claim_boundary": (
            "Mechanism development after observing failure on this cohort; cannot rescue the failed frozen candidate, "
            "establish independent validation, or support a biological/clinical claim"
        ),
        "inputs": {
            "external_receipt_sha256": digest(study / "receipt.json"),
            "external_summary_sha256": digest(study / "summary.json"),
            "reference_standard_sha256": digest(archive_path),
        },
    }
    write(output / "protocol.json", protocol)

    series = json.loads((study / "series.json").read_text())
    bindings = json.loads((study / "mask_bindings.json").read_text())
    binding_map = {(row["series_key"], int(row["timepoint_h"])): row for row in bindings}
    with np.load(study / "predictions.npz", allow_pickle=False) as retained:
        target = retained["target"].astype(float)
        groups = retained["groups"].astype(str)
        numerical = retained["numerical"].astype(float)
    predictions = {name: [] for name in [
        "last_prefix_shape",
        "exponential_scaled_last",
        "late_linear_scaled_last",
        "global_linear_scaled_last",
        "late_pixel_velocity",
        "global_pixel_linear",
    ]}
    rule_records = []
    with zipfile.ZipFile(archive_path) as archive:
        for row in series:
            key = row["series_key"]
            shapes = np.stack([
                coarse(read_mask(archive, binding_map[(key, time)]))
                for time in [0, 8, 12]
            ])
            area = np.asarray(row["area_percent_0_8_12_24"][:3], dtype=float)
            late_ratio = min(1.0, max(0.0, area[2] / max(area[1], 1e-8)))
            exponential_factor = late_ratio ** 3
            late_future = max(0.0, area[2] + 3.0 * (area[2] - area[1]))
            late_linear_factor = late_future / max(area[2], 1e-8)
            global_slope, global_intercept = np.polyfit([0.0, 8.0, 12.0], area, 1)
            global_future = max(0.0, global_slope * 24.0 + global_intercept)
            global_linear_factor = global_future / max(area[2], 1e-8)
            pixel_slope, pixel_intercept = np.polyfit([0.0, 8.0, 12.0], shapes, 1)
            values = {
                "last_prefix_shape": shapes[-1],
                "exponential_scaled_last": scaled_last(shapes[-1], exponential_factor),
                "late_linear_scaled_last": scaled_last(shapes[-1], late_linear_factor),
                "global_linear_scaled_last": scaled_last(shapes[-1], global_linear_factor),
                "late_pixel_velocity": np.clip(shapes[-1] + 3.0 * (shapes[-1] - shapes[-2]), 0, 1),
                "global_pixel_linear": np.clip(pixel_slope * 24.0 + pixel_intercept, 0, 1),
            }
            for name, prediction in values.items():
                predictions[name].append(prediction)
            rule_records.append({
                "series_key": key,
                "analysis_unit": row["analysis_unit"],
                "late_ratio": late_ratio,
                "exponential_factor": exponential_factor,
                "late_linear_factor": late_linear_factor,
                "global_linear_factor": global_linear_factor,
            })

    predicted = {name: np.stack(values).reshape(-1, 8, 8) for name, values in predictions.items()}
    predicted["frozen_numerical"] = numerical
    predicted["exponential_numerical_ensemble"] = 0.5 * (
        predicted["exponential_scaled_last"] + numerical
    )
    metrics = {name: metric_set(target, values, groups) for name, values in predicted.items()}
    comparisons = {}
    for name, values in predicted.items():
        if name == "frozen_numerical":
            continue
        differences = []
        for unit in np.unique(groups):
            selected = groups == unit
            differences.append(
                np.abs(values[selected] - target[selected]).mean()
                - np.abs(numerical[selected] - target[selected]).mean()
            )
        comparisons[f"{name}_minus_frozen_numerical"] = paired_summary(np.asarray(differences))
    primary = comparisons["exponential_scaled_last_minus_frozen_numerical"]
    summary = {
        "status": "complete_post_failure_exploratory_diagnostic",
        "series": len(series),
        "analysis_units": int(len(np.unique(groups))),
        "metrics": metrics,
        "comparisons": comparisons,
        "primary_fallback_improved": bool(primary["mean_difference"] < 0),
        "primary_fallback_cleared_0_01_margin": bool(primary["mean_difference"] <= -0.01),
        "protected_confirmation": False,
        "claim_supported": False,
        "interpretation": (
            "A deterministic causal prefix-shape fallback "
            + ("improved" if primary["mean_difference"] < 0 else "did not improve")
            + " on the previously examined HUVEC cohort. This is post-failure development evidence only; the "
            "original frozen learned-image transfer remains a negative result."
        ),
    }
    write(output / "rules.json", rule_records)
    write(output / "summary.json", summary)
    np.savez_compressed(output / "predictions.npz", target=target, groups=groups, **predicted)
    shutil.copy2(__file__, output / Path(__file__).name)
    artifacts = {
        str(path.relative_to(output)): digest(path)
        for path in sorted(output.rglob("*"))
        if path.is_file()
    }
    write(output / "receipt.json", {
        "status": summary["status"],
        "protocol_sha256": digest(output / "protocol.json"),
        "artifacts": artifacts,
        "claim_boundary": protocol["claim_boundary"],
    })
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
