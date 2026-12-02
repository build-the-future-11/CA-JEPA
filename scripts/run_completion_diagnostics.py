#!/usr/bin/env python3
"""Declared development stress tests; no refitting or protected outcomes."""
import argparse
import hashlib
import io
import json
import platform
import resource
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch
from PIL import Image

from ca_jepa.boundary_forecast import coarse_occupancy, forecast_boundary
from ca_jepa.image_residual import ResidualKernel
from ca_jepa.segmentation import CompactUNet, d4_predict, mask_quality_gate, normalize_microscopy, suppress_small_gap
from ca_jepa.shape_baselines import area_projection, prefix_features
from evaluate_external_future_shape import digest, metric_set, write
from evaluate_skov3_future_shape import numerical_features


def temporal_prediction(masks, areas, times, future, method):
    if method == "persistence":
        return coarse_occupancy(masks[-1])
    if method == "shape_damped":
        fraction = area_projection(areas, times, future, "damped")
        return coarse_occupancy(masks[-1]) * min(1, fraction / max(areas[-1] / 100, 1e-12))
    return coarse_occupancy(forecast_boundary(masks, areas, times, future, method))


def transform(image, variant):
    image = image.convert("L")
    if variant == "identity":
        return image
    if variant == "rotate90":
        return image.transpose(Image.Transpose.ROTATE_90)
    if variant in ("resolution64", "resolution96"):
        side = int(variant.removeprefix("resolution"))
        return image.resize((side, side), Image.Resampling.BILINEAR)
    x = np.asarray(image).astype(float)
    if variant == "gamma_0.7":
        x = 255 * (x / 255) ** 0.7
    elif variant == "illumination_gradient":
        x *= np.linspace(0.6, 1.4, x.shape[1])[None]
    elif variant == "crop_pad_10pct":
        h, w = x.shape
        y, z = max(1, h // 10), max(1, w // 10)
        inner = x[y:-y, z:-z].copy()
        x[:] = np.median(inner)
        x[y:-y, z:-z] = inner
    else:
        raise ValueError(variant)
    return Image.fromarray(np.uint8(np.clip(x, 0, 255)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    cache_path = Path("results/baseline_challenge_cache_20261201")
    receipt = json.loads((cache_path / "receipt.json").read_text())
    for name, expected in receipt["artifacts"].items():
        if digest(cache_path / name) != expected:
            raise ValueError("Changed cache")
    variants = ["identity", "gamma_0.7", "illumination_gradient", "resolution64", "resolution96", "rotate90", "crop_pad_10pct"]
    write(args.output / "protocol.json", {
        "created_utc": datetime.now(timezone.utc).isoformat(), "runner_sha256": digest(Path(__file__)),
        "cache_sha256": receipt["artifacts"]["cache.npz"], "scope": "Exposed development; no fitting, selection or confirmation",
        "timing": "Prefix gap 0.5x/1x/2x keeping last time and actual target fixed; stress of timing error, not newly measured horizons",
        "missing": "Remove previous prefix; two-observation methods must reject; persistence remains defined",
        "image_variants": variants, "image_scope": "All 12 causal SKOV-3 frames, six forecasts; no new biological sample",
        "area_diagnostic": "Compare automatic and reference prefix areas; no SKOV-3 calibration fitted",
        "failure": "Retain every rejected/invalid case; report conditional metrics and all-case error bounds",
        "runtime": "Single-thread current host; includes decode, D4 segmentation, QC and forecasts; excludes archive hashing and model loading",
    })
    with np.load(cache_path / "cache.npz", allow_pickle=False) as data:
        d = {k: data[k].copy() for k in data.files}
    methods = ["persistence", "shape_damped", "uniform_exponential", "erosion_linear"]
    temporal, missing = {}, []
    for scale in (0.5, 1.0, 2.0):
        predictions = {name: [] for name in methods}
        invariant_error = 0.0
        for i in range(len(d["groups"])):
            masks, areas, times, future = [d[k][i] for k in ("masks", "areas", "times", "future")]
            altered = np.array([times[-1] - (times[-1] - times[0]) * scale, times[-1]])
            for method in methods:
                predictions[method].append(temporal_prediction(masks, areas, altered, future, method))
            if scale == 1:
                original = predictions["erosion_linear"][-1]
                shifted = temporal_prediction(masks, areas, times * 60 + 17, future * 60 + 17, "erosion_linear")
                invariant_error = max(invariant_error, float(np.max(np.abs(original - shifted))))
                try:
                    forecast_boundary(masks[-1:], areas[-1:], times[-1:], future, "erosion_linear")
                except ValueError as error:
                    missing.append({"case": i, "disposition": "rejected", "reason": str(error)})
                else:
                    raise AssertionError("Missing prefix was accepted")
        temporal[str(scale)] = {domain: {method: metric_set(d["target"][use], np.stack(values)[use], d["groups"][use])
            for method, values in predictions.items()} for domain in np.unique(d["domains"])
            for use in [d["domains"] == domain]}
        if scale == 1:
            temporal["clock_affine_invariance_max_error"] = invariant_error
            temporal["observed_horizons"] = {domain: sorted(set(((d["future"] - d["times"][:, 1]) /
                np.diff(d["times"], axis=1)[:, 0])[d["domains"] == domain].tolist())) for domain in np.unique(d["domains"])}
        print(json.dumps({"timing_scale_done": scale}), flush=True)
    write(args.output / "temporal_stress.json", {"metrics": temporal, "missing_prefix": missing,
          "missing_persistence_available": len(missing), "claim": "No performance at unobserved horizons inferred"})
    features = np.stack([prefix_features(*[d[k][i] for k in ("masks", "areas", "times", "future")], image=False)
                         for i in range(len(d["groups"]))])
    source = d["domains"] != "SKOV3"
    low, high = features[source].min(0), features[source].max(0)
    mean, sd = features[source].mean(0), features[source].std(0).clip(1e-6)
    write(args.output / "transfer_diagnostic.json", {
        "feature_names": ["previous_area", "last_area", "relative_horizon", "linear_projected_area", "exponential_projected_area"],
        "source_min": low.tolist(), "source_max": high.tolist(), "source_mean": mean.tolist(), "source_sd": sd.tolist(),
        "skov3_features": features[~source].tolist(), "skov3_outside_source_range": ((features[~source] < low) | (features[~source] > high)).tolist(),
        "skov3_source_z_scores": ((features[~source] - mean) / sd).tolist(),
        "interpretation": "Source-fitted support diagnostics; failure correlation is descriptive, not causal explanation. No repair selected on target errors.",
    })
    checkpoint_path = Path("results/scratch_segmenter_v4_resolution_20261201/checkpoint.pt")
    ck_receipt = json.loads(checkpoint_path.with_name("receipt.json").read_text())
    if digest(checkpoint_path) != ck_receipt["checkpoint_sha256"]:
        raise ValueError("Changed segmenter")
    ck = torch.load(checkpoint_path, weights_only=True, map_location="cpu")
    model = CompactUNet(**ck["model_config"])
    model.load_state_dict(ck["model_state"]); model.eval()
    root = Path("results/raw_image_bridge_v4_20261201")
    raw_receipt = json.loads((root / "receipt.json").read_text())
    for name, expected in raw_receipt["artifacts"].items():
        if digest(root / name) != expected:
            raise ValueError("Changed raw bridge")
    frames = json.loads((root / "frames.json").read_text())
    raw_summary = json.loads((root / "summary.json").read_text())
    with np.load(root / "predictions.npz", allow_pickle=False) as saved:
        targets, groups, original_auto = [saved[k].copy() for k in ("target", "groups", "fully_automatic_hybrid")]
    candidate = Path("results/future_shape_candidate_20261127")
    bound = json.loads((candidate / "receipt.json").read_text())["artifacts"]
    for name in ("numerical_model.npz", "target_shape_anchor.npy"):
        if digest(candidate / name) != bound[name]:
            raise ValueError("Changed numerical comparator")
    numerical = ResidualKernel.load(candidate / "numerical_model.npz")
    anchor = np.load(candidate / "target_shape_anchor.npy", allow_pickle=False)
    archive_path = Path("data/external/source/huvec_skov3_21779854/dataset.zip")
    if digest(archive_path) != ck["archive_sha256"]:
        raise ValueError("Changed archive")
    image_results, identity_masks = {}, []
    with zipfile.ZipFile(archive_path) as archive:
        for variant in variants:
            forecasts, records, durations = [], [], []
            for index, case in enumerate(raw_summary["issued"]):
                started = time.perf_counter()
                masks, qualities = [], []
                for frame in [f for f in frames if f["case"] == case["case"]]:
                    payload = archive.read(frame["archive_member"])
                    if hashlib.sha256(payload).hexdigest() != frame["input_sha256"]:
                        raise ValueError("Changed frame")
                    image = transform(Image.open(io.BytesIO(payload)), variant).resize((ck["image_size"],) * 2, Image.Resampling.BILINEAR)
                    tensor = torch.from_numpy(normalize_microscopy(np.asarray(image)))[None, None]
                    with torch.no_grad():
                        probability, disagreement = d4_predict(model, tensor)
                    probability = suppress_small_gap(probability[0, 0].numpy(), threshold=ck["threshold"],
                        min_area_fraction=ck["postprocessing"]["min_gap_area_fraction"])
                    quality = mask_quality_gate(probability, threshold=ck["threshold"], disagreement=disagreement[0, 0].numpy(), **ck["quality"])
                    mask = Image.fromarray(np.uint8(probability >= ck["threshold"]) * 255).resize((256, 256), Image.Resampling.NEAREST)
                    if variant == "rotate90":
                        mask = mask.transpose(Image.Transpose.ROTATE_270)
                    masks.append(np.asarray(mask) > 127); qualities.append(quality)
                masks = np.stack(masks)
                areas = masks.mean((1, 2)) * 100
                complete = all(q["accepted"] for q in qualities) and areas[0] > 0
                prediction = np.full((8, 8), np.nan)
                if complete:
                    number = numerical.predict(numerical_features(areas)[None], np.zeros((1, 1)), anchor[None]).clip(0, 1).reshape(8, 8)
                    boundary = temporal_prediction(masks, areas, [0, 24], 48, "erosion_linear")
                    prediction = (number + boundary) / 2
                forecasts.append(prediction)
                durations.append(time.perf_counter() - started)
                records.append({"case": case["case"], "complete": bool(complete), "areas": areas.tolist(), "quality": qualities})
                if variant == "identity":
                    identity_masks.append(masks)
            predictions = np.stack(forecasts)
            valid = np.isfinite(predictions).all((1, 2))
            errors = np.abs(predictions[valid] - targets[valid]).mean((1, 2))
            image_results[variant] = {"cases": records, "complete": int(valid.sum()), "failed": int((~valid).sum()),
                "accepted_only": metric_set(targets[valid], predictions[valid], groups[valid]) if valid.any() else None,
                "all_case_error_bounds": [float(errors.sum() / len(valid)), float((errors.sum() + (~valid).sum()) / len(valid))],
                "seconds_per_case": durations, "warm_median_seconds": float(np.median(durations[1:])),
                "sequential_cases_per_second": float(len(valid) / sum(durations))}
            if variant == "identity":
                error = float(np.nanmax(np.abs(original_auto - predictions)))
                if error > 1e-6 or not valid.all():
                    raise ValueError(f"Identity replay mismatch: {error}")
                image_results[variant]["replay_max_error"] = error
            np.savez_compressed(args.output / (variant + ".npz"), predictions=predictions, valid=valid)
            print(json.dumps({"image_variant": variant, "complete": int(valid.sum())}), flush=True)
    cases = json.loads((cache_path / "cases.json").read_text())
    by_case = {row["case"]: i for i, row in enumerate(cases) if row["domain"] == "SKOV3"}
    prefix_errors = []
    for row, masks in zip(raw_summary["issued"], identity_masks):
        index = by_case[row["case"]]
        automatic = masks.mean((1, 2)) * 100
        prefix_errors.append({"case": row["case"], "reference_percent": d["areas"][index].tolist(),
                              "automatic_percent": automatic.tolist(), "error_percentage_points": (automatic - d["areas"][index]).tolist()})
    write(args.output / "area_error.json", {"cases": prefix_errors,
        "mae_percentage_points": float(np.abs([r["error_percentage_points"] for r in prefix_errors]).mean()),
        "calibration_fitted": False, "acceptable_error_established": False})
    write(args.output / "imaging_stress.json", image_results)
    write(args.output / "runtime.json", {"platform": platform.platform(), "python": platform.python_version(),
        "torch": torch.__version__, "threads": 1, "device": "cpu", "process_peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "rss_platform_units": "macOS bytes", "scope": "Current-host combined diagnostic process, not isolated deployment memory or independent-host benchmark",
        "checkpoint_sha256": digest(checkpoint_path), "cuda_available": torch.cuda.is_available()})
    write(args.output / "receipt.json", {"status": "completed_development_diagnostics", "protected_confirmation": False,
        "artifacts": {p.name: digest(p) for p in sorted(args.output.iterdir()) if p.is_file()}})


if __name__ == "__main__":
    main()
