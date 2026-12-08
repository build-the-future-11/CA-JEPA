#!/usr/bin/env python3
"""Qualify P5 segmentation architecture wiring without claiming efficacy."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import torch
import torchvision

from ca_jepa.segmentation import CompactUNet, DeepLabV3PlusR18, UNetGN16, segmentation_loss


def qualify() -> dict[str, object]:
    torch.manual_seed(20261207)
    previous_threads = torch.get_num_threads()
    torch.set_num_threads(1)
    rows = []
    try:
        for name, model in (
            ("compact_unet_8", CompactUNet(base_channels=8)),
            ("unet_gn16", UNetGN16()),
            ("deeplabv3plus_r18_os16", DeepLabV3PlusR18(pretrained=False)),
        ):
            model.eval()
            images = torch.rand(1, 1, 32, 32)
            targets = torch.zeros_like(images)
            targets[:, :, 8:24, 10:22] = 1
            logits = model(images)
            loss = segmentation_loss(logits, targets)
            loss.backward()
            rows.append(
                {
                    "architecture": name,
                    "parameters": sum(parameter.numel() for parameter in model.parameters()),
                    "trainable_parameters": sum(
                        parameter.numel() for parameter in model.parameters() if parameter.requires_grad
                    ),
                    "input_shape": list(images.shape),
                    "output_shape": list(logits.shape),
                    "finite_loss": bool(torch.isfinite(loss)),
                    "finite_gradients": all(
                        parameter.grad is None or bool(torch.isfinite(parameter.grad).all())
                        for parameter in model.parameters()
                    ),
                }
            )
    finally:
        torch.set_num_threads(previous_threads)
    passed = all(
        row["output_shape"] == row["input_shape"] and row["finite_loss"] and row["finite_gradients"]
        for row in rows
    )
    return {
        "schema_version": 1,
        "status": "passed" if passed else "failed",
        "task": "P5.04",
        "torch_version": torch.__version__,
        "torchvision_version": torchvision.__version__,
        "pretrained_weights_downloaded": False,
        "architectures": rows,
        "deeplab_contract": {
            "backbone": "ResNet-18",
            "input_channels": 1,
            "output_stride": 16,
            "aspp_rates": [1, 6, 12, 18],
            "aspp_branch_channels": 64,
            "low_level_projection_channels": 48,
            "decoder_channels": 256,
        },
        "truth_boundary": (
            "Synthetic forward/backward qualification only; no training convergence, segmentation efficacy, "
            "or held-out comparison was performed."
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
