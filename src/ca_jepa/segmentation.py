"""Compact wound-gap segmentation with explicit group splits and abstention.

This module is an engineering component for development data.  A trained
segmenter does not make an external cohort independent and must not be used to
open or tune against sealed confirmation outcomes.
"""
from __future__ import annotations

import hashlib
from collections.abc import Iterable, Sequence

import numpy as np
import torch
from PIL import Image, ImageDraw
from scipy import ndimage  # type: ignore[import-untyped]
from torch import nn
from torch.nn import functional as F


class _DoubleConv(nn.Sequential):
    def __init__(self, input_channels: int, output_channels: int):
        groups = min(4, output_channels)
        super().__init__(
            nn.Conv2d(input_channels, output_channels, kernel_size=3, padding=1, bias=False),
            nn.GroupNorm(groups, output_channels),
            nn.SiLU(),
            nn.Conv2d(output_channels, output_channels, kernel_size=3, padding=1, bias=False),
            nn.GroupNorm(groups, output_channels),
            nn.SiLU(),
        )


class CompactUNet(nn.Module):
    """Small two-level U-Net suitable for CPU inference and constrained disks."""

    def __init__(self, input_channels: int = 1, base_channels: int = 8):
        super().__init__()
        if input_channels < 1 or base_channels < 4 or base_channels % 4:
            raise ValueError("input_channels must be positive and base_channels a multiple of four")
        self.encoder_1 = _DoubleConv(input_channels, base_channels)
        self.encoder_2 = _DoubleConv(base_channels, base_channels * 2)
        self.bottleneck = _DoubleConv(base_channels * 2, base_channels * 4)
        self.decoder_2 = _DoubleConv(base_channels * 6, base_channels * 2)
        self.decoder_1 = _DoubleConv(base_channels * 3, base_channels)
        self.output = nn.Conv2d(base_channels, 1, kernel_size=1)

    def forward(self, images: torch.Tensor) -> torch.Tensor:
        level_1 = self.encoder_1(images)
        level_2 = self.encoder_2(F.max_pool2d(level_1, 2))
        latent = self.bottleneck(F.max_pool2d(level_2, 2))
        decoded_2 = F.interpolate(latent, size=level_2.shape[-2:], mode="bilinear", align_corners=False)
        decoded_2 = self.decoder_2(torch.cat((decoded_2, level_2), dim=1))
        decoded_1 = F.interpolate(decoded_2, size=level_1.shape[-2:], mode="bilinear", align_corners=False)
        return self.output(self.decoder_1(torch.cat((decoded_1, level_1), dim=1)))


class UNetGN16(nn.Module):
    """Four-level GroupNorm-SiLU U-Net used as the larger scratch baseline."""

    def __init__(self, input_channels: int = 1):
        super().__init__()
        if input_channels < 1:
            raise ValueError("input_channels must be positive")
        self.encoder_1 = _DoubleConv(input_channels, 16)
        self.encoder_2 = _DoubleConv(16, 32)
        self.encoder_3 = _DoubleConv(32, 64)
        self.encoder_4 = _DoubleConv(64, 128)
        self.bottleneck = _DoubleConv(128, 256)
        self.decoder_4 = _DoubleConv(256 + 128, 128)
        self.decoder_3 = _DoubleConv(128 + 64, 64)
        self.decoder_2 = _DoubleConv(64 + 32, 32)
        self.decoder_1 = _DoubleConv(32 + 16, 16)
        self.output = nn.Conv2d(16, 1, kernel_size=1)

    def forward(self, images: torch.Tensor) -> torch.Tensor:
        level_1 = self.encoder_1(images)
        level_2 = self.encoder_2(F.max_pool2d(level_1, 2))
        level_3 = self.encoder_3(F.max_pool2d(level_2, 2))
        level_4 = self.encoder_4(F.max_pool2d(level_3, 2))
        values = self.bottleneck(F.max_pool2d(level_4, 2))
        for skip, decoder in (
            (level_4, self.decoder_4),
            (level_3, self.decoder_3),
            (level_2, self.decoder_2),
            (level_1, self.decoder_1),
        ):
            values = F.interpolate(values, size=skip.shape[-2:], mode="bilinear", align_corners=False)
            values = decoder(torch.cat((values, skip), dim=1))
        return self.output(values)


class _ASPPBranch(nn.Sequential):
    def __init__(self, input_channels: int, output_channels: int, dilation: int):
        kernel_size = 1 if dilation == 1 else 3
        padding = 0 if dilation == 1 else dilation
        super().__init__(
            nn.Conv2d(
                input_channels,
                output_channels,
                kernel_size=kernel_size,
                padding=padding,
                dilation=dilation,
                bias=False,
            ),
            nn.GroupNorm(8, output_channels),
            nn.SiLU(),
        )


class DeepLabV3PlusR18(nn.Module):
    """Single-channel DeepLabV3+ control with an output-stride-16 ResNet-18.

    ImageNet initialization is opt-in because enabling it may download weights.
    Qualification and CI instantiate this architecture from local random weights.
    """

    def __init__(self, input_channels: int = 1, *, pretrained: bool = False):
        super().__init__()
        if input_channels != 1:
            raise ValueError("DeepLabV3PlusR18 is frozen to one microscopy channel")
        try:
            from torchvision.models import ResNet18_Weights, resnet18
        except ImportError as error:  # pragma: no cover - exercised by packaging environments
            raise ImportError("DeepLabV3PlusR18 requires the research extra with torchvision") from error

        weights = ResNet18_Weights.DEFAULT if pretrained else None
        backbone = resnet18(weights=weights)
        original_stem = backbone.conv1
        backbone.conv1 = nn.Conv2d(
            1,
            original_stem.out_channels,
            kernel_size=original_stem.kernel_size,
            stride=original_stem.stride,
            padding=original_stem.padding,
            bias=False,
        )
        with torch.no_grad():
            backbone.conv1.weight.copy_(original_stem.weight.mean(dim=1, keepdim=True))
        # ResNet-18 cannot use torchvision's dilated BasicBlock path. Removing
        # the final stride yields a documented output stride of 16.
        backbone.layer4[0].conv1.stride = (1, 1)
        backbone.layer4[0].downsample[0].stride = (1, 1)
        self.stem = nn.Sequential(backbone.conv1, backbone.bn1, backbone.relu, backbone.maxpool)
        self.layer1 = backbone.layer1
        self.layer2 = backbone.layer2
        self.layer3 = backbone.layer3
        self.layer4 = backbone.layer4
        self.aspp = nn.ModuleList([_ASPPBranch(512, 64, rate) for rate in (1, 6, 12, 18)])
        self.aspp_projection = nn.Sequential(
            nn.Conv2d(256, 256, kernel_size=1, bias=False),
            nn.GroupNorm(16, 256),
            nn.SiLU(),
        )
        self.low_level_projection = nn.Sequential(
            nn.Conv2d(64, 48, kernel_size=1, bias=False),
            nn.GroupNorm(8, 48),
            nn.SiLU(),
        )
        self.decoder = nn.Sequential(
            nn.Conv2d(304, 256, kernel_size=3, padding=1, bias=False),
            nn.GroupNorm(16, 256),
            nn.SiLU(),
            nn.Conv2d(256, 256, kernel_size=3, padding=1, bias=False),
            nn.GroupNorm(16, 256),
            nn.SiLU(),
            nn.Conv2d(256, 1, kernel_size=1),
        )

    def forward(self, images: torch.Tensor) -> torch.Tensor:
        input_size = images.shape[-2:]
        values = self.stem(images)
        low_level = self.layer1(values)
        values = self.layer2(low_level)
        values = self.layer3(values)
        values = self.layer4(values)
        values = self.aspp_projection(torch.cat([branch(values) for branch in self.aspp], dim=1))
        values = F.interpolate(values, size=low_level.shape[-2:], mode="bilinear", align_corners=False)
        values = self.decoder(torch.cat((values, self.low_level_projection(low_level)), dim=1))
        return F.interpolate(values, size=input_size, mode="bilinear", align_corners=False)


def stable_group_split(
    groups: Iterable[str], *, validation_fraction: float = 0.2, salt: str = "ca-jepa-segmentation-v1"
) -> tuple[set[str], set[str]]:
    """Deterministically split whole acquisition groups without frame leakage."""
    unique = sorted(set(groups))
    if len(unique) < 2:
        raise ValueError("At least two acquisition groups are required")
    if not 0 < validation_fraction < 1:
        raise ValueError("validation_fraction must be strictly between zero and one")
    ranked = sorted(unique, key=lambda group: hashlib.sha256(f"{salt}\0{group}".encode()).digest())
    validation_count = max(1, min(len(unique) - 1, round(len(unique) * validation_fraction)))
    validation = set(ranked[:validation_count])
    training = set(ranked[validation_count:])
    if training & validation or training | validation != set(unique):
        raise RuntimeError("Group partition construction failed")
    return training, validation


def normalize_microscopy(image: np.ndarray) -> np.ndarray:
    """Robustly normalize a finite 2-D microscopy image to [0, 1]."""
    values = np.asarray(image, dtype=np.float32)
    if values.ndim != 2 or not values.size or not np.isfinite(values).all():
        raise ValueError("Expected a finite nonempty 2-D microscopy image")
    low, high = np.percentile(values, (1, 99))
    if high <= low:
        return np.zeros_like(values, dtype=np.float32)
    return np.clip((values - low) / (high - low), 0, 1).astype(np.float32)


def render_coco_polygons(
    polygons: Sequence[Sequence[float]], *, source_size: tuple[int, int], output_size: int
) -> np.ndarray:
    """Rasterize COCO polygon coordinates into a square Boolean wound mask."""
    width, height = source_size
    if width < 1 or height < 1 or output_size < 1:
        raise ValueError("Positive source and output dimensions are required")
    canvas = Image.new("1", (output_size, output_size), 0)
    draw = ImageDraw.Draw(canvas)
    for polygon in polygons:
        coordinates = np.asarray(polygon, dtype=float)
        if coordinates.ndim != 1 or len(coordinates) < 6 or len(coordinates) % 2:
            raise ValueError("COCO polygons must contain at least three coordinate pairs")
        if not np.isfinite(coordinates).all():
            raise ValueError("COCO polygon coordinates must be finite")
        points = [
            (float(x) * output_size / width, float(y) * output_size / height)
            for x, y in coordinates.reshape(-1, 2)
        ]
        draw.polygon(points, fill=1)
    return np.asarray(canvas, dtype=bool)


def segmentation_loss(logits: torch.Tensor, targets: torch.Tensor, *, reduction: str = "mean") -> torch.Tensor:
    """Per-image BCE plus soft Dice, including valid all-negative masks.

    ``none`` permits acquisition-balanced weighting. BCE is unweighted across
    pixels; it is not a foreground/class-balanced objective.
    """
    if logits.shape != targets.shape or logits.ndim != 4 or logits.shape[1] != 1:
        raise ValueError("Logits and targets must have matching NCHW single-channel shapes")
    probabilities = torch.sigmoid(logits)
    intersection = (probabilities * targets).flatten(1).sum(1)
    denominator = probabilities.flatten(1).sum(1) + targets.flatten(1).sum(1)
    dice_loss = 1 - (2 * intersection + 1) / (denominator + 1)
    values = F.binary_cross_entropy_with_logits(logits, targets, reduction="none").flatten(1).mean(1) + dice_loss
    if reduction == "none":
        return values
    if reduction != "mean":
        raise ValueError("reduction must be mean or none")
    return values.mean()


def binary_mask_metrics(
    probabilities: np.ndarray, target: np.ndarray, *, threshold: float
) -> dict[str, float]:
    """Compute per-image Dice and IoU, defining two empty masks as perfect."""
    predicted = np.asarray(probabilities) >= threshold
    observed = np.asarray(target, dtype=bool)
    if predicted.shape != observed.shape or predicted.ndim != 2:
        raise ValueError("Probability and target masks must be matching 2-D arrays")
    intersection = int(np.count_nonzero(predicted & observed))
    predicted_count = int(predicted.sum())
    observed_count = int(observed.sum())
    union = predicted_count + observed_count - intersection
    dice = 1.0 if predicted_count + observed_count == 0 else 2 * intersection / (predicted_count + observed_count)
    iou = 1.0 if union == 0 else intersection / union
    return {"dice": float(dice), "iou": float(iou)}


def suppress_small_gap(
    probabilities: np.ndarray, *, threshold: float, min_area_fraction: float
) -> np.ndarray:
    """Map a sub-resolution predicted gap to an explicit closed-negative mask."""
    values = np.asarray(probabilities, dtype=float)
    if values.ndim != 2 or not values.size or not np.isfinite(values).all():
        raise ValueError("A finite nonempty 2-D probability map is required")
    if np.any((values < 0) | (values > 1)) or not 0 < threshold < 1:
        raise ValueError("Invalid probabilities or threshold")
    if not 0 <= min_area_fraction < 1:
        raise ValueError("min_area_fraction must lie in [0, 1)")
    if float(np.mean(values >= threshold)) < min_area_fraction:
        return np.zeros_like(values)
    return values.copy()


def mask_quality_gate(
    probabilities: np.ndarray,
    *,
    threshold: float,
    uncertainty_margin: float = 0.1,
    max_uncertain_fraction: float = 0.35,
    max_components: int = 8,
    disagreement: np.ndarray | None = None,
    max_mean_disagreement: float | None = None,
) -> dict[str, object]:
    """Fail closed on uncertain or fragmented predicted masks.

    Empty predictions are allowed because the deposit contains explicitly
    closed negative images.  This gate detects model uncertainty and gross
    fragmentation; it does not certify biological correctness.
    """
    values = np.asarray(probabilities, dtype=float)
    if values.ndim != 2 or not values.size or not np.isfinite(values).all():
        raise ValueError("A finite nonempty 2-D probability map is required")
    if np.any((values < 0) | (values > 1)):
        raise ValueError("Probabilities must lie in [0, 1]")
    if not 0 < threshold < 1 or not 0 < uncertainty_margin < 0.5:
        raise ValueError("Invalid threshold or uncertainty margin")
    if (
        not 0 <= max_uncertain_fraction <= 1
        or isinstance(max_components, (bool, np.bool_))
        or not isinstance(max_components, (int, np.integer))
        or max_components < 1
    ):
        raise ValueError("Invalid quality limits")
    mask = values >= threshold
    _, components = ndimage.label(mask)
    uncertain_fraction = float(np.mean(np.abs(values - threshold) <= uncertainty_margin))
    reasons = []
    if uncertain_fraction > max_uncertain_fraction:
        reasons.append("excessive_threshold_uncertainty")
    if components > max_components:
        reasons.append("fragmented_mask")
    mean_disagreement = None
    if disagreement is not None:
        disagreement_values = np.asarray(disagreement, dtype=float)
        if disagreement_values.shape != values.shape or not np.isfinite(disagreement_values).all():
            raise ValueError("Disagreement must be finite and match the probability map")
        if np.any(disagreement_values < 0):
            raise ValueError("Disagreement cannot be negative")
        if (
            max_mean_disagreement is None
            or not np.isfinite(max_mean_disagreement)
            or max_mean_disagreement < 0
        ):
            raise ValueError("A finite nonnegative disagreement limit is required")
        mean_disagreement = float(disagreement_values.mean())
        if mean_disagreement > max_mean_disagreement:
            reasons.append("augmentation_inconsistency")
    return {
        "accepted": not reasons,
        "reasons": reasons,
        "area_fraction": float(mask.mean()),
        "components": int(components),
        "uncertain_fraction": uncertain_fraction,
        "mean_disagreement": mean_disagreement,
    }


def d4_predict(model: nn.Module, images: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
    """Average the eight rotations/reflections and return equivariance disagreement."""
    if images.ndim != 4 or images.shape[-1] != images.shape[-2]:
        raise ValueError("D4 prediction requires square NCHW images")
    aligned = []
    for rotations in range(4):
        rotated = torch.rot90(images, rotations, dims=(-2, -1))
        for reflected in (False, True):
            transformed = torch.flip(rotated, dims=(-1,)) if reflected else rotated
            probabilities = torch.sigmoid(model(transformed))
            if reflected:
                probabilities = torch.flip(probabilities, dims=(-1,))
            aligned.append(torch.rot90(probabilities, -rotations, dims=(-2, -1)))
    stacked = torch.stack(aligned)
    return stacked.mean(0), stacked.std(0, correction=0)


def grouped_mean(values: Sequence[float], groups: Sequence[str]) -> float:
    """Average within acquisition group before averaging across groups."""
    if len(values) != len(groups) or not values:
        raise ValueError("Nonempty paired values and groups are required")
    grouped: dict[str, list[float]] = {}
    for value, group in zip(values, groups, strict=True):
        if not np.isfinite(value) or not group:
            raise ValueError("Finite values and nonempty groups are required")
        grouped.setdefault(group, []).append(float(value))
    return float(np.mean([np.mean(group_values) for group_values in grouped.values()]))
