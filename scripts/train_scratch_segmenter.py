#!/usr/bin/env python3
"""Train a compact, abstaining wound-gap segmenter on development data.

HUVEC acquisition units are hash-partitioned into fitting and validation roles.
SKOV-3 is read only after model/threshold/QC selection and is reported as a
development transfer check.  This is not an independent confirmation study.
"""
from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import io
import json
import time
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch
from PIL import Image

from ca_jepa.segmentation import (
    CompactUNet,
    binary_mask_metrics,
    d4_predict,
    grouped_mean,
    mask_quality_gate,
    normalize_microscopy,
    render_coco_polygons,
    segmentation_loss,
    stable_group_split,
    suppress_small_gap,
)


def sha256_file(path: Path, chunk_size: int = 8 * 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def expected_archive(receipt_path: Path) -> tuple[int, str]:
    receipt = json.loads(receipt_path.read_text())
    matches = [row for row in receipt.get("artifacts", []) if row.get("name") == "dataset.zip"]
    if len(matches) != 1 or not matches[0].get("verified"):
        raise ValueError("The verified dataset.zip receipt is missing or ambiguous")
    return int(matches[0]["bytes"]), str(matches[0]["sha256"])


def load_manifest(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    required = {"frame_id", "movie_id", "cell_line", "split", "image_sha256", "quality_flag"}
    if not rows or not required <= set(rows[0]):
        raise ValueError("Segmentation manifest is empty or lacks required fields")
    if any(row["quality_flag"] != "accepted" for row in rows):
        raise ValueError("Only accepted manifest rows may enter segmentation training")
    frame_ids = [row["frame_id"] for row in rows]
    if len(frame_ids) != len(set(frame_ids)):
        raise ValueError("Duplicate frame IDs in segmentation manifest")
    return rows


def load_coco_index(archive: zipfile.ZipFile) -> dict[tuple[str, str], dict[str, object]]:
    index: dict[tuple[str, str], dict[str, object]] = {}
    for partition in ("train", "val", "test"):
        document = json.load(archive.open(f"coco_partitions/instances_{partition}.json"))
        images = {int(row["id"]): row for row in document["images"]}
        annotations: dict[int, list[list[float]]] = defaultdict(list)
        for annotation in document["annotations"]:
            segmentation = annotation.get("segmentation")
            if not isinstance(segmentation, list):
                raise ValueError("Only explicit COCO polygon annotations are supported")
            for polygon in segmentation:
                if not isinstance(polygon, list):
                    raise ValueError("Only explicit COCO polygon annotations are supported")
                annotations[int(annotation["image_id"])].append(polygon)
        for image_id, image in images.items():
            key = (partition, str(image["file_name"]))
            if key in index:
                raise ValueError(f"Duplicate COCO image key: {key}")
            index[key] = {
                "width": int(image["width"]),
                "height": int(image["height"]),
                "polygons": annotations.get(image_id, []),
            }
    return index


def materialize(
    archive_path: Path, rows: list[dict[str, str]], image_size: int
) -> tuple[torch.Tensor, torch.Tensor]:
    images: list[np.ndarray] = []
    masks: list[np.ndarray] = []
    partition_alias = {"train": "train", "validation": "val", "val": "val", "test": "test"}
    with zipfile.ZipFile(archive_path) as archive:
        index = load_coco_index(archive)
        expected_keys = {
            (partition_alias[row["split"]], row["frame_id"])
            for row in rows
        }
        if expected_keys != set(index):
            raise ValueError("Manifest and COCO image inventories differ")
        for position, row in enumerate(rows, 1):
            partition = partition_alias.get(row["split"])
            if partition is None:
                raise ValueError(f"Unknown deposited partition: {row['split']}")
            key = (partition, row["frame_id"])
            metadata = index[key]
            payload = archive.read(f"dataset/images/{partition}/{row['frame_id']}")
            if hashlib.sha256(payload).hexdigest() != row["image_sha256"]:
                raise ValueError(f"Image digest mismatch: {row['frame_id']}")
            with Image.open(io.BytesIO(payload)) as source:
                if source.size != (metadata["width"], metadata["height"]):
                    raise ValueError(f"Image dimensions differ from COCO metadata: {row['frame_id']}")
                grayscale = source.convert("L").resize((image_size, image_size), Image.Resampling.BILINEAR)
                images.append(normalize_microscopy(np.asarray(grayscale)))
            masks.append(
                render_coco_polygons(
                    metadata["polygons"],
                    source_size=(metadata["width"], metadata["height"]),
                    output_size=image_size,
                )
            )
            if position % 250 == 0:
                print(json.dumps({"stage": "materialize", "images": position}), flush=True)
    image_tensor = torch.from_numpy(np.stack(images)).unsqueeze(1)
    mask_tensor = torch.from_numpy(np.stack(masks)).unsqueeze(1).float()
    return image_tensor, mask_tensor


def batch_indices(indices: torch.Tensor, batch_size: int):
    yield from indices.split(batch_size)


def augment_batch(
    images: torch.Tensor, masks: torch.Tensor, generator: torch.Generator
) -> tuple[torch.Tensor, torch.Tensor]:
    """Apply paired D4 geometry plus modest phase-contrast perturbations."""
    rotations = int(torch.randint(0, 4, (), generator=generator))
    augmented_images = torch.rot90(images, rotations, dims=(-2, -1))
    augmented_masks = torch.rot90(masks, rotations, dims=(-2, -1))
    if bool(torch.randint(0, 2, (), generator=generator)):
        augmented_images = torch.flip(augmented_images, dims=(-1,))
        augmented_masks = torch.flip(augmented_masks, dims=(-1,))
    gamma = 0.75 + 0.5 * torch.rand((len(images), 1, 1, 1), generator=generator)
    gain = 0.85 + 0.3 * torch.rand((len(images), 1, 1, 1), generator=generator)
    bias = -0.08 + 0.16 * torch.rand((len(images), 1, 1, 1), generator=generator)
    noise = 0.015 * torch.randn(augmented_images.shape, generator=generator)
    augmented_images = torch.clamp(augmented_images.pow(gamma) * gain + bias + noise, 0, 1)
    return augmented_images, augmented_masks


def validation_loss(
    model: CompactUNet,
    images: torch.Tensor,
    masks: torch.Tensor,
    indices: torch.Tensor,
    batch_size: int,
) -> float:
    model.eval()
    losses = []
    with torch.no_grad():
        for batch in batch_indices(indices, batch_size):
            losses.append(float(segmentation_loss(model(images[batch]), masks[batch])))
    return float(np.mean(losses))


def predict(
    model: CompactUNet, images: torch.Tensor, indices: torch.Tensor, batch_size: int
) -> tuple[list[np.ndarray], list[np.ndarray]]:
    model.eval()
    predictions = []
    disagreements = []
    with torch.no_grad():
        for batch in batch_indices(indices, batch_size):
            mean, disagreement = d4_predict(model, images[batch])
            predictions.extend(mean.squeeze(1).cpu().numpy())
            disagreements.extend(disagreement.squeeze(1).cpu().numpy())
    return predictions, disagreements


def score_partition(
    probabilities: list[np.ndarray],
    disagreements: list[np.ndarray],
    targets: list[np.ndarray],
    groups: list[str],
    *,
    threshold: float,
    min_gap_area_fraction: float,
    max_uncertain_fraction: float,
    max_mean_disagreement: float,
) -> dict[str, object]:
    probabilities = [
        suppress_small_gap(
            probability,
            threshold=threshold,
            min_area_fraction=min_gap_area_fraction,
        )
        for probability in probabilities
    ]
    metrics = [binary_mask_metrics(probability, target, threshold=threshold) for probability, target in zip(probabilities, targets, strict=True)]
    quality = [
        mask_quality_gate(
            probability,
            threshold=threshold,
            max_uncertain_fraction=max_uncertain_fraction,
            disagreement=disagreement,
            max_mean_disagreement=max_mean_disagreement,
        )
        for probability, disagreement in zip(probabilities, disagreements, strict=True)
    ]
    accepted = [index for index, item in enumerate(quality) if item["accepted"]]
    positive = [index for index, target in enumerate(targets) if np.asarray(target).any()]
    negative = [index for index, target in enumerate(targets) if not np.asarray(target).any()]
    predicted_empty = [not (probability >= threshold).any() for probability in probabilities]
    result: dict[str, object] = {
        "images": len(probabilities),
        "acquisition_groups": len(set(groups)),
        "group_mean_dice": grouped_mean([row["dice"] for row in metrics], groups),
        "group_mean_iou": grouped_mean([row["iou"] for row in metrics], groups),
        "positive_images": len(positive),
        "closed_negative_images": len(negative),
        "closed_negative_specificity": (
            None if not negative else float(np.mean([predicted_empty[index] for index in negative]))
        ),
        "accepted_images": len(accepted),
        "coverage": len(accepted) / len(probabilities),
        "rejection_reasons": {
            reason: sum(reason in item["reasons"] for item in quality)
            for reason in (
                "excessive_threshold_uncertainty",
                "fragmented_mask",
                "augmentation_inconsistency",
            )
        },
    }
    if accepted:
        result["accepted_group_mean_dice"] = grouped_mean(
            [metrics[index]["dice"] for index in accepted],
            [groups[index] for index in accepted],
        )
    else:
        result["accepted_group_mean_dice"] = None
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, default=Path("data/external/source/huvec_skov3_21779854/dataset.zip"))
    parser.add_argument("--receipt", type=Path, default=Path("data_registry/huvec_skov3_download_receipt.json"))
    parser.add_argument("--manifest", type=Path, default=Path("data_registry/huvec_skov3_segmentation_manifest.csv"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--image-size", type=int, default=96)
    parser.add_argument("--base-channels", type=int, default=8)
    parser.add_argument("--epochs", type=int, default=8)
    parser.add_argument("--batch-size", type=int, default=24)
    parser.add_argument("--learning-rate", type=float, default=2e-3)
    parser.add_argument("--validation-fraction", type=float, default=0.2)
    parser.add_argument("--seed", type=int, default=20261130)
    args = parser.parse_args()
    if args.image_size < 32 or args.image_size % 4 or args.epochs < 1 or args.batch_size < 1:
        raise ValueError("image-size must be >=32 and divisible by four; epochs and batch-size must be positive")
    args.output.mkdir(parents=True, exist_ok=False)

    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    torch.use_deterministic_algorithms(True)
    expected_bytes, expected_sha256 = expected_archive(args.receipt)
    if args.archive.stat().st_size != expected_bytes:
        raise ValueError("Archive byte length differs from verified receipt")
    print(json.dumps({"stage": "hash_archive", "bytes": expected_bytes}), flush=True)
    archive_sha256 = sha256_file(args.archive)
    if archive_sha256 != expected_sha256:
        raise ValueError("Archive SHA-256 differs from verified receipt")
    rows = load_manifest(args.manifest)
    manifest_sha256 = sha256_file(args.manifest)
    images, masks = materialize(args.archive, rows, args.image_size)

    huvec_groups = [row["movie_id"] for row in rows if row["cell_line"] == "HUVEC"]
    training_groups, validation_groups = stable_group_split(
        huvec_groups,
        validation_fraction=args.validation_fraction,
        salt=f"ca-jepa-segmentation-{args.seed}",
    )
    training_indices = torch.tensor(
        [index for index, row in enumerate(rows) if row["cell_line"] == "HUVEC" and row["movie_id"] in training_groups]
    )
    validation_indices = torch.tensor(
        [index for index, row in enumerate(rows) if row["cell_line"] == "HUVEC" and row["movie_id"] in validation_groups]
    )
    transfer_indices = torch.tensor([index for index, row in enumerate(rows) if row["cell_line"] == "SKOV-3"])
    if not len(training_indices) or not len(validation_indices) or not len(transfer_indices):
        raise ValueError("HUVEC fitting/validation or SKOV-3 transfer partition is empty")
    if training_groups & validation_groups:
        raise RuntimeError("HUVEC acquisition groups cross fitting and validation roles")

    protocol = {
        "status": "frozen_segmentation_development",
        "dataset": "huvec_skov3_zenodo_21779854_v2",
        "archive_sha256": archive_sha256,
        "manifest_sha256": manifest_sha256,
        "seed": args.seed,
        "image_size": args.image_size,
        "base_channels": args.base_channels,
        "epochs": args.epochs,
        "batch_size": args.batch_size,
        "learning_rate": args.learning_rate,
        "training_cell_line": "HUVEC",
        "transfer_cell_line": "SKOV-3",
        "training_images": len(training_indices),
        "validation_images": len(validation_indices),
        "transfer_images": len(transfer_indices),
        "training_groups": sorted(training_groups),
        "validation_groups": sorted(validation_groups),
        "transfer_groups": sorted({rows[index]["movie_id"] for index in transfer_indices.tolist()}),
        "selection_rule": "minimum HUVEC acquisition-held-out validation loss",
        "threshold_rule": "maximum HUVEC acquisition-group mean Dice over threshold and minimum-gap grid",
        "qc_rule": "95th percentile HUVEC validation uncertainty and D4 disagreement plus fragmentation gate",
        "augmentation": "paired random D4 geometry plus gamma/gain/bias/noise; D4 averaged inference",
        "claim_boundary": "Segmentation engineering and cross-cell-line development check only; not forecasting confirmation.",
    }
    (args.output / "protocol.json").write_text(json.dumps(protocol, indent=2, sort_keys=True) + "\n")

    model = CompactUNet(base_channels=args.base_channels)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate, weight_decay=1e-4)
    generator = torch.Generator().manual_seed(args.seed + 1)
    history = []
    best_loss = float("inf")
    best_epoch = -1
    best_state = None
    started = time.monotonic()
    for epoch in range(args.epochs):
        model.train()
        losses = []
        order = training_indices[torch.randperm(len(training_indices), generator=generator)]
        for batch in batch_indices(order, args.batch_size):
            augmented_images, augmented_masks = augment_batch(images[batch], masks[batch], generator)
            loss = segmentation_loss(model(augmented_images), augmented_masks)
            if not torch.isfinite(loss):
                raise FloatingPointError("Nonfinite segmentation objective")
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
            optimizer.step()
            losses.append(float(loss.detach()))
        score = validation_loss(model, images, masks, validation_indices, args.batch_size)
        row = {"epoch": epoch, "training_loss": float(np.mean(losses)), "validation_loss": score}
        history.append(row)
        print(json.dumps(row), flush=True)
        (args.output / "history.json").write_text(json.dumps(history, indent=2) + "\n")
        if score < best_loss:
            best_loss = score
            best_epoch = epoch
            best_state = copy.deepcopy(model.state_dict())
    if best_state is None:
        raise RuntimeError("No finite checkpoint was selected")
    model.load_state_dict(best_state)

    validation_probabilities, validation_disagreements = predict(
        model, images, validation_indices, args.batch_size
    )
    validation_targets = [masks[index, 0].numpy() for index in validation_indices.tolist()]
    validation_group_names = [rows[index]["movie_id"] for index in validation_indices.tolist()]
    selection_scores = {}
    selected_score = -float("inf")
    selected_threshold = 0.5
    min_gap_area_fraction = 0.0
    for threshold in np.linspace(0.3, 0.7, 9):
        for area_fraction in np.linspace(0, 0.2, 21):
            processed = [
                suppress_small_gap(
                    probability,
                    threshold=float(threshold),
                    min_area_fraction=float(area_fraction),
                )
                for probability in validation_probabilities
            ]
            score = grouped_mean(
                [
                    binary_mask_metrics(probability, target, threshold=float(threshold))["dice"]
                    for probability, target in zip(processed, validation_targets, strict=True)
                ],
                validation_group_names,
            )
            key = f"threshold={threshold:.3f},min_area={area_fraction:.3f}"
            selection_scores[key] = score
            if score > selected_score:
                selected_score = score
                selected_threshold = float(threshold)
                min_gap_area_fraction = float(area_fraction)
    processed_validation_probabilities = [
        suppress_small_gap(
            probability,
            threshold=selected_threshold,
            min_area_fraction=min_gap_area_fraction,
        )
        for probability in validation_probabilities
    ]
    validation_uncertainty = [
        float(np.mean(np.abs(probability - selected_threshold) <= 0.1))
        for probability in processed_validation_probabilities
    ]
    max_uncertain_fraction = float(min(1.0, np.quantile(validation_uncertainty, 0.95) + 1e-8))
    validation_mean_disagreement = [float(values.mean()) for values in validation_disagreements]
    max_mean_disagreement = float(np.quantile(validation_mean_disagreement, 0.95) + 1e-8)

    transfer_probabilities, transfer_disagreements = predict(model, images, transfer_indices, args.batch_size)
    transfer_targets = [masks[index, 0].numpy() for index in transfer_indices.tolist()]
    transfer_groups = [rows[index]["movie_id"] for index in transfer_indices.tolist()]
    validation_metrics = score_partition(
        validation_probabilities,
        validation_disagreements,
        validation_targets,
        validation_group_names,
        threshold=selected_threshold,
        min_gap_area_fraction=min_gap_area_fraction,
        max_uncertain_fraction=max_uncertain_fraction,
        max_mean_disagreement=max_mean_disagreement,
    )
    transfer_metrics = score_partition(
        transfer_probabilities,
        transfer_disagreements,
        transfer_targets,
        transfer_groups,
        threshold=selected_threshold,
        min_gap_area_fraction=min_gap_area_fraction,
        max_uncertain_fraction=max_uncertain_fraction,
        max_mean_disagreement=max_mean_disagreement,
    )

    mean_training_mask = masks[training_indices].mean(0)[0].numpy()
    mean_mask_metrics = [
        binary_mask_metrics(mean_training_mask, target, threshold=0.5)["dice"] for target in transfer_targets
    ]
    empty_metrics = [binary_mask_metrics(np.zeros_like(target), target, threshold=0.5)["dice"] for target in transfer_targets]
    comparators = {
        "mean_huvec_training_mask_group_mean_dice": grouped_mean(mean_mask_metrics, transfer_groups),
        "empty_mask_group_mean_dice": grouped_mean(empty_metrics, transfer_groups),
    }

    checkpoint = {
        "model_state": best_state,
        "model_config": {"input_channels": 1, "base_channels": args.base_channels},
        "image_size": args.image_size,
        "normalization": "per-image 1st/99th percentile clipping to [0,1]",
        "threshold": selected_threshold,
        "postprocessing": {"min_gap_area_fraction": min_gap_area_fraction},
        "quality": {
            "uncertainty_margin": 0.1,
            "max_uncertain_fraction": max_uncertain_fraction,
            "max_components": 8,
            "max_mean_disagreement": max_mean_disagreement,
        },
        "archive_sha256": archive_sha256,
        "manifest_sha256": manifest_sha256,
        "selected_epoch": best_epoch,
        "claim_boundary": protocol["claim_boundary"],
    }
    torch.save(checkpoint, args.output / "checkpoint.pt")
    checkpoint_sha256 = sha256_file(args.output / "checkpoint.pt")
    receipt = {
        "status": "completed_development_only",
        "selected_epoch": best_epoch,
        "selected_validation_loss": best_loss,
        "selected_threshold": selected_threshold,
        "min_gap_area_fraction": min_gap_area_fraction,
        "selection_score": selected_score,
        "selection_scores": selection_scores,
        "max_uncertain_fraction": max_uncertain_fraction,
        "max_mean_disagreement": max_mean_disagreement,
        "validation": validation_metrics,
        "skov3_transfer": transfer_metrics,
        "skov3_comparators": comparators,
        "parameters": sum(parameter.numel() for parameter in model.parameters()),
        "checkpoint_sha256": checkpoint_sha256,
        "elapsed_seconds": time.monotonic() - started,
        "claim_boundary": protocol["claim_boundary"],
    }
    (args.output / "receipt.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    (args.output / "MODEL_CARD.md").write_text(
        "# Compact wound-gap segmenter\n\n"
        "This CPU-sized U-Net was fit on HUVEC images with whole acquisition units held out for "
        "validation. Its threshold and abstention limit were selected only on HUVEC validation units, "
        "then evaluated on SKOV-3 as a development transfer check. It is not an independently confirmed "
        "medical model and does not resolve cohort custody, authoritative parent grouping, outcome sealing, "
        "or external confirmation. Rejected masks must remain explicit failures; they must not be silently "
        "imputed or dropped.\n"
    )
    print(json.dumps(receipt, indent=2), flush=True)


if __name__ == "__main__":
    main()
