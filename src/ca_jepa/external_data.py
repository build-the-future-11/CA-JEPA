"""Admission and integrity checks for external longitudinal image datasets.

The validator deliberately does not infer biological relationships from file
names.  Dataset-specific importers must supply those relationships explicitly.
"""
from __future__ import annotations

import csv
import hashlib
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable, Mapping


CANONICAL_FIELDS = (
    "dataset_id",
    "experiment_id",
    "plate_id",
    "well_id",
    "field_id",
    "movie_id",
    "frame_id",
    "cell_line",
    "condition",
    "treatment",
    "timestamp_hours",
    "image_path",
    "image_sha256",
    "pixel_size_um",
    "wound_area",
    "wound_mask_path",
    "quality_flag",
    "exclusion_reason",
    "split",
)

ALLOWED_SPLITS = {"development", "train", "validation", "test", "locked_test"}


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def read_manifest(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("Manifest has no header")
        missing = [field for field in CANONICAL_FIELDS if field not in reader.fieldnames]
        extra = [field for field in reader.fieldnames if field not in CANONICAL_FIELDS]
        if missing or extra:
            raise ValueError(f"Manifest schema mismatch: missing={missing}, extra={extra}")
        return [{key: (value or "").strip() for key, value in row.items()} for row in reader]


def write_manifest(path: Path, rows: Iterable[Mapping[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CANONICAL_FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in CANONICAL_FIELDS})


def _finite_nonnegative(value: str) -> bool:
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return False
    return math.isfinite(parsed) and parsed >= 0


def validate_manifest(rows: list[Mapping[str, str]], require_files: bool = False) -> dict[str, object]:
    errors: list[dict[str, object]] = []
    warnings: list[dict[str, object]] = []
    identities: dict[tuple[str, str, str], int] = {}
    paths: dict[str, int] = {}
    digests: dict[str, list[int]] = defaultdict(list)
    group_splits: dict[tuple[str, str, str, str], set[str]] = defaultdict(set)
    movie_splits: dict[tuple[str, str], set[str]] = defaultdict(set)
    movie_times: dict[tuple[str, str], dict[float, list[int]]] = defaultdict(lambda: defaultdict(list))
    split_counts: Counter[str] = Counter()
    dataset_counts: Counter[str] = Counter()

    def issue(target: list[dict[str, object]], row: int | None, code: str, detail: str) -> None:
        target.append({"row": row, "code": code, "detail": detail})

    for index, raw in enumerate(rows, start=2):
        row = {field: str(raw.get(field, "")).strip() for field in CANONICAL_FIELDS}
        for field in ("dataset_id", "experiment_id", "well_id", "movie_id", "frame_id", "timestamp_hours", "image_path", "split"):
            if not row[field]:
                issue(errors, index, "missing_required", field)

        split = row["split"]
        if split and split not in ALLOWED_SPLITS:
            issue(errors, index, "invalid_split", split)
        split_counts[split] += 1
        dataset_counts[row["dataset_id"]] += 1

        if row["timestamp_hours"] and not _finite_nonnegative(row["timestamp_hours"]):
            issue(errors, index, "invalid_timestamp", row["timestamp_hours"])
        elif row["timestamp_hours"]:
            movie_times[(row["dataset_id"], row["movie_id"])][float(row["timestamp_hours"])].append(index)

        for numeric in ("pixel_size_um", "wound_area"):
            if row[numeric] and not _finite_nonnegative(row[numeric]):
                issue(errors, index, f"invalid_{numeric}", row[numeric])

        identity = (row["dataset_id"], row["movie_id"], row["frame_id"])
        if identity in identities:
            issue(errors, index, "duplicate_frame_identity", f"first row {identities[identity]}")
        else:
            identities[identity] = index

        image_path = row["image_path"]
        if image_path in paths:
            issue(errors, index, "duplicate_image_path", f"first row {paths[image_path]}")
        else:
            paths[image_path] = index
        if require_files and image_path and not Path(image_path).is_file():
            issue(errors, index, "missing_image_file", image_path)

        digest = row["image_sha256"]
        if digest and (len(digest) != 64 or any(char not in "0123456789abcdefABCDEF" for char in digest)):
            issue(errors, index, "invalid_sha256", digest)
        elif digest:
            digests[digest.lower()].append(index)

        group = (row["dataset_id"], row["experiment_id"], row["plate_id"], row["well_id"])
        if split:
            group_splits[group].add(split)
            movie_splits[(row["dataset_id"], row["movie_id"])].add(split)

        if row["exclusion_reason"] and row["quality_flag"].lower() not in {"excluded", "failed", "invalid"}:
            issue(warnings, index, "exclusion_without_excluded_quality", row["quality_flag"])

    for group, splits in group_splits.items():
        if len(splits) > 1:
            issue(errors, None, "well_split_leakage", f"{group}: {sorted(splits)}")
    for movie, splits in movie_splits.items():
        if len(splits) > 1:
            issue(errors, None, "movie_split_leakage", f"{movie}: {sorted(splits)}")
    for movie, timestamps in movie_times.items():
        for timestamp, indices in timestamps.items():
            if len(indices) > 1:
                issue(warnings, None, "repeated_movie_timestamp", f"{movie} at {timestamp}: rows {indices}")
    for digest, indices in digests.items():
        if len(indices) > 1:
            issue(errors, None, "duplicate_image_content", f"{digest}: rows {indices}")

    return {
        "status": "admissible" if not errors else "rejected",
        "rows": len(rows),
        "datasets": dict(sorted(dataset_counts.items())),
        "splits": dict(sorted(split_counts.items())),
        "movies": len(movie_splits),
        "wells": len(group_splits),
        "errors": errors,
        "warnings": warnings,
    }
