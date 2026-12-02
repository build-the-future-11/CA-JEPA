#!/usr/bin/env python3
"""Build an auditable, compact prefix-mask cache without changing legacy studies."""
import argparse
import hashlib
import io
import json
import tarfile
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.io import loadmat

from evaluate_external_future_shape import REFERENCE_SHA256, digest, write


def resize(mask):
    return np.asarray(Image.fromarray(mask.astype(np.uint8) * 255).resize(
        (256, 256), Image.Resampling.NEAREST)) > 127


def check_receipt(folder, names):
    receipt = json.loads((folder / "receipt.json").read_text())
    for name in names:
        if digest(folder / name) != receipt["artifacts"][name]:
            raise ValueError(f"Changed source {folder / name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    arrays = {k: [] for k in ("masks", "areas", "times", "future", "target", "groups", "domains", "numerical")}
    cases, bindings = [], {}
    archive_path = Path("/private/tmp/huvec_skov3_reference_standard_21779854.zip")
    if digest(archive_path) != REFERENCE_SHA256:
        raise ValueError("Reference archive changed")
    bindings[str(archive_path)] = REFERENCE_SHA256
    for domain, folder, times, future, area_key in (
        ("HUVEC", "external_future_shape_20261127", [8, 12], 24, "area_percent_0_8_12_24"),
        ("SKOV3", "skov3_future_shape_transfer_20261127", [0, 24], 48, "area_percent_0_24_48"),
    ):
        study = Path("results") / folder
        check_receipt(study, ["series.json", "mask_bindings.json", "predictions.npz"])
        bindings[str(study / "receipt.json")] = digest(study / "receipt.json")
        records = json.loads((study / "series.json").read_text())
        lookup = {(b["series_key"], int(b["timepoint_h"])): b
                  for b in json.loads((study / "mask_bindings.json").read_text())}
        with zipfile.ZipFile(archive_path) as archive, np.load(study / "predictions.npz", allow_pickle=False) as retained:
            for i, row in enumerate(records):
                masks = []
                for time in times:
                    b = lookup[row["series_key"], time]
                    payload = archive.read(b["archive_member"])
                    if hashlib.sha256(payload).hexdigest() != b["mask_sha256"]:
                        raise ValueError("Prefix mask changed")
                    masks.append(resize(np.asarray(Image.open(io.BytesIO(payload))) > 0))
                if str(retained["groups"][i]) != row["analysis_unit"]:
                    raise ValueError("Series order mismatch")
                start = 1 if domain == "HUVEC" else 0
                values = dict(masks=np.stack(masks), areas=row[area_key][start:start + 2], times=times,
                              future=future, target=retained["target"][i], groups=domain + "::" + row["analysis_unit"],
                              domains=domain, numerical=retained["numerical" if domain == "HUVEC" else "frozen_numerical"][i])
                for key, value in values.items():
                    arrays[key].append(value)
                cases.append({"domain": domain, "case": row["series_key"], "group": values["groups"], "future": future})
    anatomy = Path("results/anatomy_rescue_v3_20261127")
    preparation = json.loads((anatomy / "preparation_receipt.json").read_text())
    if digest(anatomy / "rows.json") != preparation["rows_sha256"]:
        raise ValueError("Changed GigaDB rows")
    rows = [r for r in json.loads((anatomy / "rows.json").read_text()) if r["eligible"]]
    study = Path("results/future_shape_benchmark_20261127")
    check_receipt(study, ["predictions.json", "folds.json"])
    bindings[str(study / "receipt.json")] = digest(study / "receipt.json")
    repeated = json.loads((study / "predictions.json").read_text())
    folds = json.loads((study / "folds.json").read_text())
    grouped = {}
    cursor = 0
    for fold in folds:
        for row in [r for r in rows if r["group_index"] in fold["heldout_groups"]]:
            record = repeated[cursor]
            cursor += 1
            if record["group_index"] != row["group_index"]:
                raise ValueError("GigaDB repeated row mismatch")
            grouped.setdefault((row["group"], row["target_time"]), []).append(record)
    if cursor != len(repeated):
        raise ValueError("Unconsumed GigaDB predictions")
    manifest = json.loads(Path("data/public/processed_index_256/manifest.json").read_text())
    trajectory_map = {r["experiment_id"]: r for r in manifest["records"]}
    audit = json.loads(Path("data/public/processed_index_256/acquisition_audit.json").read_text())
    first = {r["movie_id"]: r["first_frame_index"] for r in audit["movies"]}
    for group in sorted({r["group"] for r in rows}):
        record = trajectory_map[group]
        path = Path("data/public/processed_index_256") / record["file"]
        if digest(path) != record["sha256"]:
            raise ValueError("Changed trajectory")
        with np.load(path, allow_pickle=False) as trajectory:
            t = trajectory["times"]
            valid = trajectory["target_mask"] & trajectory["image_mask"]
            times = [float(t[valid & (t <= cutoff)][-1]) for cutoff in (8, 12)]
        if times[0] >= times[1]:
            raise ValueError("Unavailable separated prefix observations")
        archive_path = Path("data/public/source") / (group + ".tar.gz")
        expected = preparation["source_archive_sha256"][str(archive_path)]
        if digest(archive_path) != expected:
            raise ValueError("Changed GigaDB raw archive")
        bindings[str(archive_path)] = expected
        wanted = {f"{group}/ROI/{int(first[group] + time):03d}_roi.mat": time for time in times}
        found = {}
        with tarfile.open(archive_path, "r|gz") as archive:
            for member in archive:
                if member.name in wanted:
                    roi = loadmat(io.BytesIO(archive.extractfile(member).read()))["ROI"]
                    if roi.ndim != 2 or not np.isin(roi, [0, 1]).all():
                        raise ValueError("Invalid GigaDB ROI")
                    found[wanted[member.name]] = resize(roi == 0)
                    if len(found) == 2:
                        break
        masks = np.stack([found[time] for time in times])
        for row in [r for r in rows if r["group"] == group]:
            records = grouped[group, row["target_time"]]
            if len(records) != 5 or not all(r["target"] == records[0]["target"] for r in records):
                raise ValueError("GigaDB repeat identity failure")
            values = dict(masks=masks, areas=masks.mean((1, 2)) * 100, times=times, future=row["target_time"],
                          target=np.array(records[0]["target"]).reshape(8, 8), groups="GigaDB::" + group,
                          domains="GigaDB", numerical=np.mean([r["numerical_prediction"] for r in records], axis=0).reshape(8, 8))
            for key, value in values.items():
                arrays[key].append(value)
            cases.append({"domain": "GigaDB", "case": group + "::" + str(row["target_time"]),
                          "group": values["groups"], "future": row["target_time"]})
        print(json.dumps({"prepared_group": group, "cases": len(cases)}), flush=True)
    np.savez_compressed(args.output / "cache.npz", **{k: np.asarray(v) for k, v in arrays.items()})
    write(args.output / "cases.json", cases)
    write(args.output / "receipt.json", {"status": "verified_development_cache", "cases": len(cases),
          "groups": len(set(arrays["groups"])), "inputs": bindings,
          "artifacts": {name: digest(args.output / name) for name in ("cache.npz", "cases.json")},
          "source_sha256": digest(Path(__file__)), "protected_confirmation": False,
          "limits": ["GigaDB times are acquisition indices, not verified hours",
                     "GigaDB areas use resized prefix ROI fractions, unlike retained interpolated area features",
                     "GigaDB numerical reference averages five historical held-out predictions per case",
                     "All cohorts exposed; acquisition grouping is not authoritative biological independence"]})


if __name__ == "__main__":
    main()
