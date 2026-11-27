#!/usr/bin/env python3
"""Evaluate the frozen future-shape candidate on deposited HUVEC masks.

This is a retrospective cross-dataset transfer check.  The HUVEC/SKOV-3
deposit has already been used for scalar-area development, so this script must
not label its result as protected or independent confirmation.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import itertools
import json
from datetime import datetime, timezone
from pathlib import Path
import shutil
import zipfile

import numpy as np
from PIL import Image

from ca_jepa.image_residual import ResidualKernel, group_mae
from prepare_anatomy_rescue import descriptors, temporal_features
from run_future_shape_benchmark import iou


REFERENCE_SHA256 = "77b5c98f5cce4baabc3bfd6c15e89493d36dbf75c6c4e7b316f751f5c2194a53"
REFERENCE_MD5 = "09cbba0b949402fa0def17f6c387b4bd"
REFERENCE_BYTES = 66863647
TASK = "huvec_prefix_0_8_12_target_24"
TIMES = np.array([0.0, 8.0, 12.0])
MASK_PRIORITY = {
    "rois_corrected": 0,
    "rois_completion": 1,
    "rois_validation": 2,
    "rois_baselines": 3,
    "masks": 4,
}


def digest(path: Path, algorithm: str = "sha256") -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, algorithm).hexdigest()


def digest_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def write(path: Path, value) -> None:
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def coarse(mask: np.ndarray) -> np.ndarray:
    resized = Image.fromarray(mask.astype(np.uint8) * 255).resize((256, 256), Image.Resampling.NEAREST)
    values = (np.asarray(resized) > 127).astype(float)
    return values.reshape(8, 32, 8, 32).mean((1, 3)).ravel()


def numerical_features(area_percent: np.ndarray) -> np.ndarray:
    if area_percent.shape != (3,) or area_percent[0] <= 0:
        raise ValueError("A positive 0/8/12 area history is required")
    y = area_percent / area_percent[0]
    slope, intercept = np.polyfit(TIMES, y, 1)
    late_slope = (y[-1] - y[-2]) / (TIMES[-1] - TIMES[-2])
    history = np.interp(np.arange(13), TIMES, y)
    future = 24.0
    forecast = max(0.0, slope * future + intercept)
    return np.r_[
        history,
        np.diff(history),
        np.zeros(3),
        future / 12.0,
        y[-1],
        slope * 12.0,
        late_slope * 12.0,
        (late_slope - slope) * 12.0,
        forecast,
        max(0.0, y[-1] + late_slope * (future - TIMES[-1])),
        len(TIMES) / 13.0,
    ]


def mask_array(payload: bytes) -> np.ndarray:
    values = np.asarray(Image.open(io.BytesIO(payload)))
    if values.ndim != 2:
        raise ValueError("Reference wound masks must be two-dimensional")
    unique = np.unique(values)
    if not set(unique.tolist()).issubset({0, 1, 255}):
        raise ValueError(f"Reference wound mask is not binary: {unique.tolist()}")
    return values > 0


def mask_role(name: str) -> str | None:
    parts = Path(name).parts
    if len(parts) < 3 or parts[0] != "whst_output":
        return None
    return parts[1] if parts[1] in MASK_PRIORITY else None


def bind_reference_mask(archive: zipfile.ZipFile, names: list[str], row: dict) -> tuple[np.ndarray, dict]:
    prefix = row["whst_input_file"][:10]
    candidates = []
    for name in names:
        role = mask_role(name)
        if role is None or not name.endswith("_mask.png") or not Path(name).name.startswith(prefix):
            continue
        payload = archive.read(name)
        mask = mask_array(payload)
        area = float(mask.mean() * 100.0)
        candidates.append((abs(area - float(row["area_pct"])), MASK_PRIORITY[role], name, payload, mask, area))
    matched = [candidate for candidate in candidates if candidate[0] <= 0.002]
    if not matched:
        observed = [(name, area, error) for error, _, name, _, _, area in candidates]
        raise ValueError(f"No reference mask matches endpoint area for row {row['endpoint_row']}: {observed}")
    error, _, name, payload, mask, area = min(matched, key=lambda candidate: (candidate[1], candidate[0]))
    return mask, {
        "endpoint_row": int(row["endpoint_row"]),
        "series_key": row["series_key"],
        "analysis_unit": row["analysis_unit"],
        "timepoint_h": int(row["timepoint_h"]),
        "endpoint_area_percent": float(row["area_pct"]),
        "mask_area_percent": area,
        "absolute_area_difference_percent_points": error,
        "reference_role": mask_role(name),
        "archive_member": name,
        "mask_sha256": digest_bytes(payload),
    }


def metric_set(target: np.ndarray, prediction: np.ndarray, groups: np.ndarray) -> dict:
    return {
        "shape_mae": group_mae(target, prediction, groups),
        "threshold_iou": iou(target, prediction, groups),
        "coarse_area_mae": group_mae(target.mean((1, 2)), prediction.mean((1, 2)), groups),
    }


def paired_summary(differences: np.ndarray) -> dict:
    rng = np.random.default_rng(20261127)
    bootstrap = rng.choice(differences, (50000, len(differences)), replace=True).mean(1)
    observed = float(differences.mean())
    if len(differences) <= 20:
        sign_means = np.array([
            np.mean(differences * np.asarray(signs))
            for signs in itertools.product((-1.0, 1.0), repeat=len(differences))
        ])
        sign_flip_pvalue = float(np.mean(sign_means <= observed))
        sign_flip_method = "exact"
    else:
        sign_means = (rng.choice([-1.0, 1.0], (100000, len(differences))) * differences).mean(1)
        sign_flip_pvalue = float((1 + np.sum(sign_means <= observed)) / (1 + len(sign_means)))
        sign_flip_method = "100000_draw_monte_carlo"
    return {
        "mean_difference": observed,
        "descriptive_unit_bootstrap_interval95": np.quantile(bootstrap, [0.025, 0.975]).tolist(),
        "paired_sign_flip_pvalue_one_sided": sign_flip_pvalue,
        "paired_sign_flip_method": sign_flip_method,
        "analysis_units_improved": int(np.sum(differences < 0)),
        "analysis_units_harmed": int(np.sum(differences > 0)),
        "analysis_units_tied": int(np.sum(differences == 0)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--archive",
        type=Path,
        default=Path("/private/tmp/huvec_skov3_reference_standard_21779854.zip"),
    )
    parser.add_argument("--candidate", type=Path, default=Path("results/future_shape_candidate_20261127"))
    parser.add_argument("--endpoint-join", type=Path, default=Path("data_registry/huvec_skov3_endpoint_join.csv"))
    parser.add_argument("--admission-audit", type=Path, default=Path("data_registry/huvec_skov3_admission_audit.json"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    archive_path = args.archive.resolve()
    candidate = args.candidate.resolve()
    endpoint_join = args.endpoint_join.resolve()
    admission_audit = args.admission_audit.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)

    if archive_path.stat().st_size != REFERENCE_BYTES:
        raise ValueError("Reference-standard archive size changed")
    if digest(archive_path) != REFERENCE_SHA256 or digest(archive_path, "md5") != REFERENCE_MD5:
        raise ValueError("Reference-standard archive checksum changed")
    candidate_receipt = json.loads((candidate / "receipt.json").read_text())
    if candidate_receipt.get("status") != "verified_development_candidate_package":
        raise ValueError("Frozen candidate package is not verified")
    for name in ["image_model.npz", "numerical_model.npz", "target_shape_anchor.npy"]:
        if digest(candidate / name) != candidate_receipt["artifacts"][name]:
            raise ValueError(f"Frozen candidate artifact changed: {name}")

    protocol = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "status": "frozen_before_external_shape_scoring",
        "task": "Frozen GigaDB future-shape candidate transferred to deposited HUVEC 0/8/12-to-24 data",
        "cohort": TASK,
        "candidate_policy": "No model fitting, hyperparameter selection, recalibration, or endpoint exclusion on HUVEC outcomes",
        "reference_mask_policy": (
            "Match the deposited endpoint area to the deposited reference-standard mask by source MD5 prefix; "
            "prefer corrected, completion, validation, baseline-recovery, then unchanged automatic masks"
        ),
        "primary_comparison": "Image-plus-numerical frozen model minus matched frozen numerical model, analysis-unit-balanced shape MAE",
        "practical_margin": -0.01,
        "secondary_metrics": ["thresholded 8x8 IoU", "coarse predicted-area MAE"],
        "controls": ["first-prefix-mask repeated over time", "GigaDB training-mean anatomy", "cross-unit shuffled anatomy"],
        "uncertainty": "Descriptive analysis-unit bootstrap interval and exact paired sign-flip test",
        "known_status": (
            "Retrospective external transfer check only: this public HUVEC/SKOV-3 deposit was previously used for "
            "scalar-area development, the series share 11 acquisition units, and no blinded outcome custodian exists"
        ),
        "claim_boundary": "Cannot establish protected independent confirmation or a biological/clinical claim",
        "inputs": {
            "candidate_receipt_sha256": digest(candidate / "receipt.json"),
            "image_model_sha256": digest(candidate / "image_model.npz"),
            "numerical_model_sha256": digest(candidate / "numerical_model.npz"),
            "target_shape_anchor_sha256": digest(candidate / "target_shape_anchor.npy"),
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
    if set(by_series) != eligible or any(set(times) != {0, 8, 12, 24} for times in by_series.values()):
        raise ValueError("External task membership changed from the admission audit")

    features, static_features, numerical, targets, groups, bindings, series_records = [], [], [], [], [], [], []
    with zipfile.ZipFile(archive_path) as archive:
        bad = archive.testzip()
        if bad is not None:
            raise ValueError(f"Corrupt reference-standard archive member: {bad}")
        names = archive.namelist()
        for series_key in sorted(by_series):
            time_rows = by_series[series_key]
            masks = {}
            for time in [0, 8, 12, 24]:
                masks[time], binding = bind_reference_mask(archive, names, time_rows[time])
                bindings.append(binding)
            prefix_shapes = []
            for time in [0, 8, 12]:
                resized = np.asarray(
                    Image.fromarray(masks[time].astype(np.uint8) * 255).resize((256, 256), Image.Resampling.NEAREST)
                ) > 127
                shape, _ = descriptors(resized, resized.astype(float))
                prefix_shapes.append(shape)
            prefix_shapes = np.stack(prefix_shapes)
            features.append(temporal_features(prefix_shapes, TIMES))
            static_features.append(temporal_features(np.repeat(prefix_shapes[:1], 3, axis=0), TIMES))
            areas = np.array([float(time_rows[time]["area_pct"]) for time in [0, 8, 12]])
            numerical.append(numerical_features(areas))
            targets.append(coarse(masks[24]))
            groups.append(time_rows[0]["analysis_unit"])
            series_records.append({
                "series_key": series_key,
                "analysis_unit": time_rows[0]["analysis_unit"],
                "area_percent_0_8_12_24": [float(time_rows[time]["area_pct"]) for time in [0, 8, 12, 24]],
            })

    features = np.stack(features).astype(float)
    static_features = np.stack(static_features).astype(float)
    numerical = np.stack(numerical).astype(float)
    targets = np.stack(targets).reshape(-1, 8, 8)
    groups = np.asarray(groups)
    if len(features) != 15 or len(np.unique(groups)) != 11:
        raise ValueError("Expected 15 HUVEC series from 11 acquisition units")

    anchor_vector = np.load(candidate / "target_shape_anchor.npy", allow_pickle=False)
    anchor = np.broadcast_to(anchor_vector, (len(features), 64))
    image_model = ResidualKernel.load(candidate / "image_model.npz")
    numerical_model = ResidualKernel.load(candidate / "numerical_model.npz")
    predictions = {
        "image": np.clip(image_model.predict(numerical, features, anchor), 0, 1),
        "numerical": np.clip(numerical_model.predict(numerical, np.zeros((len(features), 1)), anchor), 0, 1),
        "static_image": np.clip(image_model.predict(numerical, static_features, anchor), 0, 1),
        "mean_image": np.clip(
            image_model.predict(numerical, np.broadcast_to(image_model.i_mean, features.shape), anchor), 0, 1
        ),
    }
    shift = next(
        shift for shift in range(1, len(groups))
        if np.all(groups != np.roll(groups, shift))
    )
    predictions["shuffled_image"] = np.clip(
        image_model.predict(numerical, np.roll(features, shift, axis=0), anchor), 0, 1
    )
    predicted = {name: values.reshape(-1, 8, 8) for name, values in predictions.items()}
    metrics = {name: metric_set(targets, values, groups) for name, values in predicted.items()}

    per_unit = {}
    for unit in np.unique(groups):
        selected = groups == unit
        per_unit[unit] = {
            name: float(np.abs(values[selected] - targets[selected]).mean())
            for name, values in predicted.items()
        }
    image_minus_numerical = np.array([row["image"] - row["numerical"] for row in per_unit.values()])
    image_minus_static = np.array([row["image"] - row["static_image"] for row in per_unit.values()])
    comparisons = {
        "image_minus_numerical": paired_summary(image_minus_numerical),
        "image_minus_static_image": paired_summary(image_minus_static),
    }
    practical_margin_met = comparisons["image_minus_numerical"]["mean_difference"] <= protocol["practical_margin"]
    summary = {
        "status": "complete_external_retrospective_transfer_check",
        "series": len(features),
        "analysis_units": int(len(np.unique(groups))),
        "cell_line": "HUVEC",
        "metrics": metrics,
        "comparisons": comparisons,
        "practical_margin_met": bool(practical_margin_met),
        "shuffled_unit_derangement_shift": shift,
        "per_analysis_unit_shape_mae": per_unit,
        "protected_confirmation": False,
        "claim_supported": False,
        "interpretation": (
            "The frozen cross-dataset image model "
            + ("cleared" if practical_margin_met else "did not clear")
            + " the predeclared 0.01 shape-MAE transfer margin. This remains retrospective development evidence "
            "because the public cohort was previously examined, has only 11 acquisition units, and lacks "
            "authoritative biological-parent independence and blinded outcome custody."
        ),
    }
    write(output / "mask_bindings.json", bindings)
    write(output / "series.json", series_records)
    write(output / "summary.json", summary)
    np.savez_compressed(
        output / "predictions.npz",
        target=targets,
        groups=groups,
        numerical_features=numerical,
        anatomy_features=features,
        **predicted,
    )
    shutil.copy2(__file__, output / Path(__file__).name)
    artifacts = {
        str(path.relative_to(output)): digest(path)
        for path in sorted(output.rglob("*"))
        if path.is_file()
    }
    write(output / "receipt.json", {
        "status": "complete_external_retrospective_transfer_check",
        "protocol_sha256": digest(output / "protocol.json"),
        "artifacts": artifacts,
        "reference_standard_sha256": REFERENCE_SHA256,
        "claim_boundary": summary["interpretation"],
    })
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
