#!/usr/bin/env python3
"""Audit P1 processed datasets independently of NPZ container bytes."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np


RECORD_METADATA = (
    "experiment_id",
    "specimen_id",
    "field_id",
    "condition",
    "source",
    "file",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_dataset_digest(directory: Path) -> dict[str, Any]:
    """Hash record metadata and uncompressed array content deterministically."""
    manifest_path = directory / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    records_value = manifest.get("records")
    if not isinstance(records_value, list):
        raise ValueError("Processed-data manifest must contain a records list")
    overall = hashlib.sha256()
    records = []
    seen = set()
    for raw_record in records_value:
        if not isinstance(raw_record, dict):
            raise TypeError("Processed-data record must be an object")
        metadata = {key: raw_record[key] for key in RECORD_METADATA}
        record_id = str(metadata["experiment_id"])
        if record_id in seen:
            raise ValueError(f"Duplicate processed-data experiment: {record_id}")
        seen.add(record_id)
        record_digest = hashlib.sha256()
        encoded = json.dumps(metadata, sort_keys=True, separators=(",", ":")).encode()
        record_digest.update(len(encoded).to_bytes(8, "big"))
        record_digest.update(encoded)
        npz_path = directory / str(metadata["file"])
        array_records = []
        with np.load(npz_path, allow_pickle=False) as arrays:
            for name in sorted(arrays.files):
                array = np.ascontiguousarray(arrays[name])
                header = json.dumps(
                    {
                        "name": name,
                        "dtype": array.dtype.str,
                        "shape": list(array.shape),
                    },
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode()
                payload = array.tobytes(order="C")
                record_digest.update(len(header).to_bytes(8, "big"))
                record_digest.update(header)
                record_digest.update(len(payload).to_bytes(8, "big"))
                record_digest.update(payload)
                array_records.append(
                    {
                        "name": name,
                        "dtype": array.dtype.str,
                        "shape": list(array.shape),
                        "content_sha256": hashlib.sha256(payload).hexdigest(),
                    }
                )
        digest = record_digest.hexdigest()
        overall.update(bytes.fromhex(digest))
        records.append(
            {
                **metadata,
                "npz_sha256": sha256(npz_path),
                "semantic_sha256": digest,
                "arrays": array_records,
            }
        )
    return {
        "schema_version": 1,
        "records": records,
        "record_count": len(records),
        "manifest_file_sha256": sha256(manifest_path),
        "semantic_dataset_sha256": overall.hexdigest(),
    }


def compare_diagnostics(
    reference: dict[str, Any], candidate: dict[str, Any]
) -> dict[str, Any]:
    """Return exact record and array differences between two diagnostics."""
    reference_records = {
        str(record["experiment_id"]): record for record in reference.get("records", [])
    }
    candidate_records = {
        str(record["experiment_id"]): record for record in candidate.get("records", [])
    }
    shared = sorted(reference_records.keys() & candidate_records.keys())
    record_differences = []
    for experiment_id in shared:
        expected = reference_records[experiment_id]
        observed = candidate_records[experiment_id]
        expected_arrays = {row["name"]: row for row in expected.get("arrays", [])}
        observed_arrays = {row["name"]: row for row in observed.get("arrays", [])}
        array_differences = []
        for name in sorted(expected_arrays.keys() | observed_arrays.keys()):
            before = expected_arrays.get(name)
            after = observed_arrays.get(name)
            if before != after:
                array_differences.append(
                    {"name": name, "reference": before, "candidate": after}
                )
        metadata_differences = {
            key: {"reference": expected.get(key), "candidate": observed.get(key)}
            for key in RECORD_METADATA
            if expected.get(key) != observed.get(key)
        }
        if expected.get("semantic_sha256") != observed.get(
            "semantic_sha256"
        ) or array_differences or metadata_differences:
            record_differences.append(
                {
                    "experiment_id": experiment_id,
                    "metadata_differences": metadata_differences,
                    "array_differences": array_differences,
                    "reference_semantic_sha256": expected.get("semantic_sha256"),
                    "candidate_semantic_sha256": observed.get("semantic_sha256"),
                }
            )
    semantic_match = (
        reference.get("semantic_dataset_sha256")
        == candidate.get("semantic_dataset_sha256")
        and not record_differences
        and reference_records.keys() == candidate_records.keys()
    )
    container_match = (
        reference.get("manifest_file_sha256")
        == candidate.get("manifest_file_sha256")
        and all(
            reference_records[key].get("npz_sha256")
            == candidate_records[key].get("npz_sha256")
            for key in shared
        )
        and reference_records.keys() == candidate_records.keys()
    )
    return {
        "schema_version": 1,
        "semantic_match": semantic_match,
        "container_match": container_match,
        "reference_semantic_dataset_sha256": reference.get(
            "semantic_dataset_sha256"
        ),
        "candidate_semantic_dataset_sha256": candidate.get(
            "semantic_dataset_sha256"
        ),
        "missing_experiment_ids": sorted(reference_records.keys() - candidate_records.keys()),
        "extra_experiment_ids": sorted(candidate_records.keys() - reference_records.keys()),
        "record_differences": record_differences,
        "amendment_eligible": semantic_match and not container_match,
        "truth_boundary": (
            "Container-only equality never overrides semantic differences. A portability "
            "amendment is eligible only when every record and array semantic hash matches."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    candidate = canonical_dataset_digest(args.dataset.resolve())
    result: dict[str, Any] = candidate
    if args.reference is not None:
        reference = json.loads(args.reference.read_text(encoding="utf-8"))
        result = {
            "comparison": compare_diagnostics(reference, candidate),
            "candidate": candidate,
        }
    rendered = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    main()
