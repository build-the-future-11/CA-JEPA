from ca_jepa.external_benchmark import (
    ForecastCase,
    ForecastTask,
    build_cases,
    cluster_balanced_mae,
    curve_predictions,
    evaluate_task,
)


def endpoint_row(series, unit, timepoint, area, status="joined"):
    return {
        "series_key": series,
        "analysis_unit": unit,
        "cell_line": "HUVEC",
        "timepoint_h": str(timepoint),
        "area_pct": str(area),
        "analyzable": "sim",
        "join_status": status,
    }


def case(unit, offset=0.0):
    return ForecastCase(
        task="test",
        cell_line="HUVEC",
        analysis_unit=unit,
        series_key=f"series-{unit}",
        prefix_times=(0.0, 8.0),
        prefix_values=(40.0 + offset, 32.0 + offset),
        target_time=12.0,
        target=28.0 + offset,
    )


def test_build_cases_requires_every_linked_timepoint():
    task = ForecastTask("task", "HUVEC", (0.0, 8.0), 12.0)
    rows = [endpoint_row("complete", "unit-1", timepoint, area) for timepoint, area in ((0, 40), (8, 32), (12, 28))]
    rows += [endpoint_row("broken", "unit-2", 0, 40, "rejected"), endpoint_row("broken", "unit-2", 8, 32), endpoint_row("broken", "unit-2", 12, 28)]
    cases = build_cases(rows, task)
    assert [item.series_key for item in cases] == ["complete"]


def test_curve_predictions_and_cluster_balancing_are_exact():
    first = case("unit-1")
    second = case("unit-2", 5.0)
    assert curve_predictions(first)["linear"] == 28.0
    assert cluster_balanced_mae([first, second], [28.0, 34.0]) == 0.5


def test_nested_benchmark_is_deterministic_and_group_safe():
    cases = [case(f"unit-{index}", float(index)) for index in range(5)]
    first, predictions = evaluate_task(cases, bootstrap_repetitions=200, seed=7)
    second, _ = evaluate_task(cases, bootstrap_repetitions=200, seed=7)
    assert first == second
    assert first["analysis_units"] == first["series"] == 5
    assert len(predictions) == 5 * 5
    selected = first["ridge_outer_selected_penalties"]["ridge_residual"]
    assert set(selected) == {case.analysis_unit for case in cases}


def test_image_ablation_adds_a_separate_nested_model():
    cases = []
    features = {}
    for index in range(5):
        item = case(f"unit-{index}", float(index))
        image_ids = (f"image-{index}-0", f"image-{index}-1")
        item = ForecastCase(**{**item.__dict__, "prefix_image_ids": image_ids})
        cases.append(item)
        features[image_ids[0]] = [0.1 * index, 0.2]
        features[image_ids[1]] = [0.1 * index, 0.3]
    result, predictions = evaluate_task(cases, bootstrap_repetitions=200, seed=7, image_features=features)
    assert "image_ridge_residual" in result["methods"]
    assert len(predictions) == 5 * 6
