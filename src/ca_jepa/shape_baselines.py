"""Matched future-occupancy baselines for exposed development studies."""
from __future__ import annotations

import numpy as np
from scipy.ndimage import distance_transform_edt, laplace, map_coordinates
from skimage.registration import optical_flow_tvl1

from ca_jepa.boundary_forecast import coarse_occupancy, forecast_boundary


def area_projection(areas, times, future, mode):
    area = np.asarray(areas, dtype=float) / 100
    time = np.asarray(times, dtype=float)
    if (area.shape != (2,) or time.shape != (2,) or not np.isfinite(area).all()
            or np.any((area < 0) | (area > 1)) or not np.isfinite(time).all()
            or time[1] <= time[0] or not np.isfinite(future) or future < time[1]):
        raise ValueError("Invalid causal area history")
    horizon = (future - time[1]) / (time[1] - time[0])
    previous, last = area
    if mode == "persistence":
        return last
    if mode == "linear":
        return float(np.clip(last + horizon * min(0, last - previous), 0, 1))
    if mode == "damped":
        return float(np.clip(last + 0.8 * (1 - 0.8 ** horizon) / 0.2 * min(0, last - previous), 0, 1))
    if mode == "exponential":
        return float(last * min(1, last / max(previous, 1e-12)) ** horizon)
    if mode == "logistic":
        if last == 0:
            return 0.0
        a = np.clip(area, 1e-6, 1 - 1e-6)
        odds = np.log(a / (1 - a))
        value = np.clip(odds[1] + horizon * min(0, odds[1] - odds[0]), -50, 50)
        return float(1 / (1 + np.exp(-value)))
    raise ValueError("Unknown area curve")


def prefix_features(masks, areas, times, future, *, image):
    numbers = np.array([areas[0] / 100, areas[1] / 100,
                        (future - times[1]) / (times[1] - times[0]),
                        area_projection(areas, times, future, "linear"),
                        area_projection(areas, times, future, "exponential")])
    if image:
        return np.r_[numbers, coarse_occupancy(masks[0]).ravel(), coarse_occupancy(masks[1]).ravel()]
    return numbers


def spatial_baselines(masks, areas, times, future):
    # The established predictor validates the causal contract.
    result = {"uniform_linear": coarse_occupancy(forecast_boundary(masks, areas, times, future, "uniform_linear"))}
    masks = np.asarray(masks, bool)
    last = masks[-1].astype(float)
    horizon = (future - times[-1]) / (times[-1] - times[-2])
    result["empty"] = np.zeros((8, 8))
    result["persistence"] = coarse_occupancy(last)
    for mode in ("persistence", "linear", "damped", "exponential", "logistic"):
        area = area_projection(areas, times, future, mode)
        result["scalar_" + mode + "_uniform"] = np.full((8, 8), area)
        if mode in ("damped", "logistic"):
            result["shape_" + mode] = coarse_occupancy(last * min(1, area / max(areas[-1] / 100, 1e-12)))
    for method in ("uniform_exponential", "erosion_linear", "erosion_exponential", "distance_velocity", "pixel_velocity"):
        result[method] = coarse_occupancy(forecast_boundary(masks, areas, times, future, method))
    previous64 = masks[0].reshape(64, 4, 64, 4).mean((1, 3)).astype(np.float32)
    last64 = masks[1].reshape(64, 4, 64, 4).mean((1, 3)).astype(np.float32)
    if last.any() and masks[0].any():
        backward = optical_flow_tvl1(last64, previous64, attachment=15, tightness=0.3,
                                     num_warp=5, num_iter=10, prefilter=True)
        coordinates = np.indices(last64.shape, dtype=float) + horizon * backward
        advected = map_coordinates(last64, coordinates, order=1, mode="nearest")
        result["optical_flow_tvl1"] = advected.reshape(8, 8, 8, 8).mean((1, 3))
        distance0 = distance_transform_edt(np.pad(masks[0], 256, mode="reflect"))[256:512, 256:512]
        inside = distance0[masks[0]]
        fraction_closed = float(np.clip(1 - masks[1].sum() / masks[0].sum(), 0, 1))
        speed = float(np.quantile(inside, fraction_closed)) if fraction_closed > 0 else 0.0
        distance1 = distance_transform_edt(np.pad(masks[1], 256, mode="reflect"))[256:512, 256:512]
        field = np.clip(distance1 - horizon * speed, 0, 1) * last
        result["constant_front_speed"] = coarse_occupancy(field)
    else:
        result["optical_flow_tvl1"] = coarse_occupancy(last)
        result["constant_front_speed"] = coarse_occupancy(last)
    return result


def kpp_step(cell_density, diffusion, growth, duration):
    """Neumann-boundary occupancy surrogate, in grid/observation units.

    Binary cell occupancy is not calibrated cell density. This is explicitly a
    Fisher-KPP-inspired surrogate, not a reproduction of biological parameters.
    """
    if min(diffusion, growth, duration) < 0 or not np.isfinite([diffusion, growth, duration]).all():
        raise ValueError("Nonnegative finite KPP parameters required")
    value = np.array(cell_density, dtype=float, copy=True)
    if value.ndim != 2 or not np.isfinite(value).all() or np.any((value < 0) | (value > 1)):
        raise ValueError("Expected occupancy grid in [0,1]")
    steps = max(1, int(np.ceil(duration * max(20, 8 * diffusion, 4 * growth))))
    dt = duration / steps
    for _ in range(steps):
        value += dt * (diffusion * laplace(value, mode="nearest") + growth * value * (1 - value))
        value = np.clip(value, 0, 1)
    return value


def prefix_calibrated_kpp(masks, times, future):
    # All calibration uses previous -> last; future target never enters.
    density = 1 - masks.reshape(2, 32, 8, 32, 8).mean((2, 4))
    trials = []
    for diffusion in (0.0, 0.05, 0.2, 1.0):
        for growth in (0.0, 0.1, 0.3, 1.0, 3.0):
            score = float(np.abs(kpp_step(density[0], diffusion, growth, 1) - density[1]).mean())
            trials.append((score, diffusion, growth))
    _, diffusion, growth = min(trials)
    horizon = (future - times[-1]) / (times[-1] - times[-2])
    gap = 1 - kpp_step(density[1], diffusion, growth, horizon)
    return gap.reshape(8, 4, 8, 4).mean((1, 3)), {"diffusion": diffusion, "growth": growth, "prefix_mae": min(trials)[0]}


class ShapeRegressor:
    """Group-weighted ridge or RBF regression with training-only scaling."""
    def __init__(self, kind="ridge", penalty=1.0, scale=1.0):
        if kind not in ("ridge", "rbf") or penalty <= 0 or scale <= 0:
            raise ValueError("Invalid regressor specification")
        self.kind, self.penalty, self.scale = kind, penalty, scale

    def _kernel(self, a, b):
        if self.kind == "ridge":
            return a @ b.T / a.shape[1]
        squared = np.maximum(0, (a * a).sum(1)[:, None] + (b * b).sum(1) - 2 * a @ b.T)
        return np.exp(-squared / (2 * a.shape[1] * self.scale ** 2))

    def fit(self, x, y, groups):
        x, y, groups = np.asarray(x), np.asarray(y), np.asarray(groups)
        if x.ndim != 2 or y.shape != (len(x), 64) or groups.shape != (len(x),) or not len(x):
            raise ValueError("Invalid fitting arrays")
        if not np.isfinite(x).all() or not np.isfinite(y).all():
            raise ValueError("Nonfinite fitting data")
        weights = np.array([1 / np.sum(groups == g) for g in groups])
        weights /= weights.mean()
        self.center = np.average(x, axis=0, weights=weights)
        self.std = np.sqrt(np.average((x - self.center) ** 2, axis=0, weights=weights)).clip(1e-6)
        self.x = (x - self.center) / self.std
        self.mean = np.average(y, axis=0, weights=weights)
        self.alpha = np.linalg.solve(self._kernel(self.x, self.x) + self.penalty * np.diag(1 / weights), y - self.mean)
        return self

    def predict(self, x):
        return np.clip(self.mean + self._kernel((x - self.center) / self.std, self.x) @ self.alpha, 0, 1)

    def save(self, path):
        np.savez_compressed(path, kind=self.kind, penalty=self.penalty, scale=self.scale,
                            center=self.center, std=self.std, x=self.x, mean=self.mean, alpha=self.alpha)

    @classmethod
    def load(cls, path):
        with np.load(path, allow_pickle=False) as data:
            model = cls(str(data["kind"]), float(data["penalty"]), float(data["scale"]))
            for name in ("center", "std", "x", "mean", "alpha"):
                setattr(model, name, data[name].copy())
        return model
