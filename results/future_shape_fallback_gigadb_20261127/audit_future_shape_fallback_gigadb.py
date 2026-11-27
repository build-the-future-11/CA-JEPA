#!/usr/bin/env python3
"""Check the fixed causal shape fallback on the original GigaDB development set."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import shutil

import numpy as np

from ca_jepa.image_residual import causal_shape_fallback, group_mae
from evaluate_external_future_shape import paired_summary, write
from run_future_shape_benchmark import iou


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def metrics(target: np.ndarray, prediction: np.ndarray, groups: np.ndarray) -> dict:
    return {
        "shape_mae": group_mae(target, prediction, groups),
        "threshold_iou": iou(target, prediction, groups),
        "coarse_area_mae": group_mae(target.mean((1, 2)), prediction.mean((1, 2)), groups),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, default=Path("results/future_shape_benchmark_20261127"))
    parser.add_argument("--anatomy-study", type=Path, default=Path("results/anatomy_rescue_v3_20261127"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    study = args.study.resolve()
    anatomy = args.anatomy_study.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)

    study_receipt = json.loads((study / "receipt.json").read_text())
    anatomy_receipt = json.loads((anatomy / "preparation_receipt.json").read_text())
    if study_receipt.get("status") != "completed" or anatomy_receipt.get("status") != "complete":
        raise ValueError("Development study inputs are incomplete")
    if digest(study / "predictions.json") != study_receipt["artifacts"]["predictions.json"]:
        raise ValueError("Retained development predictions changed")
    if digest(anatomy / "rows.json") != anatomy_receipt["rows_sha256"]:
        raise ValueError("Anatomy row binding changed")

    protocol = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "status": "frozen_before_fixed_fallback_scoring",
        "scope": "Post-HUVEC-fallback retrospective diagnostic on reused GigaDB development movies",
        "rules": [
            "exponential: last valid prefix coarse shape scaled by the nonincreasing interpolated 8-to-12 area ratio",
            "linear: last valid prefix coarse shape scaled by the corresponding nonincreasing linear area trend",
        ],
        "comparison": "Fixed rules versus retained repeated outer-fold numerical and learned-anatomy predictions",
        "fitting": "No fitting, tuning, or target-based rule selection",
        "claim_boundary": "Reused development data only; cannot provide confirmation or independent replication",
        "inputs": {
            "study_receipt_sha256": digest(study / "receipt.json"),
            "anatomy_receipt_sha256": digest(anatomy / "preparation_receipt.json"),
            "anatomy_features_sha256": digest(anatomy / "features.npz"),
        },
    }
    write(output / "protocol.json", protocol)

    rows = json.loads((anatomy / "rows.json").read_text())
    valid_rows = [row for row in rows if row["eligible"]]
    valid_indices = np.array([index for index, row in enumerate(rows) if row["eligible"]])
    with np.load(anatomy / "features.npz", allow_pickle=False) as data:
        numerical_features = data["numerical"][valid_indices].astype(float)
        groups = data["group_index"][valid_indices].astype(int)
        anatomy_shape = data["anatomy_shape"].astype(float)
    exponential, linear = [], []
    for index, row in enumerate(valid_rows):
        last_shape = anatomy_shape[groups[index], :64]
        prefix = np.stack([last_shape, last_shape])
        area = numerical_features[index, [8, 12]]
        target_time = float(row["target_time"])
        exponential.append(causal_shape_fallback(prefix, area, [8.0, 12.0], target_time))
        linear.append(causal_shape_fallback(prefix, area, [8.0, 12.0], target_time, mode="linear"))
    fixed = {
        "exponential_fallback": np.stack(exponential).reshape(-1, 8, 8),
        "linear_fallback": np.stack(linear).reshape(-1, 8, 8),
    }

    fold_records = json.loads((study / "folds.json").read_text())
    retained = json.loads((study / "predictions.json").read_text())
    repeated_target, repeated_groups = [], []
    repeated = {"numerical": [], "learned_image": [], "exponential_fallback": [], "linear_fallback": []}
    cursor = 0
    for record in fold_records:
        selected = np.isin(groups, record["heldout_groups"])
        count = int(selected.sum())
        block = retained[cursor:cursor + count]
        cursor += count
        kept_target = np.asarray([row["target"] for row in block]).reshape(-1, 8, 8)
        if [int(row["group_index"]) for row in block] != groups[selected].tolist():
            raise ValueError("Retained fold row order changed")
        repeated_target.append(kept_target)
        repeated_groups.append(groups[selected])
        repeated["numerical"].append(np.asarray([row["numerical_prediction"] for row in block]).reshape(-1, 8, 8))
        repeated["learned_image"].append(np.asarray([row["image_prediction"] for row in block]).reshape(-1, 8, 8))
        repeated["exponential_fallback"].append(fixed["exponential_fallback"][selected])
        repeated["linear_fallback"].append(fixed["linear_fallback"][selected])
    if cursor != len(retained):
        raise ValueError("Not all retained development predictions were consumed")
    target_all = np.concatenate(repeated_target)
    groups_all = np.concatenate(repeated_groups)
    predicted = {name: np.concatenate(values) for name, values in repeated.items()}
    score = {name: metrics(target_all, values, groups_all) for name, values in predicted.items()}
    comparisons = {}
    for name in ["exponential_fallback", "linear_fallback"]:
        differences = []
        for group in np.unique(groups_all):
            selected = groups_all == group
            differences.append(
                np.abs(predicted[name][selected] - target_all[selected]).mean()
                - np.abs(predicted["numerical"][selected] - target_all[selected]).mean()
            )
        comparisons[f"{name}_minus_numerical"] = paired_summary(np.asarray(differences))
    summary = {
        "status": "complete_reused_development_diagnostic",
        "eligible_forecasts_across_repeats": len(target_all),
        "movies": int(len(np.unique(groups_all))),
        "metrics": score,
        "comparisons": comparisons,
        "protected_confirmation": False,
        "claim_supported": False,
        "interpretation": (
            "The fixed causal fallback was checked against retained outer-fold predictions on reused GigaDB data. "
            "Together with the HUVEC diagnostic this measures robustness, not independent confirmation."
        ),
    }
    write(output / "summary.json", summary)
    np.savez_compressed(output / "predictions.npz", target=target_all, groups=groups_all, **predicted)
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
