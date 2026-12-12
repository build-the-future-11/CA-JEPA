"""Descriptive shape and failure diagnostics; no composite efficacy score."""
from __future__ import annotations

from typing import Any

import numpy as np


def _validate(prediction, target, groups):
    p, y, g = np.asarray(prediction, dtype=float), np.asarray(target, dtype=float), np.asarray(groups)
    if p.ndim != 3 or min(p.shape) == 0 or y.shape != p.shape or g.shape != (len(p),):
        raise ValueError("Aligned nonempty (case,height,width) arrays required")
    if not np.isfinite(y).all() or np.any((y < 0) | (y > 1)):
        raise ValueError("All admitted targets must be finite occupancies")
    valid = np.isfinite(p).all((1, 2))
    if np.any((p[valid] < 0) | (p[valid] > 1)):
        raise ValueError("Finite forecasts must be occupancies")
    return p, y, g, valid


def _group_mean(values, groups):
    return {str(g): float(np.mean(values[groups == g])) for g in np.unique(groups)}


def shape_diagnostics(prediction, target, groups):
    """Report primary MAE, mass error, centered spatial error and risk bounds.

    A partly nonfinite grid fails the whole case. Failed cases remain in the
    all-case denominator with loss bounds [0,1]; no favorable imputation or
    conditional-only ranking. Bounds assume the operational output is [0,1].
    Centered spatial MAE is descriptive and is not additive with mass MAE.
    """
    p, y, groups, valid = _validate(prediction, target, groups)
    error = np.full(len(p), np.nan)
    error[valid] = np.abs(p[valid] - y[valid]).mean((1, 2))
    lower = _group_mean(np.where(valid, error, 0), groups)
    upper = _group_mean(np.where(valid, error, 1), groups)
    result: dict[str, Any] = {"admitted_cases": len(p), "issued_cases": int(valid.sum()),
              "failed_cases": int((~valid).sum()), "groups": len(lower),
              "complete_groups": sum(bool(valid[groups == g].all()) for g in np.unique(groups)),
              "all_case_mae_bounds": [float(np.mean(list(lower.values()))), float(np.mean(list(upper.values())))],
              "conditional_shape_mae": None, "mass_mae": None, "centered_spatial_mae": None,
              "per_group": {}, "case_shape_mae": [float(v) if ok else None for v, ok in zip(error, valid)]}
    if not valid.any():
        return result
    p, y, accepted = p[valid], y[valid], groups[valid]
    mass = np.abs(p.mean((1, 2)) - y.mean((1, 2)))
    spatial = np.abs((p - p.mean((1, 2), keepdims=True)) - (y - y.mean((1, 2), keepdims=True))).mean((1, 2))
    for name, values in (("conditional_shape_mae", error[valid]), ("mass_mae", mass),
                         ("centered_spatial_mae", spatial)):
        per_group = _group_mean(values, accepted)
        result[name] = float(np.mean(list(per_group.values())))
        for g, value in per_group.items():
            result["per_group"].setdefault(g, {})[name] = value
    return result


def paired_harm(candidate, comparator, target, groups, *, margin=0.01, tail_fraction=0.2):
    """Acquisition-balanced harm frequency, excess harm and worst-tail contrast."""
    p, y, g, valid = _validate(candidate, target, groups)
    q, _, _, other_valid = _validate(comparator, target, groups)
    if not valid.all() or not other_valid.all():
        raise ValueError("Paired harm requires every admitted case; use risk bounds for failed forecasts")
    if not np.isfinite(margin) or margin < 0 or not 0 < tail_fraction <= 1:
        raise ValueError("Invalid harm threshold or tail fraction")
    differences = _group_mean(np.abs(p - y).mean((1, 2)) - np.abs(q - y).mean((1, 2)), g)
    values = np.array(list(differences.values()))
    count = max(1, int(np.ceil(tail_fraction * len(values))))
    return {"mean_difference": float(values.mean()), "harm_margin": margin,
            "fraction_harmed_beyond_margin": float(np.mean(values > margin)),
            "mean_excess_harm": float(np.maximum(values - margin, 0).mean()),
            "worst_tail_mean_difference": float(np.sort(values)[-count:].mean()),
            "tail_fraction": tail_fraction, "tail_group_count": count,
            "improved_groups": int(np.sum(values < 0)), "harmed_groups": int(np.sum(values > 0)),
            "paired_group_differences": differences}
