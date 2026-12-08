import numpy as np
import pytest
from scipy.ndimage import distance_transform_edt

from ca_jepa.boundary_forecast import _distance, forecast_boundary
from ca_jepa.lean_front import LeanFront, damped_horizon, retain_mass, select_front
from ca_jepa.shape_baselines import spatial_baselines
from ca_jepa.shape_audit_metrics import paired_harm, shape_diagnostics


def stripe():
    masks = np.zeros((2, 16, 16), dtype=bool)
    masks[0, :, 2:14] = 1
    masks[1, :, 4:12] = 1
    return masks


def test_distance_matches_legacy_exhaustively_including_edges():
    for number in range(512):
        mask = np.array([(number >> i) & 1 for i in range(9)], bool).reshape(3, 3)
        if mask.all() or not mask.any():
            continue
        padded = np.pad(mask, 3, mode="reflect")
        old = distance_transform_edt(padded) - distance_transform_edt(~padded)
        old -= .5 * np.sign(old)
        np.testing.assert_array_equal(_distance(mask), old[3:6, 3:6])


@pytest.mark.parametrize("damping", [.5, .8, .95, 1.])
@pytest.mark.parametrize("geometry", [0., .5, 1.])
def test_front_mass_clock_symmetry_and_causal_support(damping, geometry):
    model = LeanFront(damping, geometry)
    masks = stripe()
    result = model.predict(masks, [75, 50], [3, 5], 8)
    expected_mass = masks[-1].sum() * max(0, 1 - .5 * damped_horizon(1.5, damping))
    assert result.sum() == pytest.approx(expected_mass)
    assert not result[~masks[-1]].any()
    assert 0 <= result.min() <= result.max() <= 1
    np.testing.assert_array_equal(model.predict(masks, [75, 50], [3, 5], 5), masks[-1])
    np.testing.assert_allclose(result, model.predict(masks, [75, 50], [30, 50], 80))
    np.testing.assert_allclose(np.rot90(result), model.predict(np.rot90(masks, axes=(1, 2)), [75, 50], [3, 5], 8))


def test_linear_erosion_is_exact_legacy_special_case():
    for seed in range(10):
        masks = np.random.default_rng(seed).random((2, 31, 47)) > .4
        expected = forecast_boundary(masks, [50, 40], [0, 3], 4.3, "erosion_linear")
        np.testing.assert_allclose(LeanFront().predict(masks, [50, 40], [0, 3], 4.3), expected, atol=1e-14)


def test_mass_projection_fractional_ties_constant_and_degenerate_masks():
    mask = np.ones((5, 7), bool)
    np.testing.assert_allclose(retain_mass(mask, 17.5), .5)
    assert retain_mass(np.zeros((2, 2), bool), 0).sum() == 0
    np.testing.assert_array_equal(LeanFront().predict(stripe(), [50, 75], [0, 1], 9), stripe()[-1])
    assert not LeanFront().predict(stripe(), [50, 0], [0, 1], 2).any()
    for bad in [-1, 36, np.nan]:
        with pytest.raises(ValueError):
            retain_mass(mask, bad)


def test_invalid_prefix_does_not_silently_coerce_masks():
    invalid = np.ones((2, 256, 256)) * .25
    with pytest.raises(ValueError):
        spatial_baselines(invalid, [50, 40], [0, 1], 2)
    with pytest.raises(ValueError):
        LeanFront().predict(invalid, [50, 40], [0, 1], 2)
    for times, future in [([0, 0], 2), ([0, 1], .5), ([0, 1], np.nan)]:
        with pytest.raises(ValueError):
            LeanFront().predict(stripe(), [75, 50], times, future)


def test_selection_balances_domains_and_replicated_cases():
    target = np.zeros((3, 2, 2))
    prediction = np.array([np.full_like(target, .4), np.array([np.zeros((2, 2)), np.zeros((2, 2)), np.ones((2, 2))])])
    configs = [(1, 0), (1, 1)]
    chosen, scores = select_front(prediction, target, ["a", "b", "c"], ["A", "A", "B"], configs)
    assert chosen == 0 and scores == pytest.approx([.4, .5])
    repeated = [0, 0, 0, 1, 2]
    new, other = select_front(prediction[:, repeated], target[repeated], np.array(["a", "b", "c"])[repeated],
                              np.array(["A", "A", "B"])[repeated], configs)
    assert new == chosen and other == pytest.approx(scores)


def test_failure_bounds_keep_all_cases_and_groups():
    target = np.zeros((3, 2, 2))
    pred = target.copy()
    pred[0] = .2
    pred[1, 0, 0] = np.nan
    result = shape_diagnostics(pred, target, ["a", "a", "b"])
    assert result["all_case_mae_bounds"] == pytest.approx([.05, .3])
    assert result["conditional_shape_mae"] == pytest.approx(.1)
    assert result["complete_groups"] == 1 and result["failed_cases"] == 1
    with pytest.raises(ValueError):
        paired_harm(pred, target, target, ["a", "a", "b"])


def test_mass_spatial_diagnostics_detect_equal_mass_displacement():
    target = np.array([[[1., 0.], [1., 0.]]])
    pred = target[:, :, ::-1]
    result = shape_diagnostics(pred, target, ["a"])
    assert result["mass_mae"] == 0
    assert result["centered_spatial_mae"] == 1
    harm = paired_harm(pred, target, target, ["a"])
    assert harm["fraction_harmed_beyond_margin"] == 1
    assert harm["mean_excess_harm"] == pytest.approx(.99)
