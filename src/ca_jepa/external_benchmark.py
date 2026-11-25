"""Group-safe numerical development benchmarks for external wound-area series."""
from __future__ import annotations

import csv
import math
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Mapping

import numpy as np


@dataclass(frozen=True)
class ForecastTask:
    name: str
    cell_line: str
    prefix_times: tuple[float, ...]
    target_time: float


@dataclass(frozen=True)
class ForecastCase:
    task: str
    cell_line: str
    analysis_unit: str
    series_key: str
    prefix_times: tuple[float, ...]
    prefix_values: tuple[float, ...]
    target_time: float
    target: float
    prefix_image_ids: tuple[str, ...] = ()


TASKS = (
    ForecastTask("huvec_0_8_to_12", "HUVEC", (0.0, 8.0), 12.0),
    ForecastTask("huvec_0_8_12_to_24", "HUVEC", (0.0, 8.0, 12.0), 24.0),
    ForecastTask("skov3_0_24_to_48", "SKOV-3", (0.0, 24.0), 48.0),
)
METHODS = ("persistence", "linear", "linear_nonincreasing", "exponential_nonincreasing", "ridge_residual")
RIDGE_PENALTIES = (0.01, 0.1, 1.0, 10.0, 100.0)


def read_endpoint_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def build_cases(rows: Iterable[Mapping[str, str]], task: ForecastTask) -> list[ForecastCase]:
    by_series: dict[str, list[Mapping[str, str]]] = defaultdict(list)
    for row in rows:
        if (
            row.get("join_status") == "joined"
            and str(row.get("analyzable", "")).lower() == "sim"
            and row.get("cell_line") == task.cell_line
        ):
            by_series[str(row.get("series_key", ""))].append(row)

    required = set(task.prefix_times) | {task.target_time}
    cases = []
    for series_key, series_rows in sorted(by_series.items()):
        values: dict[float, float] = {}
        image_ids: dict[float, str] = {}
        units = {str(row.get("analysis_unit", "")) for row in series_rows}
        if len(units) != 1 or "" in units:
            continue
        valid = True
        for row in series_rows:
            try:
                timestamp = float(row["timepoint_h"])
                value = float(row["area_pct"])
            except (KeyError, TypeError, ValueError):
                valid = False
                break
            if not math.isfinite(timestamp) or not math.isfinite(value) or value < 0 or timestamp in values:
                valid = False
                break
            values[timestamp] = value
            image_ids[timestamp] = str(row.get("image_sha256", ""))
        if not valid or not required <= set(values):
            continue
        cases.append(
            ForecastCase(
                task=task.name,
                cell_line=task.cell_line,
                analysis_unit=next(iter(units)),
                series_key=series_key,
                prefix_times=task.prefix_times,
                prefix_values=tuple(values[time] for time in task.prefix_times),
                target_time=task.target_time,
                target=values[task.target_time],
                prefix_image_ids=tuple(image_ids[time] for time in task.prefix_times),
            )
        )
    return cases


def _clip(value: float) -> float:
    return float(np.clip(value, 0.0, 100.0))


def curve_predictions(case: ForecastCase) -> dict[str, float]:
    times = np.asarray(case.prefix_times, dtype=float)
    values = np.asarray(case.prefix_values, dtype=float)
    centered = times - times.mean()
    denominator = float(np.square(centered).sum())
    slope = float((centered * (values - values.mean())).sum() / denominator) if denominator else 0.0
    linear = float(values.mean() + slope * (case.target_time - times.mean()))
    monotone = float(values.mean() + min(slope, 0.0) * (case.target_time - times.mean()))
    log_values = np.log(np.maximum(values, 0.0) + 1e-6)
    log_slope = float((centered * (log_values - log_values.mean())).sum() / denominator) if denominator else 0.0
    exponential = float(np.exp(log_values.mean() + min(log_slope, 0.0) * (case.target_time - times.mean())) - 1e-6)
    return {
        "persistence": _clip(float(values[-1])),
        "linear": _clip(linear),
        "linear_nonincreasing": _clip(monotone),
        "exponential_nonincreasing": _clip(exponential),
    }


def ridge_features(case: ForecastCase) -> np.ndarray:
    times = np.asarray(case.prefix_times, dtype=float)
    values = np.asarray(case.prefix_values, dtype=float)
    last_rate = (values[-1] - values[-2]) / max(times[-1] - times[-2], 1e-12)
    predictions = curve_predictions(case)
    return np.asarray(
        [
            values[0],
            values[-1],
            last_rate,
            values[-1] / max(values[0], 1e-6),
            case.target_time - times[-1],
            predictions["linear"],
            predictions["exponential_nonincreasing"],
        ],
        dtype=float,
    )


def image_ridge_features(case: ForecastCase, image_features: Mapping[str, np.ndarray]) -> np.ndarray:
    if len(case.prefix_image_ids) != len(case.prefix_times) or not all(case.prefix_image_ids):
        raise ValueError("Forecast case lacks a prefix image identity")
    vectors = []
    expected_shape = None
    for image_id in case.prefix_image_ids:
        if image_id not in image_features:
            raise ValueError(f"Missing image features for {image_id}")
        vector = np.asarray(image_features[image_id], dtype=float)
        if vector.ndim != 1 or not np.isfinite(vector).all():
            raise ValueError("Image features must be finite vectors")
        expected_shape = vector.shape if expected_shape is None else expected_shape
        if vector.shape != expected_shape:
            raise ValueError("Image feature dimensions are inconsistent")
        vectors.append(vector)
    return np.concatenate([ridge_features(case), *vectors, vectors[-1] - vectors[0]])


FeatureFunction = Callable[[ForecastCase], np.ndarray]


def _fit_ridge(
    cases: list[ForecastCase],
    penalty: float,
    feature_function: FeatureFunction = ridge_features,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if not cases or penalty <= 0:
        raise ValueError("Ridge fitting requires cases and a positive penalty")
    features = np.stack([feature_function(case) for case in cases])
    center = features.mean(axis=0)
    scale = np.maximum(features.std(axis=0), 1e-6)
    design = np.column_stack([np.ones(len(cases)), (features - center) / scale])
    base = np.asarray([curve_predictions(case)["linear"] for case in cases])
    target = np.asarray([case.target for case in cases]) - base
    regularizer = np.eye(design.shape[1]) * penalty
    regularizer[0, 0] = 0.0
    coefficients = np.linalg.solve(design.T @ design + regularizer, design.T @ target)
    return center, scale, coefficients


def _predict_ridge(
    cases: list[ForecastCase],
    model: tuple[np.ndarray, np.ndarray, np.ndarray],
    feature_function: FeatureFunction = ridge_features,
) -> np.ndarray:
    center, scale, coefficients = model
    features = np.stack([feature_function(case) for case in cases])
    design = np.column_stack([np.ones(len(cases)), (features - center) / scale])
    base = np.asarray([curve_predictions(case)["linear"] for case in cases])
    return np.clip(base + design @ coefficients, 0.0, 100.0)


def cluster_balanced_mae(cases: list[ForecastCase], predictions: np.ndarray) -> float:
    if len(cases) != len(predictions) or not cases:
        raise ValueError("Cases and predictions must be nonempty and aligned")
    by_unit: dict[str, list[float]] = defaultdict(list)
    for case, prediction in zip(cases, predictions, strict=True):
        by_unit[case.analysis_unit].append(abs(float(prediction) - case.target))
    return float(np.mean([np.mean(errors) for errors in by_unit.values()]))


def nested_ridge_predictions(
    cases: list[ForecastCase],
    feature_function: FeatureFunction = ridge_features,
) -> tuple[np.ndarray, dict[str, float]]:
    units = sorted({case.analysis_unit for case in cases})
    if len(units) < 3:
        raise ValueError("Nested group validation requires at least three analysis units")
    predictions = np.full(len(cases), np.nan)
    selected: dict[str, float] = {}
    for outer_unit in units:
        train = [case for case in cases if case.analysis_unit != outer_unit]
        test_indices = [index for index, case in enumerate(cases) if case.analysis_unit == outer_unit]
        inner_units = sorted({case.analysis_unit for case in train})
        scores = {}
        for penalty in RIDGE_PENALTIES:
            fold_cases: list[ForecastCase] = []
            fold_predictions: list[float] = []
            for inner_unit in inner_units:
                inner_train = [case for case in train if case.analysis_unit != inner_unit]
                inner_test = [case for case in train if case.analysis_unit == inner_unit]
                model = _fit_ridge(inner_train, penalty, feature_function)
                fold_cases.extend(inner_test)
                fold_predictions.extend(_predict_ridge(inner_test, model, feature_function).tolist())
            scores[penalty] = cluster_balanced_mae(fold_cases, np.asarray(fold_predictions))
        penalty = min(RIDGE_PENALTIES, key=lambda value: (scores[value], -value))
        selected[outer_unit] = penalty
        model = _fit_ridge(train, penalty, feature_function)
        predictions[test_indices] = _predict_ridge(
            [cases[index] for index in test_indices], model, feature_function
        )
    if not np.isfinite(predictions).all():
        raise RuntimeError("Nested ridge left nonfinite predictions")
    return predictions, selected


def _unit_errors(cases: list[ForecastCase], predictions: np.ndarray) -> dict[str, float]:
    grouped: dict[str, list[float]] = defaultdict(list)
    for case, prediction in zip(cases, predictions, strict=True):
        grouped[case.analysis_unit].append(abs(float(prediction) - case.target))
    return {unit: float(np.mean(errors)) for unit, errors in grouped.items()}


def bootstrap_interval(values: np.ndarray, rng: np.random.Generator, repetitions: int) -> tuple[float, float]:
    if repetitions < 100:
        raise ValueError("At least 100 bootstrap repetitions are required")
    draws = rng.choice(values, size=(repetitions, len(values)), replace=True).mean(axis=1)
    low, high = np.quantile(draws, [0.025, 0.975])
    return float(low), float(high)


def evaluate_task(
    cases: list[ForecastCase],
    bootstrap_repetitions: int = 10_000,
    seed: int = 20_261_125,
    image_features: Mapping[str, np.ndarray] | None = None,
) -> tuple[dict[str, object], list[dict[str, object]]]:
    if not cases:
        raise ValueError("No eligible forecast cases")
    predictions = {
        method: np.asarray([curve_predictions(case)[method] for case in cases])
        for method in METHODS
        if method != "ridge_residual"
    }
    predictions["ridge_residual"], selected_numerical = nested_ridge_predictions(cases)
    selected_by_method = {"ridge_residual": selected_numerical}
    methods = list(METHODS)
    if image_features is not None:
        def feature_function(case: ForecastCase) -> np.ndarray:
            return image_ridge_features(case, image_features)

        predictions["image_ridge_residual"], selected_image = nested_ridge_predictions(cases, feature_function)
        selected_by_method["image_ridge_residual"] = selected_image
        methods.append("image_ridge_residual")
    rng = np.random.default_rng(seed)
    unit_errors = {method: _unit_errors(cases, values) for method, values in predictions.items()}
    reference = unit_errors["linear"]
    ridge_reference = unit_errors["ridge_residual"]
    metrics = {}
    for method in methods:
        errors = unit_errors[method]
        ordered_units = sorted(errors)
        values = np.asarray([errors[unit] for unit in ordered_units])
        low, high = bootstrap_interval(values, rng, bootstrap_repetitions)
        differences = np.asarray([errors[unit] - reference[unit] for unit in ordered_units])
        diff_low, diff_high = bootstrap_interval(differences, rng, bootstrap_repetitions)
        ridge_differences = np.asarray([errors[unit] - ridge_reference[unit] for unit in ordered_units])
        ridge_diff_low, ridge_diff_high = bootstrap_interval(ridge_differences, rng, bootstrap_repetitions)
        metrics[method] = {
            "cluster_balanced_mae": float(values.mean()),
            "bootstrap_95_interval": [low, high],
            "difference_vs_linear": float(differences.mean()),
            "difference_bootstrap_95_interval": [diff_low, diff_high],
            "units_better_than_linear": int(np.sum(differences < 0)),
            "units_tied_with_linear": int(np.sum(np.isclose(differences, 0.0))),
            "difference_vs_ridge_residual": float(ridge_differences.mean()),
            "difference_vs_ridge_bootstrap_95_interval": [ridge_diff_low, ridge_diff_high],
        }
    rows = []
    for index, case in enumerate(cases):
        for method in methods:
            prediction = float(predictions[method][index])
            rows.append(
                {
                    "task": case.task,
                    "cell_line": case.cell_line,
                    "analysis_unit": case.analysis_unit,
                    "series_key": case.series_key,
                    "method": method,
                    "prediction_area_pct": prediction,
                    "target_area_pct": case.target,
                    "absolute_error_pp": abs(prediction - case.target),
                    "selected_ridge_penalty": selected_by_method.get(method, {}).get(case.analysis_unit, ""),
                }
            )
    result = {
        "task": cases[0].task,
        "series": len(cases),
        "analysis_units": len({case.analysis_unit for case in cases}),
        "bootstrap_repetitions": bootstrap_repetitions,
        "bootstrap_seed": seed,
        "ridge_penalty_grid": list(RIDGE_PENALTIES),
        "ridge_outer_selected_penalties": selected_by_method,
        "methods": methods,
        "metrics": metrics,
    }
    return result, rows
