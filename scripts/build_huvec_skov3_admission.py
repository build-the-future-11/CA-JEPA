#!/usr/bin/env python3
"""Build and audit the HUVEC/SKOV-3 v2 segmentation manifest and endpoint join.

The segmentation manifest uses only grouping fields explicitly deposited in
``mapping_dataset_final_strat.csv``.  The supervised endpoint is linked through
the deposited measurement and triage tables; file-name parsing is deliberately
not used as a fallback.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable, Mapping

from ca_jepa.external_data import CANONICAL_FIELDS, read_manifest, validate_manifest, write_manifest


DATASET_ID = "huvec_skov3_zenodo_21779854_v2"
MAPPING_PATH = "data/mapping_dataset_final_strat.csv"
IMAGE_ROOT = "dataset/images"
LABEL_ROOT = "dataset/labels"
ENDPOINT_FIELDS = (
    "endpoint_row",
    "series_key",
    "cell_line",
    "analysis_unit",
    "campo",
    "timepoint_h",
    "area_pct",
    "closure_fraction",
    "analyzable",
    "whst_input_file",
    "test_image",
    "group_key",
    "split_key",
    "deposited_partition",
    "image_path",
    "image_sha256",
    "join_status",
    "join_detail",
)


def read_csv(archive: zipfile.ZipFile, name: str) -> tuple[bytes, list[dict[str, str]]]:
    raw = archive.read(name)
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))
    return raw, rows


def active_mapping_rows(mapping: Iterable[Mapping[str, str]]) -> list[dict[str, str]]:
    admitted = {"train", "val", "validation", "test"}
    return [
        dict(row)
        for row in mapping
        if str(row.get("excluida", "")).strip() != "1" and row.get("partition") in admitted
    ]


def image_member(row: Mapping[str, str]) -> str:
    partition = "val" if row["partition"] == "validation" else row["partition"]
    return f"{IMAGE_ROOT}/{partition}/{row['arquivo_b']}"


def label_member(row: Mapping[str, str]) -> str:
    partition = "val" if row["partition"] == "validation" else row["partition"]
    label = str(Path(row["arquivo_b"]).with_suffix(".txt"))
    return f"{LABEL_ROOT}/{partition}/{label}"


def sha256_zip_members(archive: zipfile.ZipFile, members: Iterable[str]) -> dict[str, str]:
    result = {}
    for name in members:
        digest = hashlib.sha256()
        with archive.open(name) as handle:
            while chunk := handle.read(1024 * 1024):
                digest.update(chunk)
        result[name] = digest.hexdigest()
    return result


def build_manifest_rows(
    mapping: Iterable[Mapping[str, str]],
    member_hashes: Mapping[str, str],
    source_label: str,
) -> list[dict[str, object]]:
    split_names = {"train": "train", "val": "validation", "validation": "validation", "test": "test"}
    rows = []
    for row in active_mapping_rows(mapping):
        member = image_member(row)
        split_key = row.get("split_key") or row.get("group_key", "")
        group_key = row.get("group_key", "")
        cell_line = "SKOV-3" if row.get("linha_celular") == "SKOV" else row.get("linha_celular", "")
        record = {field: "" for field in CANONICAL_FIELDS}
        record.update(
            dataset_id=DATASET_ID,
            experiment_id="deposited-v2",
            well_id=split_key,
            field_id=group_key,
            movie_id=group_key,
            frame_id=row.get("arquivo_b", ""),
            cell_line=cell_line,
            condition=row.get("lote", ""),
            treatment=row.get("tratamento", ""),
            timestamp_hours=row.get("timepoint_h", ""),
            image_path=f"zip://{source_label}!/{member}",
            image_sha256=member_hashes.get(member, ""),
            quality_flag="accepted",
            split=split_names[row["partition"]],
        )
        rows.append(record)
    return rows


def _key(row: Mapping[str, str]) -> tuple[str, str, str]:
    try:
        timestamp = str(int(float(row.get("timepoint_h", ""))))
    except ValueError:
        timestamp = str(row.get("timepoint_h", ""))
    return str(row.get("series_key", "")), str(row.get("campo", "")), timestamp


def _index(rows: Iterable[Mapping[str, str]], field: str) -> dict[str, list[Mapping[str, str]]]:
    result: dict[str, list[Mapping[str, str]]] = defaultdict(list)
    for row in rows:
        result[str(row.get(field, ""))].append(row)
    return result


def join_endpoint_rows(
    closure: Iterable[Mapping[str, str]],
    areas: Iterable[Mapping[str, str]],
    triage: Iterable[Mapping[str, str]],
    mapping: Iterable[Mapping[str, str]],
    manifest_rows: Iterable[Mapping[str, object]],
) -> list[dict[str, str]]:
    areas_by_key: dict[tuple[str, str, str], list[Mapping[str, str]]] = defaultdict(list)
    for row in areas:
        areas_by_key[_key(row)].append(row)
    triage_by_measurement = _index(triage, "whst_input_file")
    mapping_by_image = _index(active_mapping_rows(mapping), "arquivo_b")
    manifest_by_image = _index(manifest_rows, "frame_id")

    output = []
    for endpoint_row, row in enumerate(closure, start=2):
        result = {field: "" for field in ENDPOINT_FIELDS}
        result.update(
            endpoint_row=str(endpoint_row),
            series_key=str(row.get("series_key", "")),
            cell_line=str(row.get("cell_line", "")),
            analysis_unit=str(row.get("analysis_unit", "")),
            campo=str(row.get("campo", "")),
            timepoint_h=str(row.get("timepoint_h", "")),
            area_pct=str(row.get("area_pct", "")),
            closure_fraction=str(row.get("closure_fraction", "")),
            analyzable=str(row.get("analisavel", "")),
        )
        problems = []
        measurement_candidates = areas_by_key.get(_key(row), [])
        if len(measurement_candidates) != 1:
            problems.append(f"measurement_candidates={len(measurement_candidates)}")
        else:
            measurement = measurement_candidates[0]
            whst_input = str(measurement.get("whst_input_file", ""))
            result["whst_input_file"] = whst_input
            measured = str(measurement.get("area_pct_final", ""))
            if not measured.strip():
                problems.append("measurement_area_missing")
            else:
                try:
                    if abs(float(measured) - float(result["area_pct"])) > 0.0005:
                        problems.append(f"area_mismatch={measured}")
                except ValueError:
                    problems.append("area_not_numeric")
            triage_candidates = triage_by_measurement.get(whst_input, [])
            if len(triage_candidates) != 1:
                problems.append(f"triage_candidates={len(triage_candidates)}")
            else:
                test_image = str(triage_candidates[0].get("test_image", ""))
                result["test_image"] = test_image
                mapping_candidates = mapping_by_image.get(test_image, [])
                manifest_candidates = manifest_by_image.get(test_image, [])
                if len(mapping_candidates) != 1:
                    problems.append(f"mapping_candidates={len(mapping_candidates)}")
                else:
                    mapped = mapping_candidates[0]
                    result.update(
                        group_key=str(mapped.get("group_key", "")),
                        split_key=str(mapped.get("split_key", "")),
                        deposited_partition=str(mapped.get("partition", "")),
                    )
                    if str(mapped.get("partition", "")) != "test":
                        problems.append(f"endpoint_partition={mapped.get('partition', '')}")
                    if str(mapped.get("timepoint_h", "")) != str(row.get("timepoint_h", "")):
                        problems.append(f"timepoint_mismatch={mapped.get('timepoint_h', '')}")
                if len(manifest_candidates) != 1:
                    problems.append(f"manifest_candidates={len(manifest_candidates)}")
                else:
                    manifest = manifest_candidates[0]
                    result["image_path"] = str(manifest.get("image_path", ""))
                    result["image_sha256"] = str(manifest.get("image_sha256", ""))
        result["join_status"] = "joined" if not problems else "rejected"
        result["join_detail"] = ";".join(problems)
        output.append(result)
    return output


def forecast_eligibility(endpoint: Iterable[Mapping[str, str]]) -> dict[str, dict[str, object]]:
    series_times: dict[str, set[float]] = defaultdict(set)
    series_cell: dict[str, str] = {}
    series_unit: dict[str, str] = {}
    for row in endpoint:
        if row.get("join_status") != "joined" or str(row.get("analyzable", "")).lower() != "sim":
            continue
        try:
            series_times[str(row["series_key"])].add(float(row["timepoint_h"]))
        except (KeyError, ValueError):
            continue
        series_cell[str(row["series_key"])] = str(row.get("cell_line", ""))
        series_unit[str(row["series_key"])] = str(row.get("analysis_unit", ""))

    tasks = {
        "huvec_prefix_0_8_12_target_24": ("HUVEC", {0.0, 8.0, 12.0, 24.0}),
        "huvec_prefix_0_8_target_12": ("HUVEC", {0.0, 8.0, 12.0}),
        "skov3_prefix_0_24_target_48": ("SKOV-3", {0.0, 24.0, 48.0}),
        "skov3_prefix_0_24_48_target_72": ("SKOV-3", {0.0, 24.0, 48.0, 72.0}),
    }
    result = {}
    for name, (cell_line, required) in tasks.items():
        series = sorted(
            key for key, observed in series_times.items() if series_cell[key] == cell_line and required <= observed
        )
        result[name] = {
            "series": len(series),
            "analysis_units": len({series_unit[key] for key in series}),
            "series_keys": series,
        }
    return result


def write_csv(path: Path, fieldnames: tuple[str, ...], rows: Iterable[Mapping[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in fieldnames})


def audit_archives(
    dataset_zip: Path,
    code_zip: Path,
    existing_manifest: list[dict[str, str]] | None = None,
) -> tuple[list[dict[str, object]], dict[str, object]]:
    with zipfile.ZipFile(dataset_zip) as dataset, zipfile.ZipFile(code_zip) as code:
        dataset_mapping_raw, mapping = read_csv(dataset, MAPPING_PATH)
        code_mapping_raw, _ = read_csv(code, MAPPING_PATH)
        _, closure = read_csv(code, "data/closure_final_long.csv")
        _, areas = read_csv(code, "data/whst_areas_final.csv")
        _, triage = read_csv(code, "data/visual_triage.csv")
        active = active_mapping_rows(mapping)
        members = {item.filename for item in dataset.infolist() if not item.is_dir()}
        image_members = [image_member(row) for row in active]
        label_members = [label_member(row) for row in active]
        missing_images = sorted(set(image_members) - members)
        missing_labels = sorted(set(label_members) - members)
        if existing_manifest is None:
            hashes = sha256_zip_members(dataset, image_members) if not missing_images else {}
            manifest = build_manifest_rows(mapping, hashes, dataset_zip.name)
            hash_mode = "computed_from_archive"
        else:
            expected_frames = {row["arquivo_b"] for row in active}
            existing_frames = {row["frame_id"] for row in existing_manifest}
            if expected_frames != existing_frames or len(existing_manifest) != len(active):
                raise ValueError("Existing manifest does not match the active deposited mapping")
            manifest = existing_manifest
            hash_mode = "reused_verified_manifest"
        admission = validate_manifest(manifest)
        endpoint = join_endpoint_rows(closure, areas, triage, mapping, manifest)

    endpoint_counts = Counter(row["join_status"] for row in endpoint)
    analyzable_counts = Counter(row["join_status"] for row in endpoint if row["analyzable"].lower() == "sim")
    audit = {
        "status": "segmentation_admitted_forecasting_not_admitted",
        "dataset_id": DATASET_ID,
        "source": str(dataset_zip.resolve()),
        "source_bytes": dataset_zip.stat().st_size,
        "mapping_sha256": hashlib.sha256(dataset_mapping_raw).hexdigest(),
        "mapping_matches_code_archive": dataset_mapping_raw == code_mapping_raw,
        "active_mapping_rows": len(active),
        "image_members": len(image_members),
        "label_members": len(label_members),
        "missing_images": missing_images,
        "missing_labels": missing_labels,
        "image_hash_mode": hash_mode,
        "segmentation_manifest_validation": admission,
        "endpoint_join": {
            "rows": len(endpoint),
            "status_counts": dict(sorted(endpoint_counts.items())),
            "analyzable_status_counts": dict(sorted(analyzable_counts.items())),
            "fully_image_linked_forecast_eligibility": forecast_eligibility(endpoint),
            "rejections": [
                {
                    "endpoint_row": row["endpoint_row"],
                    "series_key": row["series_key"],
                    "timepoint_h": row["timepoint_h"],
                    "detail": row["join_detail"],
                }
                for row in endpoint
                if row["join_status"] != "joined"
            ],
        },
        "forecasting_admitted": False,
        "forecasting_blockers": [
            "The public outcomes and deposited test partition have already been examined; they are development evidence.",
            "The highest independent biological parent of analysis_unit is not documented strongly enough for inference.",
            "No adequately powered, untouched external forecasting cohort is assigned.",
        ],
    }
    return manifest, {"audit": audit, "endpoint": endpoint}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset_zip", type=Path)
    parser.add_argument("code_zip", type=Path)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--endpoint-join", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument(
        "--reuse-manifest",
        action="store_true",
        help="Reuse a prior complete manifest after checking its frames against the deposited mapping",
    )
    args = parser.parse_args()

    existing = read_manifest(args.manifest) if args.reuse_manifest and args.manifest.is_file() else None
    manifest, result = audit_archives(args.dataset_zip, args.code_zip, existing)
    write_manifest(args.manifest, manifest)
    write_csv(args.endpoint_join, ENDPOINT_FIELDS, result["endpoint"])
    args.audit.parent.mkdir(parents=True, exist_ok=True)
    args.audit.write_text(json.dumps(result["audit"], indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                "manifest_rows": len(manifest),
                "segmentation_status": result["audit"]["segmentation_manifest_validation"]["status"],
                "endpoint_join": result["audit"]["endpoint_join"]["status_counts"],
                "forecasting_admitted": False,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
