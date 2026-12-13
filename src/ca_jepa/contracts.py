"""Standalone data/forecast contracts, not integrated into the trained models.

These helpers enforce chronology, spatial coverage, endpoint missingness, and
split-aware support diagnostics. They do not establish annotation or biological
validity. All times for one experiment use the same declared experiment clock.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import math
from typing import Mapping

import numpy as np


def _finite(*values):
    if not all(math.isfinite(float(value)) for value in values):
        raise ValueError("Contract values must be finite")


@dataclass(frozen=True)
class IssuedForecast:
    forecast_id: str
    experiment_id: str
    issued_at: float
    input_cutoff: float
    target_time: float
    value: float


@dataclass(frozen=True)
class AvailableObservation:
    experiment_id: str
    target_time: float
    available_at: float
    value: float


@dataclass(frozen=True)
class ObservedResidual:
    forecast_id: str
    issued_at: float
    target_time: float
    available_at: float
    residual: float  # observation minus the originally issued forecast


@dataclass(frozen=True)
class PrequentialFeatures:
    available: bool
    count: int
    mean_signed: float
    mean_absolute: float
    latest_signed: float
    age_since_latest_available: float

    def vector(self):
        """Signed/absolute/latest residual, log age, explicit availability, count."""
        return np.asarray([self.mean_signed, self.mean_absolute, self.latest_signed,
                           math.log1p(self.age_since_latest_available), float(self.available),
                           float(self.count)], dtype=np.float64)


class PrequentialLedger:
    """Append-only event ledger; values cannot be revised after they are issued.

    Issue/observation events must arrive in nondecreasing availability-time order.
    Earlier-cutoff queries remain possible after later observations arrive.
    Measurement corrections need a separately versioned ledger; this one refuses
    replacements rather than retrospectively rewriting scored forecasts.
    """
    def __init__(self):
        self._forecasts = {}
        self._observations = {}
        self._event_time = {}

    @property
    def forecasts(self):
        return tuple(self._forecasts.values())

    @property
    def observations(self):
        return tuple(self._observations.values())

    def issue(self, record: IssuedForecast):
        _finite(record.issued_at, record.input_cutoff, record.target_time, record.value)
        if not record.forecast_id or not record.experiment_id:
            raise ValueError("Forecast and experiment identifiers are required")
        if record.input_cutoff > record.issued_at or record.target_time <= record.issued_at:
            raise ValueError("Forecast must be issued after its input cutoff and strictly before its target")
        if record.forecast_id in self._forecasts:
            raise ValueError("Issued forecasts are immutable; duplicate forecast_id")
        if record.issued_at < self._event_time.get(record.experiment_id, -math.inf):
            raise ValueError("Retrospective forecast insertion is prohibited")
        self._forecasts[record.forecast_id] = record
        self._event_time[record.experiment_id] = record.issued_at

    def observe(self, record: AvailableObservation):
        _finite(record.target_time, record.available_at, record.value)
        if not record.experiment_id or record.available_at < record.target_time:
            raise ValueError("Observation availability cannot precede the measured target time")
        key = (record.experiment_id, record.target_time)
        if key in self._observations:
            raise ValueError("Observations are immutable; use a new version for corrected measurements")
        if record.available_at < self._event_time.get(record.experiment_id, -math.inf):
            raise ValueError("Retrospective observation insertion is prohibited")
        self._observations[key] = record
        self._event_time[record.experiment_id] = record.available_at

    def residuals_at(self, experiment_id, cutoff, max_records=8):
        _finite(cutoff)
        if not isinstance(max_records, int) or max_records < 1:
            raise ValueError("max_records must be a positive integer")
        residuals = []
        for forecast in self._forecasts.values():
            observation = self._observations.get((forecast.experiment_id, forecast.target_time))
            if (forecast.experiment_id == experiment_id and observation is not None
                    and forecast.issued_at <= cutoff and observation.available_at <= cutoff):
                residuals.append(ObservedResidual(forecast.forecast_id, forecast.issued_at, forecast.target_time,
                                                   observation.available_at, observation.value - forecast.value))
        residuals.sort(key=lambda r: (r.available_at, r.target_time, r.issued_at, r.forecast_id))
        return tuple(residuals[-max_records:])

    def features_at(self, experiment_id, cutoff, max_records=8):
        residuals = self.residuals_at(experiment_id, cutoff, max_records)
        if not residuals:
            return PrequentialFeatures(False, 0, 0., 0., 0., 0.)
        values = np.asarray([r.residual for r in residuals])
        return PrequentialFeatures(True, len(values), float(values.mean()), float(np.abs(values).mean()),
                                   residuals[-1].residual, float(cutoff - residuals[-1].available_at))


@dataclass(frozen=True)
class TileGeometry:
    row: int
    column: int
    y0: int
    x0: int
    valid_height: int
    valid_width: int
    area_weight: float


@dataclass(frozen=True)
class FixedTiles:
    pixels: np.ndarray  # [number_of_tiles, ..., tile_height, tile_width]
    valid_mask: np.ndarray  # padding mask, not an intensity-derived biological mask
    geometry: tuple[TileGeometry, ...]
    original_shape: tuple[int, ...]

    @property
    def area_weights(self):
        return np.asarray([g.area_weight for g in self.geometry], dtype=np.float64)


def validate_tile_coverage(tiles: FixedTiles):
    if len(tiles.original_shape) < 2 or min(tiles.original_shape[-2:]) <= 0:
        raise ValueError("Original image geometry must be nonempty")
    h, w = tiles.original_shape[-2:]
    if tiles.pixels.ndim != len(tiles.original_shape) + 1:
        raise ValueError("Tile tensor dimensionality differs from the original image")
    th, tw = tiles.pixels.shape[-2:]
    if min(th, tw) <= 0 or tiles.pixels.shape[1:-2] != tiles.original_shape[:-2]:
        raise ValueError("Invalid tile size or channel geometry")
    n = len(tiles.geometry)
    if tiles.pixels.shape[0] != n or tiles.valid_mask.shape != (n, th, tw) or tiles.valid_mask.dtype != np.bool_:
        raise ValueError("Tile pixels, geometry, and padding masks must agree")
    coverage = np.zeros((h, w), dtype=np.int32)
    for index, geometry in enumerate(tiles.geometry):
        g = geometry
        if (g.y0 != g.row * th or g.x0 != g.column * tw or min(g.row, g.column) < 0
                or g.y0 >= h or g.x0 >= w
                or g.valid_height != min(th, h - g.y0) or g.valid_width != min(tw, w - g.x0)):
            raise ValueError("Tile is not part of the fixed whole-field grid")
        expected = np.zeros((th, tw), dtype=bool)
        expected[:g.valid_height, :g.valid_width] = True
        if not np.array_equal(expected, tiles.valid_mask[index]):
            raise ValueError("Padding mask differs from registered tile geometry")
        if not math.isclose(g.area_weight, g.valid_height * g.valid_width / (h * w), rel_tol=1e-12):
            raise ValueError("Tile weight must reflect original image area without padding")
        coverage[g.y0:g.y0 + g.valid_height, g.x0:g.x0 + g.valid_width] += 1
    if not np.all(coverage == 1):
        raise ValueError("Whole-field coverage requires every original pixel exactly once")
    if not np.isclose(tiles.area_weights.sum(), 1.):
        raise ValueError("Whole-field tile weights must sum to one")
    return coverage


def fixed_grid_tiles(image, tile_size=(256, 256), pad_value=0):
    image = np.asarray(image)
    if image.ndim < 2 or min(image.shape[-2:]) <= 0 or not np.issubdtype(image.dtype, np.number):
        raise ValueError("Expected a nonempty numerical image with spatial dimensions last")
    if len(tile_size) != 2 or any(not isinstance(n, (int, np.integer)) or n <= 0 for n in tile_size):
        raise ValueError("Tile sizes must be two positive integers")
    th, tw = tile_size
    h, w = image.shape[-2:]
    pixels, masks, geometry = [], [], []
    for row, y0 in enumerate(range(0, h, th)):
        for column, x0 in enumerate(range(0, w, tw)):
            vh, vw = min(th, h - y0), min(tw, w - x0)
            tile = np.full((*image.shape[:-2], th, tw), pad_value, dtype=image.dtype)
            tile[..., :vh, :vw] = image[..., y0:y0 + vh, x0:x0 + vw]
            mask = np.zeros((th, tw), dtype=bool)
            mask[:vh, :vw] = True
            pixels.append(tile)
            masks.append(mask)
            geometry.append(TileGeometry(row, column, y0, x0, vh, vw, vh * vw / (h * w)))
    result = FixedTiles(np.stack(pixels), np.stack(masks), tuple(geometry), image.shape)
    validate_tile_coverage(result)
    return result


def stitch_fixed_tiles(tiles: FixedTiles):
    validate_tile_coverage(tiles)
    image = np.empty(tiles.original_shape, dtype=tiles.pixels.dtype)
    for pixels, g in zip(tiles.pixels, tiles.geometry):
        image[..., g.y0:g.y0 + g.valid_height, g.x0:g.x0 + g.valid_width] = pixels[..., :g.valid_height, :g.valid_width]
    return image


def area_weighted_pool(features, tiles: FixedTiles):
    """Pool one feature per tile; padding-aware encoding remains the caller's job."""
    validate_tile_coverage(tiles)
    features = np.asarray(features)
    if features.ndim < 1 or len(features) != len(tiles.geometry) or not np.isfinite(features).all():
        raise ValueError("Need one finite feature row per registered tile")
    return np.tensordot(tiles.area_weights, features, axes=(0, 0))


@dataclass(frozen=True)
class RadialSpread:
    mean_micrometers: float | None
    primary_mask: bool
    count: int
    count_mask: bool
    eligible_nuclei: np.ndarray
    exclusions: Mapping[str, int]


def _boolean_mask(value, n, name):
    if value is None:
        return np.ones(n, dtype=bool)
    value = np.asarray(value)
    if value.shape != (n,) or value.dtype != np.bool_:
        raise ValueError(f"{name} must be a boolean vector with one entry per nucleus")
    return value.copy()


def radial_spread(nuclei_xy, center_xy, bead_radius, *, roi_bounds,
                  nuclei_mask=None, boundary_mask=None, micrometers_per_unit=1.0):
    """Mean distance beyond the bead in a fixed half-open rectangular ROI.

    Coordinates, bead radius, and ROI use the same isotropic input unit; output
    uses micrometers. Both masks use True for usable nuclei. The ROI rule is
    xmin <= x < xmax and ymin <= y < ymax. Nuclei exactly on/inside the bead are
    excluded. With no eligible nuclei, count=0 remains observed and the
    conditional mean is None with primary_mask=False.
    """
    nuclei = np.asarray(nuclei_xy, dtype=np.float64)
    center = np.asarray(center_xy, dtype=np.float64)
    if nuclei.ndim != 2 or nuclei.shape[1] != 2 or center.shape != (2,):
        raise ValueError("Nuclei need [N,2] coordinates and a two-coordinate bead center")
    if len(roi_bounds) != 4:
        raise ValueError("ROI bounds must be xmin,ymin,xmax,ymax")
    xmin, ymin, xmax, ymax = map(float, roi_bounds)
    _finite(*center, bead_radius, micrometers_per_unit, xmin, ymin, xmax, ymax)
    if bead_radius < 0 or micrometers_per_unit <= 0 or not xmin < xmax or not ymin < ymax:
        raise ValueError("Invalid radius, physical scale, or predefined ROI")
    usable = _boolean_mask(nuclei_mask, len(nuclei), "nuclei_mask")
    boundary = _boolean_mask(boundary_mask, len(nuclei), "boundary_mask")
    exclusions = {"annotation_mask": int((~usable).sum())}
    exclusions["boundary_mask"] = int((usable & ~boundary).sum())
    usable &= boundary
    if not np.isfinite(nuclei[usable]).all():
        raise ValueError("Usable nuclei must have finite coordinates")
    within = ((nuclei[:, 0] >= xmin) & (nuclei[:, 0] < xmax)
              & (nuclei[:, 1] >= ymin) & (nuclei[:, 1] < ymax))
    exclusions["outside_roi"] = int((usable & ~within).sum())
    usable &= within
    # Invalid excluded coordinates are harmless and never become measurements.
    offset = np.where(np.isfinite(nuclei), nuclei, 0) - center
    distance = np.hypot(offset[:, 0], offset[:, 1])
    outside = distance > bead_radius
    exclusions["on_or_inside_bead"] = int((usable & ~outside).sum())
    usable &= outside
    count = int(usable.sum())
    mean = float(((distance[usable] - bead_radius) * micrometers_per_unit).mean()) if count else None
    if mean is not None:
        _finite(mean)
    usable.setflags(write=False)
    return RadialSpread(mean, count > 0, count, True, usable, exclusions)


def _matrix(values):
    values = np.asarray(values, dtype=np.float64)
    if values.ndim != 2 or min(values.shape) <= 0 or not np.isfinite(values).all():
        raise ValueError("Representation matrix must be nonempty, two-dimensional, and finite")
    return values


def _role_manifest(roles):
    result, seen = [], set[str]()
    for role, groups in roles.items():
        groups = tuple(map(str, groups))
        if len(groups) != len(set(groups)) or seen.intersection(groups):
            raise ValueError("Independent groups must be unique and disjoint across split roles")
        seen.update(groups)
        result.append((str(role), groups))
    return tuple(result)


@dataclass(frozen=True)
class SupportMonitor:
    """Diagonal-standardized nearest-reference distance, not calibrated OOD risk."""
    reference: np.ndarray
    center: np.ndarray
    scale: np.ndarray
    roles: tuple
    fitted_groups: tuple[str, ...]
    threshold: float | None = None
    selection_groups: tuple[str, ...] = ()
    selection_quantile: float | None = None

    @classmethod
    def fit(cls, embeddings, group_ids, split_roles, reference_roles=("fit", "meta")):
        embeddings = _matrix(embeddings)
        groups = tuple(map(str, group_ids))
        roles = _role_manifest(split_roles)
        if len(groups) != len(embeddings) or not set(reference_roles).issubset({"fit", "meta"}):
            raise ValueError("Support reference may use development fit/meta groups only")
        allowed = set().union(*(set(dict(roles).get(role, ())) for role in reference_roles))
        if not set(groups).issubset(allowed):
            raise ValueError("Representation reference contains a non-development group")
        center = embeddings.mean(0)
        scale = np.maximum(embeddings.std(0), 1e-6)
        reference = (embeddings - center) / scale
        for array in (reference, center, scale):
            array.setflags(write=False)
        return cls(reference, center, scale, roles, tuple(sorted(set(groups))))

    def distances(self, embeddings):
        embeddings = _matrix(embeddings)
        if embeddings.shape[1] != len(self.center):
            raise ValueError("Representation dimension differs from fitted reference")
        z = (embeddings - self.center) / self.scale
        distances = []
        for start in range(0, len(z), 256):
            difference = z[start:start + 256, None, :] - self.reference[None, :, :]
            distances.append(np.sqrt(np.mean(difference ** 2, axis=-1)).min(axis=1))
        return np.concatenate(distances)

    def with_selection_threshold(self, embeddings, group_ids, quantile=.95):
        if self.threshold is not None:
            raise ValueError("A frozen support threshold cannot be revised")
        if not 0 < quantile <= 1:
            raise ValueError("Selection quantile must be in (0,1]")
        groups = tuple(map(str, group_ids))
        selected = set(dict(self.roles).get("select", ()))
        if not selected or set(groups) != selected:
            raise ValueError("Threshold fitting requires exactly the declared selection groups")
        distances = self.distances(embeddings)
        if len(groups) != len(distances):
            raise ValueError("One selection group identifier is required per representation")
        maxima = [float(distances[np.asarray(groups) == group].max()) for group in sorted(selected)]
        threshold = float(np.quantile(maxima, quantile, method="higher"))
        return replace(self, threshold=threshold, selection_groups=tuple(sorted(selected)), selection_quantile=quantile)

    def supported(self, embeddings):
        if self.threshold is None:
            raise ValueError("Fit and freeze a selection-only threshold before support decisions")
        distance = self.distances(embeddings)
        return distance <= self.threshold, distance


def support_error_report(predictions, targets, group_ids, supported, *, eligible=None, failed=None):
    """Report group-averaged all-case and selected-case errors with full denominators.

    Rows are field/trajectory examples; optional horizon axes are averaged within
    rows before group aggregation. This convenience report has no specimen
    hierarchy argument; use training.summarize_rows for nested specimen designs.
    Unsupported examples remain in all-case metrics. Any eligible failed forecast
    makes the all-case MAE unavailable rather than silently removing the failure.
    """
    prediction, target = np.asarray(predictions, dtype=float), np.asarray(targets, dtype=float)
    if prediction.shape != target.shape or prediction.ndim not in (1, 2):
        raise ValueError("Prediction and target arrays must share [N] or [N,H] shape")
    groups = np.asarray(tuple(map(str, group_ids)))
    if len(groups) != len(prediction):
        raise ValueError("One independent group identifier is required per row")
    def expand(mask, default):
        if mask is None:
            return np.full(prediction.shape, default, dtype=bool)
        mask = np.asarray(mask)
        if mask.dtype != np.bool_:
            raise ValueError("Evaluation masks must be boolean")
        if prediction.ndim == 2 and mask.shape == (len(prediction),):
            mask = mask[:, None]
        try:
            return np.broadcast_to(mask, prediction.shape)
        except ValueError as error:
            raise ValueError("Mask cannot broadcast to forecast shape") from error
    valid = expand(eligible, True)
    support = expand(supported, True)
    failure = expand(failed, False) | ~np.isfinite(prediction)
    if not np.isfinite(target[valid]).all():
        raise ValueError("Observed targets must be finite")
    error = np.abs(prediction - target)
    def group_mean(mask):
        if len(error) == 0:
            return None
        rows = error.reshape(len(error), -1)
        masks = mask.reshape(len(error), -1)
        row_values = [float(rows[i, masks[i]].mean()) if masks[i].any() else None for i in range(len(rows))]
        values = []
        for group in sorted(set(groups)):
            selected_rows: list[float] = []
            for i in range(len(rows)):
                value = row_values[i]
                if groups[i] == group and value is not None:
                    selected_rows.append(value)
            if selected_rows:
                values.append(float(np.mean(selected_rows)))
        return float(np.mean(values)) if values else None
    success = valid & ~failure
    selected = success & support
    total = int(valid.sum())
    return {"all_case_mae": group_mean(success) if not (valid & failure).any() else None,
            "successful_case_mae": group_mean(success), "selective_mae": group_mean(selected),
            "all_case_complete": not bool((valid & failure).any()), "eligible_predictions": total,
            "failed_predictions": int((valid & failure).sum()), "supported_scored_predictions": int(selected.sum()),
            "unsupported_eligible_predictions": int((valid & ~support).sum()),
            "retained_fraction": float(selected.sum() / total) if total else None,
            "independent_groups": len(set(groups[valid if valid.ndim == 1 else valid.any(1)]))}
