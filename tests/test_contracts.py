from dataclasses import FrozenInstanceError, replace

import numpy as np
import pytest

from ca_jepa.contracts import (AvailableObservation, IssuedForecast, PrequentialLedger,
                               SupportMonitor, area_weighted_pool, fixed_grid_tiles,
                               radial_spread, stitch_fixed_tiles, support_error_report,
                               validate_tile_coverage)


def test_prequential_residual_uses_availability_not_target_time():
    ledger = PrequentialLedger()
    ledger.issue(IssuedForecast("f1", "e", 1., 1., 2., 4.))
    ledger.issue(IssuedForecast("f2", "e", 2., 2., 3., 10.))
    ledger.observe(AvailableObservation("e", 2., 2.5, 7.))
    ledger.observe(AvailableObservation("e", 3., 4., 8.))
    assert not ledger.features_at("e", 2.).available
    past = ledger.features_at("e", 3.)
    assert past.count == 1 and past.latest_signed == 3. and past.age_since_latest_available == .5
    assert ledger.features_at("e", 4.).mean_signed == .5
    assert not ledger.features_at("other", 4.).available
    assert ledger.features_at("other", 4.).vector().tolist() == [0.] * 6


def test_prequential_ledger_rejects_revisions_and_retrospective_insertion():
    ledger = PrequentialLedger()
    forecast = IssuedForecast("f", "e", 1., .5, 2., 4.)
    ledger.issue(forecast)
    ledger.observe(AvailableObservation("e", 2., 3., 7.))
    with pytest.raises(ValueError, match="immutable"):
        ledger.issue(replace(forecast, value=7.))
    with pytest.raises(ValueError, match="Retrospective"):
        ledger.issue(IssuedForecast("late", "e", 2., 2., 4., 2.))
    with pytest.raises(ValueError, match="immutable"):
        ledger.observe(AvailableObservation("e", 2., 4., 9.))
    with pytest.raises(FrozenInstanceError):
        forecast.value = 7.
    with pytest.raises(ValueError, match="strictly before"):
        ledger.issue(IssuedForecast("future_input", "e", 3., 4., 5., 4.))


def test_prequential_clocks_are_experiment_local_and_latest_issue_is_explicit():
    ledger = PrequentialLedger()
    ledger.issue(IssuedForecast("z_old", "a", 1., 1., 4., 1.))
    ledger.issue(IssuedForecast("a_new", "a", 2., 2., 4., 3.))
    ledger.observe(AvailableObservation("a", 4., 4., 7.))
    ledger.issue(IssuedForecast("b", "b", 1., 1., 2., 9.))
    assert ledger.features_at("a", 4., max_records=1).latest_signed == 4.
    assert not ledger.features_at("b", 4.).available


def test_fixed_tiling_roundtrip_padding_and_exact_area_pool():
    image = np.arange(70, dtype=np.float64).reshape(2, 5, 7)
    tiles = fixed_grid_tiles(image, (3, 4), pad_value=-999)
    assert tiles.pixels.shape == (4, 2, 3, 4)
    assert tiles.valid_mask.sum() == 35
    assert np.all(validate_tile_coverage(tiles) == 1)
    np.testing.assert_array_equal(stitch_fixed_tiles(tiles), image)
    local_means = np.stack([pixel[:, mask].mean(1) for pixel, mask in zip(tiles.pixels, tiles.valid_mask)])
    np.testing.assert_allclose(area_weighted_pool(local_means, tiles), image.mean((1, 2)))


def test_tiling_rejects_a_removed_or_duplicate_tile_and_wrong_padding():
    tiles = fixed_grid_tiles(np.ones((5, 7)), (3, 4))
    with pytest.raises(ValueError, match="every original pixel"):
        validate_tile_coverage(replace(tiles, pixels=tiles.pixels[:-1], valid_mask=tiles.valid_mask[:-1], geometry=tiles.geometry[:-1]))
    with pytest.raises(ValueError, match="every original pixel"):
        validate_tile_coverage(replace(tiles, pixels=np.concatenate([tiles.pixels, tiles.pixels[:1]]),
                                      valid_mask=np.concatenate([tiles.valid_mask, tiles.valid_mask[:1]]),
                                      geometry=(*tiles.geometry, tiles.geometry[0])))
    altered = tiles.valid_mask.copy()
    altered[-1] = True
    with pytest.raises(ValueError, match="Padding"):
        validate_tile_coverage(replace(tiles, valid_mask=altered))


def test_radial_spread_exact_geometry_masks_and_physical_scale():
    positions = np.array([[3., 4.], [6., 8.], [0., 1.], [20., 0.], [4., 3.]])
    result = radial_spread(positions, [0., 0.], 2., roi_bounds=(-1., -1., 20., 20.),
                           boundary_mask=np.array([1, 1, 1, 1, 0], dtype=bool), micrometers_per_unit=2.)
    assert result.count == 2 and result.primary_mask and result.count_mask
    assert result.mean_micrometers == pytest.approx(11.)  # ((5-2)+(10-2))/2 *2
    assert result.exclusions == {"annotation_mask": 0, "boundary_mask": 1, "outside_roi": 1, "on_or_inside_bead": 1}
    assert result.eligible_nuclei.tolist() == [True, True, False, False, False]


def test_zero_cell_mean_is_undefined_but_count_remains_observed():
    result = radial_spread(np.empty((0, 2)), [0., 0.], 2., roi_bounds=(-3., -3., 3., 3.))
    assert result.mean_micrometers is None and not result.primary_mask
    assert result.count == 0 and result.count_mask
    inside = radial_spread([[0., 1.], [0., 2.]], [0., 0.], 2., roi_bounds=(-3., -3., 3., 3.))
    assert inside.count == 0 and not inside.primary_mask


def test_radial_contract_rejects_observed_nonfinite_and_ambiguous_masks():
    with pytest.raises(ValueError, match="finite"):
        radial_spread([[np.nan, 1.]], [0., 0.], 2., roi_bounds=(-3., -3., 3., 3.))
    masked = radial_spread([[np.nan, 1.]], [0., 0.], 2., roi_bounds=(-3., -3., 3., 3.), nuclei_mask=np.array([False]))
    assert masked.count == 0
    with pytest.raises(ValueError, match="boolean"):
        radial_spread([[1., 1.]], [0., 0.], 2., roi_bounds=(-3., -3., 3., 3.), nuclei_mask=[1])


def roles():
    return {"fit": ["a", "b"], "meta": ["c"], "select": ["s1", "s2"], "calibration": ["cal"], "test": ["test"]}


def test_support_fit_reference_and_threshold_respect_roles():
    monitor = SupportMonitor.fit([[0., 0.], [2., 2.], [1., 1.]], ["a", "b", "c"], roles())
    frozen = monitor.with_selection_threshold([[1., 1.], [3., 3.]], ["s1", "s2"], quantile=.5)
    supported, distances = frozen.supported([[1., 1.], [100., 100.]])
    assert supported.tolist() == [True, False]
    assert distances[0] == 0
    with pytest.raises(ValueError, match="non-development"):
        SupportMonitor.fit([[0., 0.]], ["test"], roles())
    with pytest.raises(ValueError, match="exactly.*selection"):
        monitor.with_selection_threshold([[1., 1.]], ["test"])
    with pytest.raises(ValueError, match="cannot be revised"):
        frozen.with_selection_threshold([[1., 1.], [2., 2.]], ["s1", "s2"])


def test_support_threshold_uses_group_maximum_and_readonly_train_statistics():
    monitor = SupportMonitor.fit([[0.], [2.]], ["a", "b"], roles())
    frozen = monitor.with_selection_threshold([[1.], [10.], [3.]], ["s1", "s1", "s2"], quantile=1.)
    assert frozen.threshold == 8.
    np.testing.assert_array_equal(frozen.center, [1.])
    with pytest.raises(ValueError):
        frozen.center[0] = 99
    assert not monitor.threshold


def test_selective_reporting_cannot_hide_unsupported_errors_or_failed_forecasts():
    report = support_error_report([1., 10.], [0., 0.], ["a", "b"], np.array([True, False]))
    assert report["all_case_mae"] == 5.5 and report["selective_mae"] == 1.
    assert report["retained_fraction"] == .5
    failed = support_error_report([1., np.nan], [0., 0.], ["a", "b"], np.array([True, False]))
    assert failed["all_case_mae"] is None and not failed["all_case_complete"]
    assert failed["failed_predictions"] == 1 and failed["eligible_predictions"] == 2


def test_support_metrics_keep_hierarchy_at_group_level_and_ignore_missing_labels():
    report = support_error_report([[0., 2.], [4., 4.], [10., 999.]], np.zeros((3, 2)),
                                  ["a", "a", "b"], np.ones(3, dtype=bool),
                                  eligible=np.array([[1, 1], [1, 1], [1, 0]], dtype=bool))
    assert report["all_case_mae"] == pytest.approx(6.25)  # A mean((0+2)/2,4)=2.5; B=10
    assert report["eligible_predictions"] == 5 and report["independent_groups"] == 2


def test_empty_support_report_does_not_invent_a_zero_error():
    report = support_error_report([], [], [], np.array([], dtype=bool))
    assert report["all_case_mae"] is None and report["selective_mae"] is None
    assert report["eligible_predictions"] == 0 and report["independent_groups"] == 0
