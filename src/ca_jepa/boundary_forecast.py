"""Causal wound-boundary forecasts; no future masks or fitted coefficients."""
from __future__ import annotations

import numpy as np
from scipy.ndimage import distance_transform_edt

METHODS = (
    "uniform_exponential", "uniform_linear", "erosion_exponential",
    "erosion_linear", "distance_velocity", "pixel_velocity",
)


def _distance(mask: np.ndarray) -> np.ndarray:
    # Reflect padding avoids treating the camera crop as a wound boundary.
    if not mask.any():
        return np.full(mask.shape, -float(max(mask.shape)))
    if mask.all():
        return np.full(mask.shape, float(max(mask.shape)))
    pad = max(mask.shape)
    padded = np.pad(mask, pad, mode="reflect")
    distance = distance_transform_edt(padded) - distance_transform_edt(~padded)
    distance -= 0.5 * np.sign(distance)
    return distance[pad:pad + mask.shape[0], pad:pad + mask.shape[1]]


def forecast_boundary(
    prefix_masks: np.ndarray, areas: np.ndarray, times: np.ndarray,
    future: float, method: str,
) -> np.ndarray:
    """Project the last two observations into a full-resolution occupancy field.

    Erosion retains deepest pixels to meet a causal scalar area projection;
    equal-distance ties share fractional occupancy, avoiding scan-order bias.
    """
    masks = np.asarray(prefix_masks)
    areas = np.asarray(areas, dtype=float)
    times = np.asarray(times, dtype=float)
    if (masks.ndim != 3 or min(masks.shape) == 0 or len(masks) < 2
            or areas.shape != (len(masks),) or times.shape != areas.shape
            or not np.isfinite(masks).all() or not np.isin(masks, [0, 1]).all()
            or not np.isfinite(areas).all() or np.any(areas < 0) or np.any(areas > 100)
            or not np.isfinite(times).all() or np.any(np.diff(times) <= 0)
            or not np.isfinite(future) or future < times[-1] or method not in METHODS):
        raise ValueError("Invalid causal prefix, forecast time, or method")
    masks = masks.astype(bool)
    last = masks[-1].astype(float)
    horizon = (future - times[-1]) / (times[-1] - times[-2])
    if horizon == 0:
        return last
    if areas[-1] == 0 or not last.any():
        return np.zeros_like(last)
    if method == "pixel_velocity":
        return np.clip(last + horizon * (last - masks[-2].astype(float)), 0, 1)
    if method == "distance_velocity":
        distance = _distance(masks[-1])
        projected = distance + horizon * np.minimum(0, distance - _distance(masks[-2]))
        return np.clip(projected + 0.5, 0, 1) * last
    if method.endswith("exponential"):
        factor = min(1.0, areas[-1] / max(areas[-2], 1e-12)) ** horizon
    else:
        factor = float(np.clip(1 + horizon * (areas[-1] - areas[-2]) / areas[-1], 0, 1))
    if method.startswith("uniform"):
        return last * factor
    mass = last.sum() * factor
    if mass <= 0:
        return np.zeros_like(last)
    if mass >= last.sum():
        return last
    distance = _distance(masks[-1])
    inside = distance[masks[-1]]
    values, counts = np.unique(inside, return_counts=True)
    cumulative = np.cumsum(counts[::-1])
    index = int(np.searchsorted(cumulative, mass))
    threshold = values[::-1][index]
    result = (distance > threshold).astype(float) * last
    tied = (distance == threshold) & masks[-1]
    result[tied] = (mass - result.sum()) / tied.sum()
    return result


def coarse_occupancy(field: np.ndarray) -> np.ndarray:
    """Average a 256x256 occupancy field onto the historical 8x8 endpoint."""
    field = np.asarray(field, dtype=float)
    if field.shape != (256, 256) or not np.isfinite(field).all() or np.any((field < 0) | (field > 1)):
        raise ValueError("Expected finite 256x256 occupancy in [0,1]")
    return field.reshape(8, 32, 8, 32).mean((1, 3))
