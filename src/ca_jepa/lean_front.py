"""Compact mass-conserving closure forecasts from two reviewed prefix masks.

Only two scalar hyperparameters: a rate damping coefficient and the mixture of
uniform survival with inward-front survival. No neural weights, image encoder,
future mask, or retained training images are needed at inference. Selection is
an exposed-data development procedure, not a biological model or uncertainty.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.ndimage import distance_transform_edt


def validate_prefix(masks, areas, times, future):
    masks = np.asarray(masks)
    areas, times = np.asarray(areas, dtype=float), np.asarray(times, dtype=float)
    if (masks.ndim != 3 or masks.shape[0] != 2 or min(masks.shape[1:]) < 1
            or not np.isin(masks, (0, 1)).all() or areas.shape != (2,) or times.shape != (2,)
            or not np.isfinite(areas).all() or np.any((areas < 0) | (areas > 100))
            or not np.isfinite(times).all() or times[1] <= times[0]
            or np.ndim(future) != 0 or not np.isfinite(future) or future < times[1]):
        raise ValueError("Require two binary masks, percentage areas and an ordered finite clock")
    horizon = (float(future) - times[1]) / (times[1] - times[0])
    if not np.isfinite(horizon):
        raise ValueError("Relative forecast horizon is not finite")
    return masks.astype(bool), areas, horizon


def damped_horizon(horizon, damping):
    """Continuous extension of sum_{j=1}^h damping**j; limit h at damping=1."""
    if not np.isfinite([horizon, damping]).all() or horizon < 0 or not 0 < damping <= 1:
        raise ValueError("Nonnegative horizon and damping in (0,1] required")
    if damping == 1:
        return float(horizon)
    return float(-damping * np.expm1(horizon * np.log(damping)) / (1 - damping))


def retain_mass(mask, mass, distance=None):
    """Keep deepest pixels; split boundary ties uniformly to preserve exact mass.

    Partial selection avoids sorting all distances. The caller may supply a
    distance transform computed once for several forecast horizons.
    """
    mask = np.asarray(mask)
    if mask.ndim != 2 or min(mask.shape) == 0 or not np.isin(mask, (0, 1)).all():
        raise ValueError("Expected a nonempty 2D binary support")
    mask = mask.astype(bool)
    count = int(mask.sum())
    if not np.isfinite(mass) or not 0 <= mass <= count:
        raise ValueError("Mass must lie within support capacity")
    if mass == 0:
        return np.zeros(mask.shape, dtype=float)
    if mass == count:
        return mask.astype(float)
    if distance is None:
        distance = np.ones(mask.shape) if mask.all() else distance_transform_edt(mask)
    distance = np.asarray(distance)
    if distance.shape != mask.shape or not np.isfinite(distance).all():
        raise ValueError("Invalid distance field")
    inside = distance[mask]
    threshold_index = count - int(np.ceil(mass))
    threshold = np.partition(inside, threshold_index)[threshold_index]
    result = ((distance > threshold) & mask).astype(float)
    tied = (distance == threshold) & mask
    result[tied] = (mass - result.sum()) / tied.sum()
    return result


@dataclass(frozen=True)
class LeanFront:
    damping: float = 1.0
    geometry_weight: float = 1.0

    def __post_init__(self):
        if (not np.isfinite([self.damping, self.geometry_weight]).all()
                or not 0 < self.damping <= 1 or not 0 <= self.geometry_weight <= 1):
            raise ValueError("Invalid damping or geometry weight")

    def predict(self, masks, areas, times, future):
        masks, areas, horizon = validate_prefix(masks, areas, times, future)
        last = masks[-1]
        if horizon == 0:
            return last.astype(float)
        if areas[-1] == 0 or not last.any():
            return np.zeros(last.shape, dtype=float)
        # Areas need not equal resized mask mass. Use their ratio for closure,
        # then preserve the measured mask mass rather than silently mixing units.
        change = min(0.0, (areas[-1] - areas[-2]) / areas[-1])
        fraction = float(np.clip(1 + damped_horizon(horizon, self.damping) * change, 0, 1))
        uniform = last.astype(float) * fraction
        if self.geometry_weight == 0 or fraction in (0, 1):
            return uniform
        front = retain_mass(last, float(last.sum()) * fraction)
        return self.geometry_weight * front + (1 - self.geometry_weight) * uniform


def domain_group_score(errors, groups, domains):
    """Equal domains, equal acquisitions within domain; rows are not replicates."""
    errors, groups, domains = np.asarray(errors), np.asarray(groups), np.asarray(domains)
    if (errors.ndim != 1 or not len(errors) or groups.shape != errors.shape or domains.shape != errors.shape
            or not np.isfinite(errors).all()):
        raise ValueError("Finite aligned errors and group/domain labels required")
    if any(len(set(domains[groups == g])) != 1 for g in np.unique(groups)):
        raise ValueError("Acquisition identifiers must be unique across domains")
    return float(np.mean([np.mean([errors[groups == g].mean() for g in np.unique(groups[domains == d])])
                          for d in np.unique(domains)]))


def select_front(predictions, target, groups, domains, configurations):
    """Select fixed rules on training groups only; no transformations are fitted.

    The interface accepts only the fitting rows. Held-out labels cannot be
    passed implicitly through a global cache. Lexical configuration order
    breaks exact ties and the complete score vector is returned for auditing.
    """
    predictions, target = np.asarray(predictions), np.asarray(target)
    if (predictions.ndim != 4 or target.shape != predictions.shape[1:]
            or len(configurations) != len(predictions) or not np.isfinite(predictions).all()
            or not np.isfinite(target).all()):
        raise ValueError("Expected aligned rule-by-case occupancy predictions")
    errors = np.abs(predictions - target).mean((2, 3))
    scores = [domain_group_score(e, groups, domains) for e in errors]
    chosen = min(range(len(scores)), key=lambda i: (scores[i], configurations[i]))
    return chosen, scores
