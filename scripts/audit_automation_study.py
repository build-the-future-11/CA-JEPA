#!/usr/bin/env python3
"""Recompute completed raw-study metrics from bound masks and forecast arrays."""
import argparse
import json
import io
import zipfile
from pathlib import Path

import numpy as np
import torch
from PIL import Image

from ca_jepa.automated_forecast import AutomatedForecaster
from ca_jepa.segmentation import binary_mask_metrics, grouped_mean
from ca_jepa.shape_audit_metrics import shape_diagnostics
from evaluate_external_future_shape import digest, write
from train_scratch_segmenter import load_manifest


def check(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-archive", type=Path, default=Path("data/external/source/huvec_skov3_21779854/dataset.zip"))
    args = parser.parse_args()
    torch.set_num_threads(1)
    study = Path("results/raw_automation_mps_20261203")
    evaluation = Path("results/raw_automation_evaluation_20261203")
    summary = json.loads((study / "summary.json").read_text())
    protocol = json.loads((study / "protocol.json").read_text())
    for path, expected_hash in protocol["source_hashes"].items():
        check(digest(study / Path(path).name) == expected_hash, "Changed executed-source snapshot")
    split = json.loads((study / "splits.json").read_text())
    rows = load_manifest(Path("data_registry/huvec_skov3_segmentation_manifest.csv"))
    train, valid, transfer = [set(split[k]) for k in ("training", "validation", "transfer")]
    check(not train & valid and not train & transfer and not valid & transfer, "Row leakage")
    check(train | valid | transfer == set(range(len(rows))), "Unaccounted source/transfer frames")
    check({rows[i]["movie_id"] for i in train}.isdisjoint({rows[i]["movie_id"] for i in valid}), "Acquisition leakage")
    check(all(rows[i]["cell_line"] == "HUVEC" for i in train | valid), "Target domain entered fitting")
    check(all(rows[i]["cell_line"] == "SKOV-3" for i in transfer), "Unexpected transfer domain")
    check(summary["completed_fits"] == summary["declared_fits"] == 12, "Incomplete fit matrix")
    expected = {(seed, r, a) for seed in (11, 23, 37) for r in (False, True) for a in (False, True)}
    actual = {(r["seed"], r["robust"], r["area"]) for r in summary["fits"]}
    check(expected == actual, "Factor/seed matrix differs from declaration")
    cache_path = Path("results/raw_automation_cache_20261203")
    cache_receipt = json.loads((cache_path / "receipt.json").read_text())
    check(digest(cache_path / "images.npz") == cache_receipt["cache_sha256"], "Changed target cache")
    with np.load(cache_path / "images.npz", allow_pickle=False) as data:
        masks = data["masks"][:, 0]
    verified = 0
    for fit in summary["fits"]:
        folder = study / fit["fit"]
        receipt = json.loads((folder / "receipt.json").read_text())
        for path, expected_hash in receipt["artifacts"].items():
            check(digest(folder / path) == expected_hash, "Changed fit artifact")
            verified += 1
        history = json.loads((folder / "history.json").read_text())
        check(len(history) == protocol["epochs"], "Incomplete training budget")
        check(all(r["gradient_norm_min"] > 0 and np.isfinite(r["gradient_norm_max"]) for r in history), "Invalid training gradient")
        best = min(history, key=lambda r: r["acquisition_validation_objective"])
        check(best["epoch"] == fit["selected_epoch"], "Wrong checkpoint selection")
        selection = json.loads((folder / "selection.json").read_text())
        check(len(selection["trials"]) == 12, "Unexpected source threshold grid")
        chosen = min(selection["trials"], key=lambda t: (t["objective"], t["minimum"], t["threshold"]))
        check(chosen == selection["choice"], "Wrong source threshold selection")
        for role in ("source_validation", "skov3_transfer"):
            records = json.loads((folder / f"{role}.json").read_text())
            with np.load(folder / f"{role}.npz", allow_pickle=False) as data:
                indices, predicted = data["indices"], data["masks"]
            check(set(indices.tolist()) == (valid if role == "source_validation" else transfer), "Missing/duplicate prediction rows")
            check(len(indices) == len(set(indices.tolist())), "Duplicated scored image")
            scores = [binary_mask_metrics(p, masks[i], threshold=.5)["dice"] for p, i in zip(predicted, indices)]
            groups = [rows[i]["movie_id"] for i in indices]
            mae = [float(abs(p.mean() - masks[i].mean())) for p, i in zip(predicted, indices)]
            check(np.isclose(grouped_mean(scores, groups), fit["reports"][role]["group_mean_dice"], atol=1e-12, rtol=0), "Dice mismatch")
            check(np.isclose(grouped_mean(mae, groups), fit["reports"][role]["group_area_mae"], atol=1e-12, rtol=0), "Area mismatch")
            check([r["frame"] for r in records] == [rows[i]["frame_id"] for i in indices], "Frame identity mismatch")
    receipt = json.loads((evaluation / "receipt.json").read_text())
    for path, expected_hash in receipt["artifacts"].items():
        check(digest(evaluation / path) == expected_hash, "Changed evaluation artifact")
        verified += 1
    results = json.loads((evaluation / "summary.json").read_text())
    forecast_arrays = 0
    bbbc_masks = 0
    production_replays = 0
    bbbc = Path("data_registry/bbbc019_automation_20261203")
    b_rows = json.loads((bbbc / "manifest.json").read_text())
    with np.load(bbbc / "cache.npz", allow_pickle=False) as data:
        b_target, b_alternate = data["masks"], data["alternatives"]
    bindings = json.loads((evaluation / "prefix_bindings.json").read_text())
    raw_images = []
    with zipfile.ZipFile(args.raw_archive) as archive:
        for binding in bindings:
            payload = archive.read(binding["member"])
            import hashlib
            check(hashlib.sha256(payload).hexdigest() == binding["sha256"], "Changed replay image")
            raw_images.append(Image.open(io.BytesIO(payload)).copy())
    for model, report in results.items():
        records = json.loads((evaluation / model / "bbbc_rows.json").read_text())
        with np.load(evaluation / model / "bbbc_masks.npz", allow_pickle=False) as data:
            predicted = data["masks"]
        check(len(predicted) == len(records) == len(b_rows) == 56, "Dropped BBBC image")
        for i, (pred, row) in enumerate(zip(predicted, records)):
            check(row["image"] == b_rows[i]["image"], "BBBC identity mismatch")
            check(binary_mask_metrics(pred, b_target[i], threshold=.5)["dice"] == row["dice"], "BBBC Dice mismatch")
            check(float(pred.mean() - b_target[i].mean()) == row["area_error"], "BBBC area mismatch")
            alternate = binary_mask_metrics(pred, b_alternate[i], threshold=.5)["dice"] if b_rows[i]["reannotation"] else None
            check(alternate == row["alternate_dice"], "Alternate annotation mismatch")
            bbbc_masks += 1
        for variant, arms in report["forecast"].items():
            with np.load(evaluation / model / f"{variant}.npz", allow_pickle=False) as data:
                for arm, retained in arms.items():
                    recomputed = shape_diagnostics(data[arm], data["target"], data["groups"])
                    check(recomputed == retained, "Forecast diagnostics mismatch")
                    check(retained["admitted_cases"] == 6, "Dropped admitted forecast")
                    forecast_arrays += 1
        folder = Path("results") / model if model.startswith("scratch_segmenter") else study / model
        api = AutomatedForecaster(folder / "checkpoint.pt", expected_sha256=report["checkpoint_sha256"])
        with np.load(evaluation / model / "identity.npz", allow_pickle=False) as data:
            expected_predictions = data["automatic_front"]
        for i, expected_prediction in enumerate(expected_predictions):
            actual = api.predict(raw_images[2*i:2*i+2], [0, 24], 48)
            if np.isfinite(expected_prediction).all():
                check(actual["status"] == "issued_experimental", "API/evaluator issuance mismatch")
                check(np.allclose(actual["prediction"], expected_prediction, atol=1e-12, rtol=0), "API/evaluator forecast mismatch")
            else:
                check(actual["status"] == "rejected", "API/evaluator rejection mismatch")
            production_replays += 1
    result = {"status": "passed", "verified_artifacts": verified, "completed_fits": 12,
              "segmentation_masks_recomputed": 12 * (len(valid) + len(transfer)),
              "forecast_arrays_recomputed": forecast_arrays, "source_training_images": len(train),
              "bbbc_masks_recomputed": bbbc_masks, "raw_api_replays": production_replays,
              "executed_source_snapshots_verified": len(protocol["source_hashes"]),
              "source_validation_images": len(valid), "transfer_images": len(transfer),
              "source_selection_verified": True, "protected_confirmation": False,
              "independent_host": False, "source_sha256": digest(Path(__file__))}
    write(Path("results/automation_closeout_20261203/audit.json"), result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
