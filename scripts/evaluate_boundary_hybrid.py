#!/usr/bin/env python3
"""Fixed equal-weight follow-up after the standalone boundary transfer failure."""
import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from evaluate_external_future_shape import digest, metric_set, paired_summary, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, default=Path("results/boundary_forecast_20261201"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    receipt = json.loads((args.study / "receipt.json").read_text())
    for name, expected in receipt["artifacts"].items():
        if digest(args.study / name) != expected:
            raise ValueError(f"Changed boundary artifact: {name}")
    selected = json.loads((args.study / "selection.json").read_text())["method"]
    write(args.output / "protocol.json", {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "trigger": "HUVEC-selected erosion_linear narrowly lost SKOV-3: 0.069655 versus 0.068849",
        "primary": "Fixed 50/50 numerical plus HUVEC-selected boundary; no blend-weight search",
        "controls": ["spatially uniform boundary with identical mass", "four-column shifted boundary with identical mass"],
        "claim_boundary": "Post-failure exposed development only, reference-prefix-mask forecast component",
        "selected_boundary": selected, "image_weight": 0.5,
        "input_receipt_sha256": digest(args.study / "receipt.json"),
        "source_sha256": digest(Path(__file__)),
    })
    reports = {}
    for domain in ("HUVEC", "SKOV3"):
        with np.load(args.study / f"{domain}_predictions.npz", allow_pickle=False) as data:
            boundary, numerical = data[selected], data["frozen_numerical"]
            target, groups = data["target"], data["groups"]
            predictions = {
                "frozen_numerical": numerical,
                "boundary": boundary,
                "hybrid": 0.5 * (boundary + numerical),
                "uniform_mass_control": 0.5 * (boundary.mean((1, 2), keepdims=True) + numerical),
                "shifted_shape_control": 0.5 * (np.roll(boundary, 4, axis=2) + numerical),
            }
        units = sorted(np.unique(groups))
        per_unit = {str(unit): {
            name: float(np.abs(pred[groups == unit] - target[groups == unit]).mean())
            for name, pred in predictions.items()} for unit in units}
        comparisons = {name: paired_summary(np.array([
            per_unit[str(u)]["hybrid"] - per_unit[str(u)][name] for u in units
        ])) for name in ("frozen_numerical", "uniform_mass_control", "shifted_shape_control")}
        reports[domain] = {
            "metrics": {name: metric_set(target, pred, groups) for name, pred in predictions.items()},
            "hybrid_minus": comparisons, "per_unit": per_unit,
        }
        np.savez_compressed(args.output / f"{domain}_predictions.npz", target=target, groups=groups, **predictions)
    summary = {"status": "complete_fixed_hybrid_postfailure_development", "domains": reports,
               "protected_confirmation": False, "raw_image_end_to_end_validated": False}
    write(args.output / "summary.json", summary)
    shutil.copy2(__file__, args.output / Path(__file__).name)
    write(args.output / "receipt.json", {"status": summary["status"], "artifacts": {
        path.name: digest(path) for path in sorted(args.output.iterdir()) if path.is_file()
    }})
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
