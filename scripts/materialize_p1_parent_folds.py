#!/usr/bin/env python3
"""Materialize P1's source-attributed GigaDB parent manifest and folds.

The authoritative paper calls each of the 31 named movies an independent
experiment and maps every name to a cell-line/treatment condition.  This script
requires an exact match to that table, verifies every retained trajectory hash,
and allocates whole experiments without reading any outcome or model result.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from ca_jepa.biological import BiologicalUnit, validate_units, write_units


ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "configs/conference_ready/gigadb_parent_registry.json"
MANIFEST = ROOT / "data/public/processed_index_256/manifest.json"
DEFAULT_OUTPUT = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2"


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_sha256(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def source_rows(registry: dict) -> dict[str, dict[str, str]]:
    rows: dict[str, dict[str, str]] = {}
    for group in registry["experiments"]:
        for experiment_id in group["experiment_ids"]:
            if experiment_id in rows:
                raise ValueError(f"Duplicate source experiment: {experiment_id}")
            rows[experiment_id] = {
                "cell_line": group["cell_line"],
                "treatment": group["treatment"],
                "condition": group["local_condition"],
            }
    return rows


def balanced_assign(ids_by_condition: dict[str, list[str]], n_folds: int) -> list[list[str]]:
    """Outcome-blind, deterministic condition-stratified allocation."""
    folds: list[list[str]] = [[] for _ in range(n_folds)]
    for condition in sorted(ids_by_condition):
        condition_counts = [0] * n_folds
        for experiment_id in sorted(ids_by_condition[condition]):
            target = min(
                range(n_folds),
                key=lambda index: (condition_counts[index], len(folds[index]), index),
            )
            folds[target].append(experiment_id)
            condition_counts[target] += 1
    return [sorted(fold) for fold in folds]


def condition_counts(ids: list[str], conditions: dict[str, str]) -> dict[str, int]:
    counts = Counter(conditions[experiment_id] for experiment_id in ids)
    return dict(sorted(counts.items()))


def build_folds(experiment_ids: list[str], conditions: dict[str, str]) -> list[dict]:
    by_condition: dict[str, list[str]] = {}
    for experiment_id in experiment_ids:
        by_condition.setdefault(conditions[experiment_id], []).append(experiment_id)
    outer_tests = balanced_assign(by_condition, 5)
    result = []
    all_ids = set(experiment_ids)
    for outer_index, test_ids in enumerate(outer_tests):
        train_ids = sorted(all_ids - set(test_ids))
        inner_source: dict[str, list[str]] = {}
        for experiment_id in train_ids:
            inner_source.setdefault(conditions[experiment_id], []).append(experiment_id)
        inner_tests = balanced_assign(inner_source, 3)
        inner = []
        for inner_index, select_ids in enumerate(inner_tests):
            fit_ids = sorted(set(train_ids) - set(select_ids))
            inner.append(
                {
                    "inner_fold": inner_index,
                    "fit_experiment_ids": fit_ids,
                    "select_experiment_ids": select_ids,
                    "fit_condition_counts": condition_counts(fit_ids, conditions),
                    "select_condition_counts": condition_counts(select_ids, conditions),
                }
            )
        result.append(
            {
                "outer_fold": outer_index,
                "train_experiment_ids": train_ids,
                "test_experiment_ids": test_ids,
                "train_condition_counts": condition_counts(train_ids, conditions),
                "test_condition_counts": condition_counts(test_ids, conditions),
                "inner_folds": inner,
            }
        )
    return result


def verify_folds(folds: list[dict], experiment_ids: list[str]) -> None:
    expected = set(experiment_ids)
    seen_test: list[str] = []
    for fold in folds:
        train = set(fold["train_experiment_ids"])
        test = set(fold["test_experiment_ids"])
        if train & test or train | test != expected:
            raise ValueError(f"Invalid outer fold {fold['outer_fold']}")
        seen_test.extend(fold["test_experiment_ids"])
        for inner in fold["inner_folds"]:
            fit = set(inner["fit_experiment_ids"])
            select = set(inner["select_experiment_ids"])
            if fit & select or fit | select != train:
                raise ValueError(
                    f"Invalid inner fold {fold['outer_fold']}/{inner['inner_fold']}"
                )
    if Counter(seen_test) != Counter(experiment_ids):
        raise ValueError("Every parent must appear in exactly one outer test fold")


def materialize(output: Path) -> dict:
    registry = json.loads(REGISTRY.read_text())
    manifest = json.loads(MANIFEST.read_text())
    authoritative = source_rows(registry)
    local = {row["experiment_id"]: row for row in manifest["records"]}
    if len(local) != len(manifest["records"]):
        raise ValueError("Local manifest contains duplicate experiment ids")
    if set(local) != set(authoritative):
        missing = sorted(set(authoritative) - set(local))
        extra = sorted(set(local) - set(authoritative))
        raise ValueError(f"Source/local mismatch: missing={missing}, extra={extra}")

    units = []
    conditions: dict[str, str] = {}
    for experiment_id in sorted(authoritative):
        source = authoritative[experiment_id]
        row = local[experiment_id]
        if row["condition"] != source["condition"]:
            raise ValueError(
                f"Condition mismatch for {experiment_id}: "
                f"{row['condition']} != {source['condition']}"
            )
        trajectory = MANIFEST.parent / row["file"]
        digest = file_sha256(trajectory)
        if digest != row["sha256"]:
            raise ValueError(f"Trajectory digest mismatch: {experiment_id}")
        conditions[experiment_id] = source["condition"]
        units.append(
            BiologicalUnit(
                dataset_id="gigadb_100118",
                laboratory_id="tel_aviv_university_zaritsky_2015",
                experiment_id=experiment_id,
                animal_id="",
                plate_id="not_published_atomic_experiment",
                well_or_wound_id="not_published_atomic_experiment",
                field_id=experiment_id,
                frame_id="processed_trajectory_archive",
                timestamp_hours=None,
                cell_line=source["cell_line"],
                treatment=source["treatment"],
                modality="microscopy",
                image_path=str(trajectory.relative_to(ROOT)),
                image_sha256=digest,
                outcome_source=(
                    "Published ROI-derived gap-area trajectory in the hash-bound "
                    "GigaDB processed archive; missing labels remain masked"
                ),
                biological_parent_id=experiment_id,
                grouping_evidence=(
                    "Zaritsky et al. 2015, DOI 10.1186/s13742-015-0049-6, "
                    "independent-experiment statement and Table 2 experiment mapping"
                ),
                grouping_verified=True,
                task="scratch_closure",
                role="development",
                license_id="CC-BY-3.0",
                source_version="GigaDB 10.5524/100118 historical snapshot",
                acquisition_id=experiment_id,
                clock_unit="acquisition_index",
                acquisition_index=0.0,
            )
        )

    audit = validate_units(units, purpose="development", verify_files=True)
    if audit["status"] != "admitted" or audit["verified_parents"] != 31:
        raise ValueError(f"Parent admission failed: {audit}")
    folds = build_folds(sorted(authoritative), conditions)
    verify_folds(folds, sorted(authoritative))

    if output.exists():
        raise FileExistsError(f"Refusing to overwrite frozen output: {output}")
    output.mkdir(parents=True)
    manifest_sha256 = write_units(output / "biological_units.json", units)
    split_payload = {
        "schema_version": 1,
        "project": "P1",
        "task": "P1.01",
        "status": "passed",
        "purpose": "development",
        "parent_axis": "source-named independent experiment",
        "allocation_rule": (
            "sort conditions and experiment ids; within each condition assign to the "
            "fold with the fewest members of that condition, then the smallest total "
            "fold, then the lowest fold index"
        ),
        "outcome_blind": True,
        "experiment_count": len(authoritative),
        "outer_fold_count": 5,
        "inner_fold_count": 3,
        "folds": folds,
    }
    (output / "p1_splits.json").write_text(
        json.dumps(split_payload, indent=2, allow_nan=False) + "\n"
    )
    receipt = {
        "schema_version": 1,
        "task": "P1.01",
        "status": "passed",
        "claim_boundary": (
            "Verified independent-experiment grouping for the 31 exposed GigaDB "
            "development movies in the 256-pixel cache only; not confirmation evidence "
            "and not a physical-time audit."
        ),
        "input_resolution": [256, 256],
        "authoritative_source": registry["source"],
        "registry_sha256": file_sha256(REGISTRY),
        "local_manifest_sha256": file_sha256(MANIFEST),
        "biological_manifest_sha256": manifest_sha256,
        "p1_splits_sha256": file_sha256(output / "p1_splits.json"),
        "verified_parent_count": audit["verified_parents"],
        "unresolved_attributes": registry["admission"]["unavailable_attributes"],
        "unresolved_attribute_disposition": registry["admission"][
            "unavailable_attribute_policy"
        ],
        "clock_policy": registry["admission"]["clock_policy"],
        "confirmation_eligible": False,
        "fold_verification": {
            "outer_parent_overlap": 0,
            "inner_parent_overlap": 0,
            "each_parent_outer_test_count": 1,
            "allocation_uses_model_outcomes": False,
            "allocation_uses_endpoint_values": False,
        },
        "audit": audit,
        "content_binding_sha256": canonical_sha256(
            {
                "registry_sha256": file_sha256(REGISTRY),
                "local_manifest_sha256": file_sha256(MANIFEST),
                "biological_manifest_sha256": manifest_sha256,
                "p1_splits_sha256": file_sha256(output / "p1_splits.json"),
            }
        ),
    }
    (output / "receipt.json").write_text(
        json.dumps(receipt, indent=2, allow_nan=False) + "\n"
    )
    return receipt


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    receipt = materialize(args.output.resolve())
    print(
        json.dumps(
            {
                "status": receipt["status"],
                "verified_parent_count": receipt["verified_parent_count"],
                "content_binding_sha256": receipt["content_binding_sha256"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
