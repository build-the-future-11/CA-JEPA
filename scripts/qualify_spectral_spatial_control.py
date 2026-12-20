#!/usr/bin/env python3
"""Qualify the P2 spatial filter as a capacity-matched engineering control."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import torch

from ca_jepa.spectral import ChannelFrequencyComposer


def qualify() -> dict[str, object]:
    torch.manual_seed(20261207)
    images = torch.rand(2, 2, 32, 32)
    rows = []
    for decomposition in ("fourier", "identity", "spatial"):
        model = ChannelFrequencyComposer(
            channel_names=("measured_channel_0", "measured_channel_1"),
            dimension=32,
            decomposition=decomposition,
            learnable=False,
        )
        result = model(images)
        loss = result["composed_channels"].square().mean() + result["embedding"].square().mean()
        loss.backward()
        rows.append(
            {
                "decomposition": decomposition,
                "parameters": sum(parameter.numel() for parameter in model.parameters()),
                "trainable_parameters": sum(
                    parameter.numel() for parameter in model.parameters() if parameter.requires_grad
                ),
                "band_shape": list(result["bands"].shape),
                "maximum_reconstruction_error": float(
                    torch.max(torch.abs(result["reconstruction"] - images)).item()
                ),
                "finite_gradients": all(
                    parameter.grad is None or bool(torch.isfinite(parameter.grad).all())
                    for parameter in model.parameters()
                ),
            }
        )
    same_capacity = len({row["parameters"] for row in rows}) == 1 and len(
        {row["trainable_parameters"] for row in rows}
    ) == 1
    tolerance = 5e-6
    passed = same_capacity and all(
        row["maximum_reconstruction_error"] <= tolerance and row["finite_gradients"] for row in rows
    )
    return {
        "schema_version": 1,
        "status": "passed" if passed else "failed",
        "task": "P2.02",
        "controls": rows,
        "same_total_and_trainable_capacity": same_capacity,
        "reconstruction_tolerance": tolerance,
        "spatial_sigmas_pixels": [1.0, 3.0],
        "truth_boundary": (
            "Synthetic engineering qualification only; no model fit, biological frequency claim, "
            "or predictive comparison was performed."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    result = qualify()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_name(f".{args.output.name}.tmp-{os.getpid()}")
    temporary.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temporary, args.output)
    print(json.dumps(result, indent=2, sort_keys=True))
    if result["status"] != "passed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
