#!/usr/bin/env python3
"""Issue a development hybrid forecast from prefix-only arrays and a numerical forecast.

Input NPZ: masks (T,256,256) binary, areas (T,) percent, times (T,) hours,
future scalar hours, numerical (8,8) frozen comparator occupancy.
No target or outcome arrays are permitted. Upstream mask admission is required.
"""
import argparse
from pathlib import Path

import numpy as np

from ca_jepa.boundary_forecast import coarse_occupancy, forecast_boundary
from evaluate_external_future_shape import digest, write


def predict(data):
    if set(data) != {"masks", "areas", "times", "future", "numerical"}:
        raise ValueError("Require prefix-only input keys; outcomes and extra fields are forbidden")
    numerical = np.asarray(data["numerical"], dtype=float)
    if (numerical.shape != (8, 8) or not np.isfinite(numerical).all()
            or np.any((numerical < 0) | (numerical > 1))):
        raise ValueError("Expected a finite 8x8 numerical forecast in [0,1]")
    boundary = coarse_occupancy(forecast_boundary(
        data["masks"], data["areas"], data["times"], float(data["future"]), "erosion_linear"))
    return 0.5 * (boundary + numerical)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with np.load(args.input, allow_pickle=False) as data:
        prediction = predict(data)
    args.output.mkdir(parents=True, exist_ok=False)
    np.save(args.output / "prediction.npy", prediction, allow_pickle=False)
    write(args.output / "receipt.json", {
        "status": "issued_experimental_forecast", "method": "equal_weight_numerical_erosion_linear",
        "input_sha256": digest(args.input), "source_sha256": digest(Path(__file__)),
        "boundary_source_sha256": digest(Path("src/ca_jepa/boundary_forecast.py")),
        "prediction_sha256": digest(args.output / "prediction.npy"),
        "protected_confirmation": False, "upstream_mask_admission_verified_by_this_command": False,
    })


if __name__ == "__main__":
    main()
