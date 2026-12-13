#!/usr/bin/env python3
"""Five-seed masked QPI pretraining runner for the frozen P3 protocol."""
from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import math
import os
import platform
import time
from pathlib import Path

import numpy as np
from PIL import Image
import tifffile
import torch
from torch import nn
from torch.nn import functional as F

from ca_jepa.model import ImageEncoder, ModelConfig
from ca_jepa.training import seed_all


def prepare(path: Path) -> np.ndarray:
    values = tifffile.imread(path).astype(np.float32)
    if values.ndim != 2 or not np.isfinite(values).all():
        raise ValueError("Expected finite grayscale microscopy field")
    low, high = np.percentile(values, [1, 99])
    values = np.clip((values - low) / max(high - low, 1e-6), 0, 1)
    return np.array(Image.fromarray(values).resize((256, 256), Image.Resampling.BILINEAR), dtype=np.float32)[None]


def masked_mse(predicted: torch.Tensor, target: torch.Tensor, masked: torch.Tensor) -> torch.Tensor:
    if predicted.shape != target.shape or masked.shape != predicted.shape:
        raise ValueError("Masked reconstruction tensors must have identical shapes")
    denominator = masked.sum().clamp_min(1)
    return ((predicted - target).square() * masked).sum() / denominator


def learning_rate_multiplier(epoch: int, warmup_epochs: int, total_epochs: int) -> float:
    if not 0 <= epoch < total_epochs or not 0 <= warmup_epochs < total_epochs:
        raise ValueError("Invalid scheduler position")
    if epoch < warmup_epochs:
        return (epoch + 1) / max(1, warmup_epochs)
    progress = (epoch - warmup_epochs) / max(1, total_epochs - warmup_epochs - 1)
    return 0.5 * (1 + math.cos(math.pi * progress))


def resolve_device(name: str) -> torch.device:
    if name == "auto":
        if torch.cuda.is_available():
            name = "cuda"
        elif torch.backends.mps.is_available():
            name = "mps"
        else:
            name = "cpu"
    device = torch.device(name)
    if device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but is unavailable")
    if device.type == "mps" and not torch.backends.mps.is_available():
        raise RuntimeError("MPS was requested but is unavailable")
    return device


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--learning-rate", type=float, default=3e-4)
    parser.add_argument("--weight-decay", type=float, default=0.05)
    parser.add_argument("--warmup-epochs", type=int, default=10)
    parser.add_argument("--mask-fraction", type=float, default=0.4)
    parser.add_argument("--device", choices=("auto", "cpu", "cuda", "mps"), default="auto")
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    if args.epochs < 2 or args.batch_size < 1 or not 0 < args.mask_fraction < 1:
        raise ValueError("Invalid training schedule")
    args.output.mkdir(parents=True, exist_ok=False)

    receipt = json.loads(args.receipt.read_text(encoding="utf-8"))
    if receipt.get("status") != "download_verified" or receipt.get("test_images_downloaded") != 0:
        raise ValueError("QPI data admission failed")
    train = [row for row in receipt["rows"] if row["split"] == "train"]
    valid = [row for row in receipt["rows"] if row["split"] == "valid"]
    if not train or not valid or {row["group"] for row in train} & {row["group"] for row in valid}:
        raise ValueError("Acquisition-separated QPI partition is invalid")
    arrays: dict[str, torch.Tensor] = {}
    for role, rows in (("train", train), ("valid", valid)):
        for row in rows:
            path = Path(row["path"])
            if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
                raise ValueError(f"Changed QPI image: {path}")
        arrays[role] = torch.from_numpy(np.stack([prepare(Path(row["path"])) for row in rows]))

    seed_all(args.seed, min(4, os.cpu_count() or 1))
    device = resolve_device(args.device)
    config = ModelConfig(metadata_dim=2, stem_stride=4, encoder_chunk_size=8)
    encoder = ImageEncoder(config).to(device)
    decoder = nn.Sequential(nn.Linear(config.latent_dim, 256), nn.GELU(), nn.Linear(256, 256)).to(device)
    parameters = [*encoder.parameters(), *decoder.parameters()]
    optimizer = torch.optim.AdamW(parameters, lr=args.learning_rate, weight_decay=args.weight_decay)
    data_hash = hashlib.sha256(args.receipt.read_bytes()).hexdigest()
    protocol = {
        "status": "frozen_representation_development",
        "seed": args.seed,
        "epochs": args.epochs,
        "batch_size": args.batch_size,
        "learning_rate": args.learning_rate,
        "weight_decay": args.weight_decay,
        "warmup_epochs": args.warmup_epochs,
        "mask_fraction": args.mask_fraction,
        "train_fields": len(train),
        "validation_fields": len(valid),
        "training_groups": sorted({row["group"] for row in train}),
        "validation_groups": sorted({row["group"] for row in valid}),
        "data_sha256": data_hash,
        "model_config": dataclasses.asdict(config),
        "decoder": "128->256 GELU->256",
        "objective": "masked-only 16x16 thumbnail MSE",
        "selection": "equal-weight mean of validation-group MSE",
        "forecasting_labels_used": False,
    }
    (args.output / "protocol.json").write_text(json.dumps(protocol, indent=2) + "\n", encoding="utf-8")

    history = []
    best = float("inf")
    selected_epoch = -1
    started = time.monotonic()
    amp = device.type == "cuda"
    for epoch in range(args.epochs):
        multiplier = learning_rate_multiplier(epoch, args.warmup_epochs, args.epochs)
        optimizer.param_groups[0]["lr"] = args.learning_rate * multiplier
        encoder.train()
        decoder.train()
        generator = torch.Generator().manual_seed(args.seed * 1000 + epoch)
        losses = []
        for indices in torch.randperm(len(train), generator=generator).split(args.batch_size):
            values = arrays["train"][indices].to(device)
            masked = (torch.rand((len(values), 1, 16, 16), generator=generator) < args.mask_fraction).to(device)
            visible = (~masked).to(values.dtype)
            inputs = values * F.interpolate(visible, size=(256, 256), mode="nearest")
            target = F.adaptive_avg_pool2d(values, (16, 16))
            with torch.autocast(device_type=device.type, dtype=torch.bfloat16, enabled=amp):
                predicted = decoder(encoder(inputs)).reshape(-1, 1, 16, 16)
                loss = masked_mse(predicted.float(), target.float(), masked.to(target.dtype))
            if not torch.isfinite(loss):
                raise FloatingPointError("Nonfinite P3 pretraining objective")
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            nn.utils.clip_grad_norm_(parameters, 1.0, error_if_nonfinite=True)
            optimizer.step()
            losses.append(float(loss.detach()))

        encoder.eval()
        decoder.eval()
        validation_by_group: dict[str, list[float]] = {}
        validation_generator = torch.Generator().manual_seed(args.seed + 900_000)
        with torch.no_grad():
            for start in range(0, len(valid), args.batch_size):
                rows = valid[start : start + args.batch_size]
                values = arrays["valid"][start : start + args.batch_size].to(device)
                masked = (torch.rand((len(values), 1, 16, 16), generator=validation_generator) < args.mask_fraction).to(device)
                visible = (~masked).to(values.dtype)
                with torch.autocast(device_type=device.type, dtype=torch.bfloat16, enabled=amp):
                    predicted = decoder(encoder(values * F.interpolate(visible, size=(256, 256), mode="nearest"))).reshape(-1, 1, 16, 16)
                target = F.adaptive_avg_pool2d(values, (16, 16))
                per_image = ((predicted.float() - target.float()).square() * masked).flatten(1).sum(1) / masked.flatten(1).sum(1).clamp_min(1)
                for row, value in zip(rows, per_image.tolist(), strict=True):
                    validation_by_group.setdefault(row["group"], []).append(value)
        group_mse = {group: float(np.mean(values)) for group, values in sorted(validation_by_group.items())}
        score = float(np.mean(list(group_mse.values())))
        record = {
            "epoch": epoch + 1,
            "learning_rate": optimizer.param_groups[0]["lr"],
            "train_masked_mse": float(np.mean(losses)),
            "validation_group_mse": group_mse,
            "validation_balanced_mse": score,
        }
        history.append(record)
        (args.output / "history.json").write_text(json.dumps(history, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(record), flush=True)
        checkpoint = {
            "encoder_state": encoder.state_dict(),
            "decoder_state": decoder.state_dict(),
            "optimizer_state": optimizer.state_dict(),
            "data_sha256": data_hash,
            "seed": args.seed,
            "epoch": epoch + 1,
            "validation_balanced_mse": score,
        }
        torch.save(checkpoint, args.output / "last.pt")
        if score < best:
            best = score
            selected_epoch = epoch + 1
            torch.save(checkpoint, args.output / "best.pt")

    result = {
        "status": "completed",
        "seed": args.seed,
        "epochs": args.epochs,
        "selected_epoch": selected_epoch,
        "selected_validation_balanced_mse": best,
        "seconds": time.monotonic() - started,
        "best_checkpoint_sha256": hashlib.sha256((args.output / "best.pt").read_bytes()).hexdigest(),
        "last_checkpoint_sha256": hashlib.sha256((args.output / "last.pt").read_bytes()).hexdigest(),
        "device": str(device),
        "platform": platform.platform(),
        "cuda_device": torch.cuda.get_device_name(device) if device.type == "cuda" else None,
        "cuda_peak_bytes": torch.cuda.max_memory_allocated(device) if device.type == "cuda" else None,
        "evidence": "self_supervised_representation_development_only",
    }
    (args.output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
