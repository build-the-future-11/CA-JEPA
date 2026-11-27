#!/usr/bin/env python3
"""No-retuning SKOV-3 transfer check for the frozen causal shape fallback."""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
import shutil
import zipfile

import numpy as np

from ca_jepa.image_residual import ResidualKernel, causal_shape_fallback
from evaluate_external_future_shape import (
    REFERENCE_BYTES,
    REFERENCE_MD5,
    REFERENCE_SHA256,
    bind_reference_mask,
    coarse,
    digest,
    metric_set,
    paired_summary,
    write,
)


TASK = "skov3_prefix_0_24_target_48"


def numerical_features(area_percent: np.ndarray) -> np.ndarray:
    """Map SKOV-3 0/24/48 hours to the frozen model's 0/12/24 clock."""
    if area_percent.shape != (2,) or area_percent[0] <= 0:
        raise ValueError("A positive 0/24-hour area history is required")
    times = np.array([0.0, 12.0])
    y = area_percent / area_percent[0]
    slope, intercept = np.polyfit(times, y, 1)
    history = np.interp(np.arange(13), times, y)
    future = 24.0
    forecast = max(0.0, slope * future + intercept)
    return np.r_[
        history,
        np.diff(history),
        np.zeros(3),
        future / 12.0,
        y[-1],
        slope * 12.0,
        slope * 12.0,
        0.0,
        forecast,
        forecast,
        len(times) / 13.0,
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--archive",
        type=Path,
        default=Path("/private/tmp/huvec_skov3_reference_standard_21779854.zip"),
    )
    parser.add_argument(
        "--fallback-candidate",
        type=Path,
        default=Path("results/future_shape_fallback_candidate_20261127"),
    )
    parser.add_argument(
        "--comparator-candidate",
        type=Path,
        default=Path("results/future_shape_candidate_20261127"),
    )
    parser.add_argument("--endpoint-join", type=Path, default=Path("data_registry/huvec_skov3_endpoint_join.csv"))
    parser.add_argument("--admission-audit", type=Path, default=Path("data_registry/huvec_skov3_admission_audit.json"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    archive_path = args.archive.resolve()
    fallback = args.fallback_candidate.resolve()
    comparator = args.comparator_candidate.resolve()
    endpoint_join = args.endpoint_join.resolve()
    admission_audit = args.admission_audit.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)

    if archive_path.stat().st_size != REFERENCE_BYTES:
        raise ValueError("Reference-standard archive size changed")
    if digest(archive_path) != REFERENCE_SHA256 or digest(archive_path, "md5") != REFERENCE_MD5:
        raise ValueError("Reference-standard archive checksum changed")
    fallback_receipt = json.loads((fallback / "receipt.json").read_text())
    comparator_receipt = json.loads((comparator / "receipt.json").read_text())
    if fallback_receipt.get("status") != "verified_frozen_development_candidate":
        raise ValueError("Fallback candidate is not frozen and verified")
    if comparator_receipt.get("status") != "verified_development_candidate_package":
        raise ValueError("Numerical comparator package is not verified")
    for name in ["numerical_model.npz", "target_shape_anchor.npy"]:
        if digest(comparator / name) != comparator_receipt["artifacts"][name]:
            raise ValueError(f"Frozen comparator artifact changed: {name}")

    protocol = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "status": "frozen_before_skov3_scoring",
        "task": "No-retuning transfer from frozen GigaDB/HUVEC development candidate to SKOV-3 0/24-to-48 hours",
        "cohort": TASK,
        "candidate": "causal_exponential_shape_fallback_v1",
        "clock_mapping": "SKOV-3 0/24/48 hours mapped to comparator coordinates 0/12/24; fallback uses physical 0/24/48 hours",
        "primary_comparison": "Fallback minus frozen numerical comparator, acquisition-unit-balanced 8x8 shape MAE",
        "candidate_policy": "No fitting, tuning, recalibration, rule selection, or endpoint exclusion after SKOV-3 outcome access",
        "reference_mask_policy": (
            "Match endpoint area to the deposited reference-standard mask by source MD5 prefix; "
            "prefer corrected, completion, validation, baseline-recovery, then unchanged automatic masks"
        ),
        "uncertainty": "Descriptive acquisition-unit bootstrap and exact paired sign-flip diagnostic",
        "known_status": (
            "Retrospective transfer development only: six acquisition units, previous scalar-area use of the public "
            "deposit, no authoritative biological-parent mapping, and no blinded outcome custodian"
        ),
        "claim_boundary": "Cannot establish protected independent confirmation or a biological/clinical claim",
        "inputs": {
            "fallback_receipt_sha256": digest(fallback / "receipt.json"),
            "comparator_receipt_sha256": digest(comparator / "receipt.json"),
            "reference_standard_sha256": REFERENCE_SHA256,
            "endpoint_join_sha256": digest(endpoint_join),
            "admission_audit_sha256": digest(admission_audit),
        },
    }
    write(output / "protocol.json", protocol)

    audit = json.loads(admission_audit.read_text())
    eligible = set(audit["endpoint_join"]["fully_image_linked_forecast_eligibility"][TASK]["series_keys"])
    with endpoint_join.open(newline="") as stream:
        all_rows = list(csv.DictReader(stream))
    rows = [row for row in all_rows if row["series_key"] in eligible and row["join_status"] == "joined"]
    by_series = {}
    for row in rows:
        by_series.setdefault(row["series_key"], {})[int(row["timepoint_h"])] = row
    if set(by_series) != eligible or any(set(times) != {0, 24, 48} for times in by_series.values()):
        raise ValueError("SKOV-3 task membership changed from the admission audit")

    features, targets, fallback_predictions, last_predictions, groups, bindings, series_records = [], [], [], [], [], [], []
    with zipfile.ZipFile(archive_path) as archive:
        bad = archive.testzip()
        if bad is not None:
            raise ValueError(f"Corrupt reference-standard archive member: {bad}")
        names = archive.namelist()
        for series_key in sorted(by_series):
            time_rows = by_series[series_key]
            masks = {}
            for time in [0, 24, 48]:
                masks[time], binding = bind_reference_mask(archive, names, time_rows[time])
                bindings.append(binding)
            prefix = np.stack([coarse(masks[0]), coarse(masks[24])])
            areas = np.array([float(time_rows[time]["area_pct"]) for time in [0, 24]])
            features.append(numerical_features(areas))
            fallback_predictions.append(causal_shape_fallback(prefix, areas, [0.0, 24.0], 48.0))
            last_predictions.append(prefix[-1])
            targets.append(coarse(masks[48]))
            groups.append(time_rows[0]["analysis_unit"])
            series_records.append({
                "series_key": series_key,
                "analysis_unit": time_rows[0]["analysis_unit"],
                "area_percent_0_24_48": [float(time_rows[time]["area_pct"]) for time in [0, 24, 48]],
            })

    features = np.stack(features).astype(float)
    targets = np.stack(targets).reshape(-1, 8, 8)
    fallback_predictions = np.stack(fallback_predictions).reshape(-1, 8, 8)
    last_predictions = np.stack(last_predictions).reshape(-1, 8, 8)
    groups = np.asarray(groups)
    if len(features) != 6 or len(np.unique(groups)) != 6:
        raise ValueError("Expected six SKOV-3 series from six acquisition units")
    model = ResidualKernel.load(comparator / "numerical_model.npz")
    anchor_vector = np.load(comparator / "target_shape_anchor.npy", allow_pickle=False)
    anchor = np.broadcast_to(anchor_vector, (len(features), 64))
    numerical = np.clip(model.predict(features, np.zeros((len(features), 1)), anchor), 0, 1).reshape(-1, 8, 8)
    predicted = {
        "fallback": fallback_predictions,
        "frozen_numerical": numerical,
        "last_prefix_shape": last_predictions,
    }
    metrics = {name: metric_set(targets, values, groups) for name, values in predicted.items()}
    per_unit = {}
    for unit in np.unique(groups):
        selected = groups == unit
        per_unit[unit] = {
            name: float(np.abs(values[selected] - targets[selected]).mean())
            for name, values in predicted.items()
        }
    differences = np.array([row["fallback"] - row["frozen_numerical"] for row in per_unit.values()])
    comparison = paired_summary(differences)
    summary = {
        "status": "complete_skov3_no_retuning_transfer_check",
        "series": len(features),
        "analysis_units": int(len(np.unique(groups))),
        "cell_line": "SKOV-3",
        "metrics": metrics,
        "comparison": {"fallback_minus_frozen_numerical": comparison},
        "per_analysis_unit_shape_mae": per_unit,
        "protected_confirmation": False,
        "claim_supported": False,
        "interpretation": (
            "The frozen causal fallback "
            + ("improved" if comparison["mean_difference"] < 0 else "did not improve")
            + " relative to the frozen numerical comparator in the six-unit SKOV-3 transfer check. "
            "The tiny retrospective cohort is development evidence only."
        ),
    }
    write(output / "mask_bindings.json", bindings)
    write(output / "series.json", series_records)
    write(output / "summary.json", summary)
    np.savez_compressed(output / "predictions.npz", target=targets, groups=groups, **predicted)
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
        "reference_standard_sha256": REFERENCE_SHA256,
        "claim_boundary": protocol["claim_boundary"],
    })
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
