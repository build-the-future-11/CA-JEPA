"""Acquisition-balanced training and source-declared imaging augmentation."""
from __future__ import annotations

import numpy as np
import torch
from torch.nn import functional as F

from .segmentation import segmentation_loss


def acquisition_weights(groups):
    labels = np.asarray(groups)
    if labels.ndim != 1 or not len(labels) or any(not str(g) for g in labels):
        raise ValueError("Nonempty acquisition labels required")
    _, inverse, counts = np.unique(labels, return_inverse=True, return_counts=True)
    weights = 1.0 / counts[inverse]
    return torch.tensor(weights / weights.mean(), dtype=torch.float32)


def robust_photometry(images, generator):
    """Perturb inputs only; target geometry is unchanged.

    Per-image planar illumination and shared batch resolution loss model two
    observed failure modes. A 64-pixel image cannot recover missing detail;
    robustness to this transform is measured, never assumed.
    """
    n, _, h, w = images.shape
    horizontal = torch.linspace(-1, 1, w, device=images.device)[None, None, None]
    vertical = torch.linspace(-1, 1, h, device=images.device)[None, None, :, None]
    slope = .6 * (2 * torch.rand((n, 2, 1, 1), generator=generator, device=images.device) - 1)
    field = 1 + slope[:, 0:1] * horizontal + slope[:, 1:2] * vertical
    value = (images * field.clamp_min(.2)).clamp(0, 1)
    if bool(torch.rand((), generator=generator, device=images.device) < .5):
        size = max(16, int(h * (.5 + .5 * float(torch.rand((), generator=generator, device=images.device)))))
        value = F.interpolate(value, size=(size, size), mode="bilinear", align_corners=False, antialias=True)
        value = F.interpolate(value, size=(h, w), mode="bilinear", align_corners=False)
    return value


def area_aware_loss(logits, targets, *, area_weight=1.0):
    if not np.isfinite(area_weight) or area_weight < 0:
        raise ValueError("Nonnegative finite area weight required")
    values = segmentation_loss(logits, targets, reduction="none")
    if area_weight:
        area_error = (logits.sigmoid().mean((1, 2, 3)) - targets.mean((1, 2, 3))).abs()
        values = values + area_weight * area_error
    return values
