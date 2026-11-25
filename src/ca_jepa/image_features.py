"""Deterministic, training-free image summaries for small external benchmarks."""
from __future__ import annotations

import io
from typing import Final

import numpy as np
from PIL import Image


IMAGE_FEATURE_NAMES: Final = (
    "mean",
    "std",
    "q05",
    "q25",
    "q50",
    "q75",
    "q95",
    "gradient_mean",
    "gradient_std",
    *(f"thumbnail_{row}_{column}" for row in range(4) for column in range(4)),
)


def extract_image_features(content: bytes) -> np.ndarray:
    """Extract intensity, edge and coarse spatial summaries from one image."""
    with Image.open(io.BytesIO(content)) as image:
        gray = image.convert("L")
        resized = gray.resize((64, 64), Image.Resampling.BILINEAR)
        thumbnail = gray.resize((4, 4), Image.Resampling.BOX)
        values = np.asarray(resized, dtype=np.float64) / 255.0
        coarse = np.asarray(thumbnail, dtype=np.float64).ravel() / 255.0
    gradient_y, gradient_x = np.gradient(values)
    gradient = np.hypot(gradient_x, gradient_y)
    quantiles = np.quantile(values, [0.05, 0.25, 0.5, 0.75, 0.95])
    result = np.concatenate(
        [
            np.asarray([values.mean(), values.std()]),
            quantiles,
            np.asarray([gradient.mean(), gradient.std()]),
            coarse,
        ]
    )
    if result.shape != (len(IMAGE_FEATURE_NAMES),) or not np.isfinite(result).all():
        raise ValueError("Image feature extraction produced an invalid vector")
    return result
