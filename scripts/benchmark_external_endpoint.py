#!/usr/bin/env python3
"""Execute group-safe numerical benchmarks on the admitted external endpoint join."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from ca_jepa.external_benchmark import TASKS, build_cases, evaluate_task, read_endpoint_rows


PREDICTION_FIELDS = (
    "task",
    "cell_line",
    "analysis_unit",
    "series_key",
    "method",
    "prediction_area_pct",
    "target_area_pct",
    "absolute_error_pp",
    "selected_ridge_penalty",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def write_predictions(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=PREDICTION_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def report(summary: dict[str, object]) -> str:
    lines = [
        "# External endpoint development benchmark",
        "",
        "Every case is analyzable and joined to an immutable deposited image. Errors are averaged within analysis unit, then across units. Ridge residual uses nested leave-one-analysis-unit-out tuning.",
        "",
        "| Task | Series | Units | Method | Cluster-balanced MAE (area pp) | 95% cluster bootstrap interval | Δ vs linear | Δ vs numerical ridge |",
        "|---|---:|---:|---|---:|---:|---:|---:|",
    ]
    for task_name, task in summary["tasks"].items():
        for method in task["methods"]:
            metric = task["metrics"][method]
            interval = metric["bootstrap_95_interval"]
            lines.append(
                f"| {task_name} | {task['series']} | {task['analysis_units']} | {method} | "
                f"{metric['cluster_balanced_mae']:.4f} | [{interval[0]:.4f}, {interval[1]:.4f}] | "
                f"{metric['difference_vs_linear']:+.4f} | {metric['difference_vs_ridge_residual']:+.4f} |"
            )
    lines += [
        "",
        "These are public-data development results, not an untouched test. Bootstrap intervals describe the observed analysis units and do not repair uncertain biological independence or small sample size.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("endpoint_join", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--bootstrap-repetitions", type=int, default=10_000)
    parser.add_argument("--seed", type=int, default=20_261_125)
    parser.add_argument("--image-features", type=Path)
    args = parser.parse_args()
    if args.output.exists() and any(args.output.iterdir()):
        raise SystemExit("Output directory must be new and empty")
    args.output.mkdir(parents=True, exist_ok=True)

    rows = read_endpoint_rows(args.endpoint_join)
    image_features = None
    if args.image_features:
        feature_payload = json.loads(args.image_features.read_text())
        image_features = {
            digest: np.asarray(record["features"], dtype=float)
            for digest, record in feature_payload["records"].items()
        }
    summaries = {}
    predictions = []
    for task in TASKS:
        cases = build_cases(rows, task)
        task_summary, task_predictions = evaluate_task(
            cases, args.bootstrap_repetitions, args.seed, image_features
        )
        summaries[task.name] = task_summary
        predictions.extend(task_predictions)

    protocol = {
        "status": "executed_public_development_benchmark",
        "endpoint_join": str(args.endpoint_join),
        "endpoint_join_sha256": sha256(args.endpoint_join),
        "benchmark_source_sha256": sha256(Path(__file__)),
        "module_source_sha256": sha256(Path(__file__).parents[1] / "src/ca_jepa/external_benchmark.py"),
        "bootstrap_repetitions": args.bootstrap_repetitions,
        "seed": args.seed,
        "image_features": str(args.image_features) if args.image_features else None,
        "image_features_sha256": sha256(args.image_features) if args.image_features else None,
        "tasks": [task.__dict__ for task in TASKS],
        "claim_boundary": "Public, previously inspected development evidence; not confirmatory and not proof of biological independence or image utility.",
    }
    summary = {"status": "complete", "tasks": summaries}
    (args.output / "protocol.json").write_text(json.dumps(protocol, indent=2, sort_keys=True) + "\n")
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    write_predictions(args.output / "predictions.csv", predictions)
    (args.output / "REPORT.md").write_text(report(summary))
    print(json.dumps({name: {"series": item["series"], "units": item["analysis_units"]} for name, item in summaries.items()}, indent=2))


if __name__ == "__main__":
    main()
