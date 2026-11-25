#!/usr/bin/env python3
"""Freeze exploratory public-data partitions without reading outcome values.

Filename prefixes are acquisition proxies, not demonstrated biological replicates.
No model is trained and no missing dataset is replaced with synthetic data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_frozen(path, value):
    path = Path(path)
    text = json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if path.exists() and path.read_text() != text:
        raise FileExistsError(f"Frozen artifact differs: {path}; choose a new output directory")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def filename_prefix(group):
    match = re.fullmatch(r"(DKWH7|SN29|SN77)_L\d+", group)
    if not match:
        raise ValueError(f"Unrecognized public experiment identity: {group}")
    return match.group(1)


def allocate_development(groups, seed):
    groups = sorted(groups)
    if len(groups) < 8:
        raise ValueError("Too few remaining videos for four nonempty development roles")
    rng = np.random.default_rng(seed)
    rng.shuffle(groups)
    fractions = np.array([.50, .25, .125, .125])
    raw = fractions * len(groups)
    counts = np.floor(raw).astype(int)
    for i in np.argsort(-(raw - counts), kind="stable")[:len(groups) - sum(counts)]:
        counts[i] += 1
    if np.any(counts == 0):
        raise ValueError("Development role is empty")
    roles = {}
    start = 0
    for role, count in zip(("fit", "meta", "select", "calibration"), counts):
        roles[role] = sorted(groups[start:start + count])
        start += count
    return roles


def inspect_records(directory, manifest, cutoff, horizons, tolerance):
    rows = []
    identifiers = set()
    for record in manifest["records"]:
        group = record["experiment_id"]
        if group in identifiers:
            raise ValueError("This public protocol expects one trajectory record per video")
        identifiers.add(group)
        path = (directory / record["file"]).resolve()
        if not path.is_relative_to(directory.resolve()):
            raise ValueError("Dataset manifest path leaves dataset directory")
        digest = sha256(path)
        if digest != record["sha256"]:
            raise ValueError(f"Checksum mismatch: {path}")
        # Reading only clocks/masks keeps the allocation independent of outcomes.
        with np.load(path, allow_pickle=False) as data:
            times = np.asarray(data["times"], dtype=float)
            image_mask = np.asarray(data["image_mask"], dtype=bool)
            target_mask = np.asarray(data["target_mask"], dtype=bool)
        if times.ndim != 1 or len(times) < 2 or not np.isfinite(times).all() or not (np.diff(times) > 0).all():
            raise ValueError(f"Invalid observation clock for {group}")
        if image_mask.shape != times.shape or target_mask.shape != times.shape:
            raise ValueError(f"Invalid observation mask shape for {group}")
        future_matches = {str(h): int(np.sum(np.abs(times - h) <= tolerance)) for h in horizons}
        future_label_counts = {str(h): int(np.sum(target_mask & (np.abs(times - h) <= tolerance))) for h in horizons}
        rows.append({"group": group, "condition": record["condition"], "prefix_proxy": filename_prefix(group),
                     "source": record["source"], "file": record["file"], "sha256": digest,
                     "frames": len(times), "start_clock_value": float(times[0]), "end_clock_value": float(times[-1]),
                     "prefix_clock_positions": int(np.sum(times <= cutoff)),
                     "prefix_images": int(np.sum(image_mask & (times <= cutoff))),
                     "prefix_numeric_observations": int(np.sum(target_mask & (times <= cutoff))),
                     "fixed_checkpoint_matches": future_matches,
                     "fixed_checkpoint_eligible_labels": future_label_counts,
                     "clock_eligible": bool(np.any(times <= cutoff) and all(n == 1 for n in future_matches.values()))})
    return sorted(rows, key=lambda row: row["group"])


def build_protocol(rows, seed, manifest_sha256, cutoff, horizons, tolerance,
                   exclusions=None, expected_groups=None, clock_unit="physical_hours"):
    groups = {r["group"] for r in rows}
    conditions = sorted({r["condition"] for r in rows})
    prefixes = sorted({r["prefix_proxy"] for r in rows})
    exclusions = exclusions or []
    excluded = {r["group"] for r in exclusions}
    expected_groups = set(expected_groups) if expected_groups is not None else groups
    if len(rows) + len(exclusions) != 31 or len(conditions) != 6 or prefixes != ["DKWH7", "SN29", "SN77"]:
        raise ValueError("Public protocol requires all 31 videos accounted for, six retained conditions, and three filename prefixes")
    if groups & excluded or groups | excluded != expected_groups or len(expected_groups) != 31:
        raise ValueError("Every expected source must be admitted or explicitly excluded exactly once")
    by_group = {r["group"]: r for r in rows}
    folds = []
    for axis, values in (("condition", conditions), ("prefix_proxy", prefixes)):
        for index, held_out in enumerate(values):
            test = sorted(r["group"] for r in rows if r[axis] == held_out)
            roles = allocate_development(groups - set(test), seed + 100 * (axis == "prefix_proxy") + index)
            roles["test"] = test
            flattened = [g for role in roles.values() for g in role]
            if set(flattened) != groups or len(flattened) != len(groups):
                raise AssertionError("A fold does not partition the complete video population")
            development_prefixes = {by_group[g]["prefix_proxy"] for g in groups - set(test)}
            test_prefixes = {by_group[g]["prefix_proxy"] for g in test}
            calibration_count = len(roles["calibration"])
            label_counts = {role: {str(h): sum(by_group[g].get("fixed_checkpoint_eligible_labels", {}).get(str(h), 0)
                                                   for g in members) for h in horizons}
                            for role, members in roles.items()}
            folds.append({"name": f"{axis}_{index:02d}", "axis": axis, "held_out": held_out,
                          "splits": roles, "video_counts": {key: len(value) for key, value in roles.items()},
                          "eligible_labels_by_role_and_checkpoint": label_counts,
                          "test_checkpoints_with_no_eligible_labels": [str(h) for h in horizons if label_counts["test"][str(h)] == 0],
                          "endpoint_eligibility_warning": "A checkpoint with no reference labels is not evaluated; missing contours are not zero area or closure.",
                          "shared_test_development_prefixes": sorted(development_prefixes & test_prefixes),
                          "calibration_video_count": calibration_count,
                          "finite_90pct_group_conformal_possible_even_if_videos_independent": calibration_count >= 9,
                          "status": "exploratory_video_group_partition",
                          "independence_warning": "Video IDs are not established independent preparations. Four non-test roles may share acquisition-prefix proxies; this is not a fully batch-disjoint confirmatory design."})
    return {"schema_version": 2, "dataset_doi": "10.5524/100118", "dataset_manifest_sha256": manifest_sha256,
            "partition_seed": seed, "clock_unit": clock_unit, "cutoff": cutoff, "future_checkpoints": horizons,
            "clock_tolerance": tolerance, "rows": rows, "folds": folds,
            "expected_group_count": 31, "expected_groups": sorted(expected_groups), "exclusions": exclusions,
            "admitted_group_count": len(rows), "excluded_group_count": len(exclusions),
            "allocation_uses_outcome_values": False,
            "clock_audit_status": "eligible" if all(r["clock_eligible"] for r in rows) else "incomplete_clock_eligibility",
            "noneligible_clock_groups": [r["group"] for r in rows if not r["clock_eligible"]],
            "status": "frozen_reduced_development_protocol" if exclusions else "frozen_development_protocol",
            "claim_boundary": "Exploratory scratch-assay forecasting; no independent biomaterial confirmation or guaranteed coverage under condition shift."}


def explained_exclusions(rows, source_directory, acquisition_audit, allow_exclusions):
    """Missing downloads never qualify as scientifically explained exclusions."""
    metadata_path = source_directory / "gigadb_files.json"
    published = json.loads(metadata_path.read_text())["data"]["data"]
    expected = {r["file_name"].removesuffix(".tar.gz"): r for r in published if r["file_name"].endswith(".tar.gz")}
    if len(expected) != 31:
        raise ValueError("Published source inventory must identify exactly 31 movies")
    admitted = {r["group"] for r in rows}
    missing = set(expected) - admitted
    if admitted - set(expected):
        raise ValueError("Processed manifest contains unknown public movie identities")
    if not missing:
        return sorted(expected), []
    if not allow_exclusions:
        raise ValueError("Processed corpus is incomplete; explained parser exclusions require --allow-exclusions")
    audit = json.loads(acquisition_audit.read_text())
    failures = {r["movie_id"].removesuffix(".tar.gz"): r["reason"] for r in audit["failures"]}
    download_path = source_directory / "download_manifest.json"
    downloaded = json.loads(download_path.read_text())
    receipts = {r["file"].removesuffix(".tar.gz"): r for r in downloaded["files"]}
    exclusions = []
    for group in sorted(missing):
        reason = failures.get(group)
        if not reason or "unavailable or incomplete" in reason.lower():
            raise ValueError(f"Unexplained missing or incomplete archive cannot be excluded: {group}")
        receipt = receipts.get(group, {})
        archive = source_directory / expected[group]["file_name"]
        if receipt.get("status") != "downloaded" or not archive.is_file():
            raise ValueError(f"Excluded movie lacks a completed download: {group}")
        if archive.stat().st_size != expected[group]["file_size"] or sha256(archive) != receipt.get("sha256"):
            raise ValueError(f"Excluded movie fails archive verification: {group}")
        exclusions.append({"group": group, "reason": reason, "source_file": archive.name,
                           "source_bytes": archive.stat().st_size, "source_sha256": receipt["sha256"],
                           "published_condition": expected[group]["sample_id"],
                           "acquisition_audit_sha256": sha256(acquisition_audit),
                           "download_manifest_sha256": sha256(download_path)})
    return sorted(expected), exclusions


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="data/public/processed")
    parser.add_argument("--output", default="protocols/public")
    parser.add_argument("--seed", type=int, default=18112026)
    parser.add_argument("--clock-unit", choices=["physical_hours", "acquisition_index"], default="physical_hours")
    parser.add_argument("--cutoff", "--cutoff-hours", dest="cutoff", type=float, default=2.)
    parser.add_argument("--future-checkpoints", "--future-hours", dest="horizons", type=float, nargs="+", default=[5., 8., 10.])
    parser.add_argument("--tolerance", "--tolerance-hours", dest="tolerance", type=float, default=1e-4)
    parser.add_argument("--allow-exclusions", action="store_true")
    parser.add_argument("--source-directory")
    parser.add_argument("--acquisition-audit")
    args = parser.parse_args(argv)
    directory = Path(args.dataset)
    manifest_path = directory / "manifest.json"
    if not manifest_path.exists():
        print(json.dumps({"status": "not_frozen", "reason": "processed_dataset_missing", "dataset": str(directory)}))
        return 2
    if args.tolerance < 0 or not np.isfinite(args.cutoff) or not np.isfinite(args.horizons).all():
        raise ValueError("Clock parameters must be finite and tolerance nonnegative")
    if any(h <= args.cutoff for h in args.horizons) or not (np.diff(args.horizons) > 0).all():
        raise ValueError("Forecast checkpoints must increase strictly after the cutoff")
    manifest = json.loads(manifest_path.read_text())
    rows = inspect_records(directory, manifest, args.cutoff, args.horizons, args.tolerance)
    if args.clock_unit == "acquisition_index":
        for row in rows:
            with np.load(directory / row["file"], allow_pickle=False) as data:
                times = np.asarray(data["times"], float)
            if not np.allclose(times, np.arange(len(times)), rtol=0, atol=1e-6):
                raise ValueError(f"Acquisition-index data must retain contiguous slots from zero: {row['group']}")
    source_directory = Path(args.source_directory) if args.source_directory else directory.parent / "source"
    acquisition_audit = Path(args.acquisition_audit) if args.acquisition_audit else directory / "acquisition_audit.json"
    expected, exclusions = explained_exclusions(rows, source_directory, acquisition_audit, args.allow_exclusions)
    protocol = build_protocol(rows, args.seed, sha256(manifest_path), args.cutoff, args.horizons, args.tolerance,
                              exclusions, expected, args.clock_unit)
    output = Path(args.output)
    # The complete audit is written first; any changed rerun fails before splits mutate.
    write_frozen(output / "audit.json", protocol)
    for fold in protocol["folds"]:
        write_frozen(output / (fold["name"] + ".json"), fold["splits"])
    print(json.dumps({"status": protocol["status"], "folds": len(protocol["folds"]),
                      "clock_audit_status": protocol["clock_audit_status"], "output": str(output)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
