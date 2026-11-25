#!/usr/bin/env python3
"""Audit the deposited HUVEC/SKOV-3 grouping and longitudinal endpoint tables."""
from __future__ import annotations

import argparse
import csv
import io
import json
import zipfile
from collections import Counter, defaultdict
from pathlib import Path


def read_csv(archive: zipfile.ZipFile, name: str) -> list[dict[str, str]]:
    with archive.open(name) as raw:
        return list(csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")))


def audit(mapping: list[dict[str, str]], closure: list[dict[str, str]]) -> dict[str, object]:
    admitted_partitions = {"train", "val", "valid", "validation", "test"}
    active = [
        row
        for row in mapping
        if row.get("excluida", "").strip() != "1" and row.get("partition") in admitted_partitions
    ]
    partitions = Counter(row["partition"] for row in active)
    cell_lines = Counter(row.get("linha_celular", "") for row in active)
    timepoints = Counter(row.get("timepoint_h", "") for row in active)
    unit_partitions: dict[str, set[str]] = defaultdict(set)
    for row in active:
        unit = row.get("split_key") or row.get("group_key")
        unit_partitions[unit].add(row["partition"])
    leaking = {unit: sorted(parts) for unit, parts in unit_partitions.items() if len(parts) > 1}

    analyzable = [row for row in closure if row.get("analisavel", "").strip().lower() == "sim"]
    series_times: dict[str, set[float]] = defaultdict(set)
    series_cell: dict[str, str] = {}
    series_unit: dict[str, str] = {}
    for row in analyzable:
        try:
            series_times[row["series_key"]].add(float(row["timepoint_h"]))
        except (KeyError, ValueError):
            continue
        series_cell[row["series_key"]] = row.get("cell_line", "")
        series_unit[row["series_key"]] = row.get("analysis_unit", "")

    tasks = {
        "huvec_prefix_0_8_12_target_24": ("HUVEC", {0.0, 8.0, 12.0, 24.0}),
        "huvec_prefix_0_8_target_12": ("HUVEC", {0.0, 8.0, 12.0}),
        "skov3_prefix_0_24_target_48": ("SKOV-3", {0.0, 24.0, 48.0}),
        "skov3_prefix_0_24_48_target_72": ("SKOV-3", {0.0, 24.0, 48.0, 72.0}),
    }
    eligibility = {}
    for name, (cell_line, required) in tasks.items():
        series = sorted(key for key, observed in series_times.items() if series_cell[key] == cell_line and required <= observed)
        eligibility[name] = {
            "series": len(series),
            "analysis_units": len({series_unit[key] for key in series}),
            "series_keys": series,
        }

    return {
        "status": "metadata_audited_not_admitted",
        "segmentation_partition": {
            "active_images": len(active),
            "excluded_or_unassigned_rows": len(mapping) - len(active),
            "partitions": dict(sorted(partitions.items())),
            "cell_lines": dict(sorted(cell_lines.items())),
            "timepoints": dict(sorted(timepoints.items())),
            "acquisition_units": len(unit_partitions),
            "cross_partition_acquisition_units": leaking,
        },
        "reference_endpoint": {
            "rows": len(closure),
            "analyzable_rows": len(analyzable),
            "analyzable_series": len(series_times),
            "analyzable_analysis_units": len(set(series_unit.values())),
            "forecast_task_eligibility": eligibility,
        },
        "admission": {
            "segmentation_split_integrity": not leaking,
            "forecasting_admitted": False,
            "reason": (
                "Forecasting split and independent-unit interpretation are not frozen; "
                "this metadata-only audit does not inspect the image archive or exact endpoint join."
            ),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("code_zip", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    with zipfile.ZipFile(args.code_zip) as archive:
        mapping = read_csv(archive, "data/mapping_dataset_final_strat.csv")
        closure = read_csv(archive, "data/closure_final_long.csv")
    result = audit(mapping, closure)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")

    segmentation = result["segmentation_partition"]
    endpoint = result["reference_endpoint"]
    lines = [
        "# HUVEC/SKOV-3 metadata audit",
        "",
        "This audit reads the deposited v2 mapping and supervised endpoint tables. It does not admit the dataset for forecasting.",
        "",
        f"- Active segmentation images: **{segmentation['active_images']}** across **{segmentation['acquisition_units']}** deposited acquisition units.",
        f"- Deposited partition counts: `{segmentation['partitions']}`.",
        f"- Acquisition units crossing deposited partitions: **{len(segmentation['cross_partition_acquisition_units'])}**.",
        f"- Supervised endpoint rows: **{endpoint['rows']}**; analyzable rows: **{endpoint['analyzable_rows']}**.",
        f"- Analyzable longitudinal series: **{endpoint['analyzable_series']}** across **{endpoint['analyzable_analysis_units']}** analysis units.",
        "",
        "## Candidate forecasting tasks",
        "",
        "These counts are eligibility diagnostics, not a frozen split or a claim of independence.",
        "",
        "| Task | Series | Analysis units |",
        "|---|---:|---:|",
    ]
    for name, item in endpoint["forecast_task_eligibility"].items():
        lines.append(f"| {name} | {item['series']} | {item['analysis_units']} |")
    lines += [
        "",
        "## Blocking work",
        "",
        "- Run the separate full-image admission builder and preserve any endpoint rows it cannot link.",
        "- Determine whether `analysis_unit` represents a well, acquisition field, or a lower-level technical replicate from source documentation.",
        "- Freeze a forecasting-specific group split; the deposited segmentation split must not be assumed valid for forecasting.",
        "- Check overlap with GigaDB/BBBC images and ensure no final-test unit enters segmentation or representation training.",
    ]
    args.report.write_text("\n".join(lines) + "\n")
    print(json.dumps({"active_images": segmentation["active_images"], "acquisition_units": segmentation["acquisition_units"], "analyzable_series": endpoint["analyzable_series"]}, indent=2))


if __name__ == "__main__":
    main()
