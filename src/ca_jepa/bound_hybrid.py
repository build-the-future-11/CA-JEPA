"""Receipt-bound batch issuance for the historical SKOV-3 development contract.

This module does not admit a cohort or validate human annotations. It deliberately
rejects other clocks instead of silently reusing the historical feature mapping.
"""
from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path
from typing import Any
from zipfile import BadZipFile

import numpy as np

from .boundary_forecast import coarse_occupancy, forecast_boundary
from .image_residual import ResidualKernel

CONTRACT = "skov3_reference_masks_0_24_to_48_v1"
MODEL_HASHES = {
    "numerical_model.npz": "c4e2caf8e5419e51062acb9207e8137d798972871fa2f9fdb279177aba4658c5",
    "target_shape_anchor.npy": "33812d1244d5cd221c28f050e8a15ce76dae13bfbe02a8dd03ed53c3c1eafc04",
}


def digest(path):
    result = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def numerical_features(areas):
    """Exact retained 0/24/48 to 0/12/24 mapping, not a physical-time model."""
    areas = np.asarray(areas, dtype=float)
    if (areas.shape != (2,) or not np.isfinite(areas).all()
            or np.any((areas < 0) | (areas > 100)) or areas[0] <= 0):
        raise ValueError("Require two finite percentage areas and positive initial area")
    times = np.array([0., 12.])
    y = areas / areas[0]
    slope, intercept = np.polyfit(times, y, 1)
    history = np.interp(np.arange(13), times, y)
    forecast = max(0., slope * 24. + intercept)
    return np.r_[history, np.diff(history), np.zeros(3), 2., y[-1],
                 slope * 12., slope * 12., 0., forecast, forecast, len(times) / 13.]


def load_model(folder):
    folder = Path(folder)
    for name, expected in MODEL_HASHES.items():
        if digest(folder / name) != expected:
            raise ValueError(f"Changed frozen artifact: {name}")
    model = ResidualKernel.load(folder / "numerical_model.npz")
    anchor = np.load(folder / "target_shape_anchor.npy", allow_pickle=False)
    if model.image_weight != 0 or anchor.shape != (64,) or not np.isfinite(anchor).all():
        raise ValueError("Unexpected historical numerical model contract")
    return model, anchor


def predict(data, model, anchor):
    if set(data) != {"masks", "areas", "times", "future"}:
        raise ValueError("Require prefix-only arrays; targets and precomputed forecasts are forbidden")
    masks = np.asarray(data["masks"])
    times = np.asarray(data["times"])
    future = np.asarray(data["future"])
    if (masks.shape != (2, 256, 256) or times.shape != (2,)
            or not np.array_equal(times, [0., 24.]) or future.shape != () or future != 48.):
        raise ValueError("Only two 256x256 masks at 0/24 hours forecasting 48 hours are supported")
    features = numerical_features(data["areas"])
    boundary = coarse_occupancy(forecast_boundary(masks, data["areas"], times, 48., "erosion_linear"))
    numeric = np.clip(model.predict(features[None], np.zeros((1, 1)), anchor[None]), 0, 1).reshape(8, 8)
    if not np.isfinite(numeric).all():
        raise ValueError("Nonfinite numerical forecast")
    return {"numerical": numeric, "boundary": boundary, "hybrid": .5 * (numeric + boundary)}


def validate_manifest(manifest):
    if (not isinstance(manifest, dict) or set(manifest) != {"schema_version", "contract", "cases"}
            or type(manifest["schema_version"]) is not int or manifest["schema_version"] != 1
            or manifest["contract"] != CONTRACT):
        raise ValueError("Unknown or outcome-bearing manifest contract")
    cases = manifest["cases"]
    if not isinstance(cases, list) or not cases:
        raise ValueError("Require a nonempty case list")
    ids = set()
    for case in cases:
        if not isinstance(case, dict) or set(case) != {"case_id", "input_path", "input_sha256"}:
            raise ValueError("Invalid case fields")
        identifier = case["case_id"]
        if not isinstance(identifier, str) or not identifier.strip() or identifier in ids:
            raise ValueError("Require unique nonempty case IDs")
        ids.add(identifier)
        path = case["input_path"]
        if not isinstance(path, str) or not path or Path(path).is_absolute() or ".." in Path(path).parts:
            raise ValueError("Case input must be a relative path inside the manifest directory")
        value = case["input_sha256"]
        if not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
            raise ValueError("Require a lowercase SHA-256 input digest")
    return cases


def issue_batch(manifest_path, model_folder, output):
    """Retain per-case failures; refuse overwrite and never drop an admitted case."""
    manifest_path, output = Path(manifest_path), Path(output)
    output.mkdir(parents=True, exist_ok=False)
    receipt: dict[str, Any] = {"status": "failed_input_contract", "protected_confirmation": False,
               "annotation_validity_verified": False, "contract": CONTRACT,
               "model_artifacts": MODEL_HASHES, "cases": [], "complete": False}
    try:
        raw = manifest_path.read_bytes()
        receipt["manifest_sha256"] = hashlib.sha256(raw).hexdigest()
        cases = validate_manifest(json.loads(raw))
        model, anchor = load_model(model_folder)
        receipt["sources"] = {name: digest(Path(__file__).with_name(name)) for name in
                              ("bound_hybrid.py", "boundary_forecast.py", "image_residual.py")}
        for case in cases:
            row = {"case_id": case["case_id"], "input_sha256": case["input_sha256"], "status": "failed"}
            try:
                source = (manifest_path.parent / case["input_path"]).resolve()
                if not source.is_relative_to(manifest_path.parent.resolve()):
                    raise ValueError("Input symlink escapes manifest directory")
                payload = source.read_bytes()
                if hashlib.sha256(payload).hexdigest() != case["input_sha256"]:
                    raise ValueError("Changed prefix input")
                with np.load(io.BytesIO(payload), allow_pickle=False) as data:
                    values = predict(data, model, anchor)
                row.update(status="issued", predictions={key: value.tolist() for key, value in values.items()})
            except (ValueError, OSError, KeyError, TypeError, EOFError, BadZipFile) as error:
                row["error"] = f"{type(error).__name__}: {error}"
            receipt["cases"].append(row)
        receipt["complete"] = all(row["status"] == "issued" for row in receipt["cases"])
        receipt["status"] = "issued_experimental_batch" if receipt["complete"] else "failed_completeness"
    except (ValueError, OSError, KeyError, TypeError, EOFError, BadZipFile) as error:
        receipt["error"] = f"{type(error).__name__}: {error}"
    # An interrupted process leaves an incomplete directory; it is never reused.
    temporary = output / "receipt.json.pending"
    temporary.write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n")
    temporary.replace(output / "receipt.json")
    return receipt
