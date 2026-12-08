#!/usr/bin/env python3
"""Audit exact mass, slow-reference parity, and D4 equivariance of P4 erosion."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import numpy as np

from ca_jepa.boundary_forecast import _distance, coarse_occupancy, forecast_boundary


def projected_mass(last_mass: float, areas: tuple[float, float], horizon: float, method: str) -> float:
    if method.endswith("exponential"):
        factor = min(1.0, areas[1] / max(areas[0], 1e-12)) ** horizon
    else:
        factor = float(np.clip(1 + horizon * (areas[1] - areas[0]) / areas[1], 0, 1))
    return last_mass * factor


def slow_reference(last: np.ndarray, mass: float) -> np.ndarray:
    if mass <= 0:
        return np.zeros_like(last, dtype=float)
    if mass >= last.sum():
        return last.astype(float)
    distance = _distance(last)
    result = np.zeros_like(distance, dtype=float)
    remaining = float(mass)
    for value in sorted(np.unique(distance[last]), reverse=True):
        tied = (distance == value) & last
        count = int(tied.sum())
        if remaining >= count:
            result[tied] = 1
            remaining -= count
        else:
            result[tied] = remaining / count
            remaining = 0
            break
    return result


def d4(values: np.ndarray) -> list[np.ndarray]:
    return [transform for turns in range(4) for transform in (
        np.rot90(values, turns, axes=(-2, -1)),
        np.flip(np.rot90(values, turns, axes=(-2, -1)), axis=-1),
    )]


def fixtures() -> list[np.ndarray]:
    values = []
    for width in (12, 23, 38):
        masks = np.zeros((2, 64, 64), dtype=bool)
        masks[0, 8:56, 6:58] = True
        start = (64 - width) // 2
        masks[1, 10:54, start : start + width] = True
        values.append(masks)
    yy, xx = np.ogrid[:64, :64]
    rings = np.zeros((2, 64, 64), dtype=bool)
    rings[0] = (yy - 31.5) ** 2 + (xx - 31.5) ** 2 <= 27 ** 2
    rings[1] = ((yy - 31.5) / 20) ** 2 + ((xx - 31.5) / 11) ** 2 <= 1
    values.append(rings)
    rng = np.random.default_rng(20261207)
    for _ in range(4):
        masks = np.zeros((2, 64, 64), dtype=bool)
        masks[0] = rng.random((64, 64)) > 0.25
        masks[1] = masks[0] & (rng.random((64, 64)) > 0.35)
        values.append(masks)
    return values


def audit() -> dict[str, object]:
    methods = ("erosion_exponential", "erosion_linear")
    areas = (80.0, 60.0)
    futures = (1.25, 2.0, 3.5)
    maximum_mass_error = 0.0
    maximum_reference_error = 0.0
    maximum_d4_error = 0.0
    comparisons = 0
    for masks in fixtures():
        for method in methods:
            for future in futures:
                horizon = future - 1.0
                expected_mass = projected_mass(float(masks[-1].sum()), areas, horizon, method)
                result = forecast_boundary(masks, areas, np.array([0.0, 1.0]), future, method)
                reference = slow_reference(masks[-1], expected_mass)
                maximum_mass_error = max(maximum_mass_error, abs(float(result.sum()) - expected_mass))
                maximum_reference_error = max(maximum_reference_error, float(np.max(np.abs(result - reference))))
                for transformed_masks, transformed_result in zip(d4(masks), d4(result), strict=True):
                    observed = forecast_boundary(
                        transformed_masks, areas, np.array([0.0, 1.0]), future, method
                    )
                    maximum_d4_error = max(
                        maximum_d4_error, float(np.max(np.abs(observed - transformed_result)))
                    )
                    comparisons += 1
    field = np.zeros((256, 256), dtype=float)
    field[32:224, 64:192] = 0.375
    coarse_error = abs(float(coarse_occupancy(field).mean()) - float(field.mean()))
    tolerance = 1e-12
    passed = max(maximum_mass_error, maximum_reference_error, maximum_d4_error, coarse_error) <= tolerance
    return {
        "schema_version": 1,
        "status": "passed" if passed else "failed",
        "task": "P4.01",
        "fixtures": len(fixtures()),
        "methods": list(methods),
        "future_horizons": [value - 1.0 for value in futures],
        "d4_comparisons": comparisons,
        "maximum_mass_error": maximum_mass_error,
        "maximum_reference_error": maximum_reference_error,
        "maximum_d4_error": maximum_d4_error,
        "coarse_mean_mass_error": coarse_error,
        "tolerance": tolerance,
        "truth_boundary": "Synthetic mathematical parity verifies implementation properties, not forecasting efficacy.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    result = audit()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_name(f".{args.output.name}.tmp-{os.getpid()}")
    temporary.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temporary, args.output)
    print(json.dumps(result, indent=2, sort_keys=True))
    if result["status"] != "passed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
