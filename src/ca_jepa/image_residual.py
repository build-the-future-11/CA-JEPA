"""Spatial/temporal image residual regression for small grouped cohorts.

The numerical anchor is external and immutable. Fit transforms only on training
rows; the caller must keep every row from a movie in the same fold. Point
forecasts only: no distribution or calibrated interval is implied.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np


def group_mae(y, predicted, groups):
    return float(np.mean([np.abs(y[groups == g] - predicted[groups == g]).mean()
                          for g in np.unique(groups)]))


def squared_distance(a, b):
    return np.maximum(0., (a*a).sum(1)[:, None] + (b*b).sum(1)[None, :] - 2*a@b.T)


def causal_shape_fallback(prefix_shape, prefix_area, prefix_times, target_time, mode="exponential"):
    """Forecast coarse wound occupancy from the last two causal prefix masks.

    The spatial support is the last observed coarse wound shape. Only its
    occupancy is scaled, using either a nonincreasing exponential area ratio or
    a nonincreasing linear area trend. This deterministic fallback has no
    fitted parameters and never reads a future mask.
    """
    shape = np.asarray(prefix_shape, dtype=float)
    area = np.asarray(prefix_area, dtype=float)
    times = np.asarray(prefix_times, dtype=float)
    if shape.ndim < 2 or len(shape) < 2 or area.shape != (len(shape),) or times.shape != (len(shape),):
        raise ValueError("Aligned prefix shape, area, and time arrays with at least two observations are required")
    if not all(np.isfinite(values).all() for values in [shape, area, times]) or np.any(area < 0):
        raise ValueError("Finite nonnegative prefix inputs are required")
    if np.any(np.diff(times) <= 0) or not np.isfinite(target_time) or target_time <= times[-1]:
        raise ValueError("Prefix times must increase and target time must be in the future")
    if mode not in {"exponential", "linear"}:
        raise ValueError("Fallback mode must be exponential or linear")
    if area[-1] <= 1e-12:
        return np.zeros_like(shape[-1])
    interval = times[-1] - times[-2]
    horizon = float(target_time - times[-1])
    if mode == "exponential":
        ratio = np.clip(area[-1] / max(area[-2], 1e-12), 0.0, 1.0)
        factor = ratio ** (horizon / interval)
    else:
        future_area = max(0.0, area[-1] + horizon * (area[-1] - area[-2]) / interval)
        factor = future_area / area[-1]
    return np.clip(shape[-1] * factor, 0.0, 1.0)


class ResidualKernel:
    """Additive numerical and numerical-conditioned image kernels."""

    def __init__(self, penalty=1., image_weight=0., scale=1., bound=.25):
        if penalty <= 0 or scale <= 0 or image_weight < 0 or bound <= 0:
            raise ValueError('Invalid residual hyperparameters')
        self.penalty, self.image_weight, self.scale, self.bound = penalty, image_weight, scale, bound

    def prepare(self, xn, xi):
        self.n_mean = xn.mean(0)
        self.n_std = np.maximum(xn.std(0), 1e-6)
        self.xn = (xn-self.n_mean)/self.n_std
        self.i_mean = xi.mean(0)
        centered = xi-self.i_mean
        self.i_scale = max(float(np.sqrt(np.mean(centered**2))), 1e-6)
        self.xi = centered/self.i_scale
        self.n_dimension = max(1, xn.shape[1])
        self.i_dimension = max(1, xi.shape[1])
        return self

    def parts(self, xn, xi):
        n = (xn-self.n_mean)/self.n_std
        ni = squared_distance(n, self.xn)/self.n_dimension
        numerical = np.exp(-ni/self.scale) + .25*(1+n@self.xn.T/self.n_dimension)
        if self.image_weight == 0:
            return numerical, np.zeros_like(numerical)
        image = (xi-self.i_mean)/self.i_scale
        ii = squared_distance(image, self.xi)/self.i_dimension
        return numerical, numerical*np.exp(-ii/self.scale)

    def fit(self, xn, xi, target, anchor, groups):
        arrays = [xn, xi, target, anchor]
        if not all(np.isfinite(v).all() for v in arrays):
            raise ValueError('Finite training inputs required')
        self.prepare(xn, xi)
        kn, ki = self.parts(xn, xi)
        return self.fit_parts(kn, ki, target, anchor, groups)

    def fit_parts(self, kn, ki, target, anchor, groups):
        weights = np.array([1/np.count_nonzero(groups == g) for g in groups])
        weights *= len(weights)/weights.sum()
        sw = np.sqrt(weights)
        residual = target-anchor
        right = sw*residual if residual.ndim == 1 else sw[:, None]*residual
        solved = np.linalg.solve(sw[:, None]*(kn+self.image_weight*ki)*sw[None, :]
                                 + self.penalty*np.eye(len(sw)), right)
        self.dual = sw*solved if solved.ndim == 1 else sw[:, None]*solved
        return self

    def predict_parts(self, kn, ki, anchor):
        correction = np.clip((kn+self.image_weight*ki)@self.dual, -self.bound, self.bound)
        return np.maximum(0., anchor+correction)

    def predict(self, xn, xi, anchor):
        if not all(np.isfinite(v).all() for v in [xn, xi, anchor]):
            raise ValueError('Finite prediction inputs required')
        kn, ki = self.parts(xn, xi)
        return self.predict_parts(kn, ki, anchor)

    def save(self, path):
        path = Path(path)
        if path.exists():
            raise FileExistsError(path)
        config = {'penalty': self.penalty, 'image_weight': self.image_weight,
                  'scale': self.scale, 'bound': self.bound}
        np.savez_compressed(path, config=np.array(json.dumps(config)), xn=self.xn, xi=self.xi,
                            n_mean=self.n_mean, n_std=self.n_std, i_mean=self.i_mean,
                            i_scale=np.array(self.i_scale), dual=self.dual)

    @classmethod
    def load(cls, path):
        with np.load(path, allow_pickle=False) as data:
            model = cls(**json.loads(str(data['config'])))
            for name in ['xn', 'xi', 'n_mean', 'n_std', 'i_mean', 'dual']:
                setattr(model, name, data[name])
            model.i_scale = float(data['i_scale'])
        model.n_dimension = model.xn.shape[1]
        model.i_dimension = model.xi.shape[1]
        return model


class SelectiveBenefitGate:
    """Group-balanced ridge gate trained to predict image-error reduction.

    Positive fitted benefit means the image forecast is expected to have lower
    absolute error than the matched numerical forecast.  The gate is a
    deterministic point-selection rule; it does not create calibrated
    uncertainty or a no-harm guarantee.
    """

    def __init__(self, penalty=1.0, margin=0.0):
        if penalty <= 0 or margin < 0:
            raise ValueError('Invalid selective-gate hyperparameters')
        self.penalty = float(penalty)
        self.margin = float(margin)

    def fit(self, features, target, image_prediction, numerical_prediction, groups):
        arrays = [np.asarray(v) for v in (features, target, image_prediction, numerical_prediction, groups)]
        features, target, image_prediction, numerical_prediction, groups = arrays
        if features.ndim != 2 or any(len(v) != len(features) for v in arrays[1:]):
            raise ValueError('Gate inputs must have aligned rows')
        if not all(np.isfinite(v).all() for v in arrays[:-1]):
            raise ValueError('Finite gate inputs required')
        if len(np.unique(groups)) < 2:
            raise ValueError('At least two independent groups are required')
        self.mean = features.mean(0)
        self.scale = np.maximum(features.std(0), 1e-6)
        standardized = np.clip((features-self.mean)/self.scale, -5, 5)
        design = np.column_stack([np.ones(len(features)), standardized])
        benefit = np.abs(numerical_prediction-target)-np.abs(image_prediction-target)
        weights = np.array([1/np.count_nonzero(groups == group) for group in groups], dtype=float)
        weights *= len(weights)/weights.sum()
        regularizer = self.penalty*np.eye(design.shape[1])
        regularizer[0, 0] = 0
        self.coefficients = np.linalg.solve(design.T@(weights[:, None]*design)+regularizer,
                                            design.T@(weights*benefit))
        return self

    def predict_benefit(self, features):
        features = np.asarray(features)
        if features.ndim != 2 or not np.isfinite(features).all():
            raise ValueError('Finite two-dimensional gate features required')
        standardized = np.clip((features-self.mean)/self.scale, -5, 5)
        return np.column_stack([np.ones(len(features)), standardized])@self.coefficients

    def image_selected(self, features):
        return self.predict_benefit(features) >= self.margin

    def predict(self, features, image_prediction, numerical_prediction):
        image_prediction = np.asarray(image_prediction)
        numerical_prediction = np.asarray(numerical_prediction)
        if image_prediction.shape != numerical_prediction.shape or len(image_prediction) != len(features):
            raise ValueError('Gate predictions must have aligned rows')
        return np.where(self.image_selected(features), image_prediction, numerical_prediction)

    def save(self, path):
        path = Path(path)
        if path.exists():
            raise FileExistsError(path)
        config = {'penalty': self.penalty, 'margin': self.margin}
        np.savez_compressed(path, config=np.array(json.dumps(config)), mean=self.mean,
                            scale=self.scale, coefficients=self.coefficients)

    @classmethod
    def load(cls, path):
        with np.load(path, allow_pickle=False) as data:
            gate = cls(**json.loads(str(data['config'])))
            gate.mean = data['mean']
            gate.scale = data['scale']
            gate.coefficients = data['coefficients']
        return gate


def cross_fitted_selective_gate(features, target, image_prediction, numerical_prediction, groups,
                                penalties=(0.1, 1.0, 10.0, 100.0),
                                margins=(0.0, 0.0025, 0.005, 0.01)):
    """Select and refit a gate using leave-one-group-out benefit predictions."""
    features = np.asarray(features)
    target = np.asarray(target)
    image_prediction = np.asarray(image_prediction)
    numerical_prediction = np.asarray(numerical_prediction)
    groups = np.asarray(groups)
    unique = np.unique(groups)
    if len(unique) < 3:
        raise ValueError('At least three groups are required for cross-fitted gate selection')
    benefit_predictions = {}
    for penalty in penalties:
        predicted = np.empty(len(groups), dtype=float)
        for group in unique:
            heldout = groups == group
            gate = SelectiveBenefitGate(penalty=penalty).fit(
                features[~heldout], target[~heldout], image_prediction[~heldout],
                numerical_prediction[~heldout], groups[~heldout])
            predicted[heldout] = gate.predict_benefit(features[heldout])
        benefit_predictions[float(penalty)] = predicted
    search = []
    for penalty in penalties:
        benefit = benefit_predictions[float(penalty)]
        for margin in margins:
            selected = benefit >= margin
            prediction = np.where(selected, image_prediction, numerical_prediction)
            search.append({'penalty': float(penalty), 'margin': float(margin),
                           'cross_fitted_group_mae': group_mae(target, prediction, groups),
                           'image_selection_fraction': float(selected.mean()),
                           'image_selected_groups': int(sum(selected[groups == group].any() for group in unique))})
    choice = min(search, key=lambda row: (row['cross_fitted_group_mae'], row['image_selection_fraction'],
                                          row['penalty'], row['margin']))
    selected_benefit = benefit_predictions[choice['penalty']]
    selected = selected_benefit >= choice['margin']
    cross_fitted_prediction = np.where(selected, image_prediction, numerical_prediction)
    fitted = SelectiveBenefitGate(choice['penalty'], choice['margin']).fit(
        features, target, image_prediction, numerical_prediction, groups)
    return fitted, choice, search, cross_fitted_prediction, selected_benefit
