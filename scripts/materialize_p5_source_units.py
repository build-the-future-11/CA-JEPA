#!/usr/bin/env python3
"""Materialize P5 physical segmentation units from the pinned v3 source map."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_BLOB_SHA = "b9df7b91ec444a1fd42f32cc731da142091d5e73"
EXPECTED_ROWS = 1369
EXPECTED_ACTIVE_ROWS = 1363
EXPECTED_ACTIVE_UNITS = 152
EXPECTED_LINE_COUNTS = {"HUVEC": 1030, "SKOV": 333}
EXPECTED_UNIT_COUNTS = {"HUVEC": 128, "SKOV": 24}
DEFAULT_OUTPUT = ROOT / "data_registry/huvec_skov3_v3_physical_units_20261212.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_blob_sha1(path: Path) -> str:
    payload = path.read_bytes()
    return hashlib.sha1(  # noqa: S324 - Git object identity, not a security digest
        f"blob {len(payload)}\0".encode() + payload,
        usedforsecurity=False,
    ).hexdigest()


def materialize(mapping: Path, output: Path) -> dict[str, Any]:
    if git_blob_sha1(mapping) != EXPECTED_BLOB_SHA:
        raise ValueError("P5 source mapping does not match the pinned Git blob")
    with mapping.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    required = {
        "linha_celular",
        "excluida",
        "unidade_v3",
        "partition_v3",
        "estrato",
    }
    if len(rows) != EXPECTED_ROWS or not rows or not required.issubset(rows[0]):
        raise ValueError("P5 source mapping schema or row count changed")
    active = [row for row in rows if not row["excluida"].strip()]
    if len(active) != EXPECTED_ACTIVE_ROWS:
        raise ValueError("P5 active source row count changed")
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    line_counts: dict[str, int] = defaultdict(int)
    for row in active:
        unit = row["unidade_v3"].strip()
        line = row["linha_celular"].strip()
        partition = row["partition_v3"].strip()
        if not unit or line not in EXPECTED_LINE_COUNTS or partition not in {"train", "val", "test"}:
            raise ValueError("P5 source mapping has an incomplete active unit")
        grouped[unit].append(row)
        line_counts[line] += 1
    units = []
    unit_counts: dict[str, int] = defaultdict(int)
    for unit_id, unit_rows in sorted(grouped.items()):
        lines = {row["linha_celular"].strip() for row in unit_rows}
        partitions = {row["partition_v3"].strip() for row in unit_rows}
        strata = sorted({row["estrato"].strip() for row in unit_rows if row["estrato"].strip()})
        if len(lines) != 1 or len(partitions) != 1:
            raise ValueError(f"P5 physical unit crosses line or partition: {unit_id}")
        line = next(iter(lines))
        unit_counts[line] += 1
        units.append(
            {
                "unit_id": unit_id,
                "cell_line_label": line,
                "source_partition": next(iter(partitions)),
                "source_strata": strata,
                "active_image_count": len(unit_rows),
            }
        )
    if len(units) != EXPECTED_ACTIVE_UNITS:
        raise ValueError("P5 active physical-unit count changed")
    if dict(line_counts) != EXPECTED_LINE_COUNTS or dict(unit_counts) != EXPECTED_UNIT_COUNTS:
        raise ValueError("P5 source line or unit counts changed")
    registry: dict[str, Any] = {
        "schema_version": 1,
        "status": "verified_physical_unit_registry",
        "created_date": "2026-12-12",
        "dataset_id": "huvec_skov3_23453791_v3",
        "source": {
            "repository": "https://github.com/nykemariotto/scratch-assay-segmentation",
            "commit": "56e0ec660e9eee02c868b79a0d0dff8e84cc7ad8",
            "path": "data/mapping_dataset_v3_poco.csv",
            "git_blob_sha1": EXPECTED_BLOB_SHA,
            "file_sha256": sha256(mapping),
            "license": "CC BY 4.0",
        },
        "counts": {
            "mapping_rows": len(rows),
            "active_rows": len(active),
            "active_physical_units": len(units),
            "active_rows_by_source_label": dict(sorted(line_counts.items())),
            "active_units_by_source_label": dict(sorted(unit_counts.items())),
            "partition_crossing_units": 0,
        },
        "units": units,
        "claim_boundary": (
            "The pinned source establishes conservative physical-unit grouping for exposed "
            "segmentation development. It does not establish independent biological preparations."
        ),
        "source_caveats": [
            "Nineteen repeated EA.hy926 well labels from two raw-export batches are conservatively merged.",
            "Three SKOV-3 validation images have a published well-assignment ambiguity; source test is unaffected.",
            "Physical wells are not verified biological preparation identifiers.",
        ],
    }
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite P5 source registry: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return registry


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mapping", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    result = materialize(args.mapping.resolve(), args.output.resolve())
    print(json.dumps(result["counts"], indent=2))


if __name__ == "__main__":
    main()
