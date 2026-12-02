import numpy as np
import pytest

from ca_jepa.boundary_forecast import METHODS, coarse_occupancy, forecast_boundary


def stripe():
    masks = np.zeros((2, 32, 32), dtype=bool)
    masks[0, :, 4:28] = True
    masks[1, :, 8:24] = True
    return masks


@pytest.mark.parametrize("method", METHODS)
def test_causal_identity_closure_and_bounds(method):
    masks = stripe()
    np.testing.assert_array_equal(forecast_boundary(masks, [75, 50], [0, 1], 1, method), masks[-1])
    result = forecast_boundary(masks, [75, 50], [0, 1], 2, method)
    assert np.isfinite(result).all() and result.min() >= 0 and result.max() <= 1
    assert np.all(result[~masks[-1]] == 0)
    masks[-1] = False
    assert not forecast_boundary(masks, [75, 0], [0, 1], 2, method).any()


def test_erosion_mass_and_rotation():
    masks = stripe()
    result = forecast_boundary(masks, [75, 50], [0, 1], 2, "erosion_linear")
    assert result.sum() == pytest.approx(32 * 8)
    rotated = forecast_boundary(np.rot90(masks, axes=(1, 2)), [75, 50], [0, 1], 2, "erosion_linear")
    np.testing.assert_allclose(rotated, np.rot90(result))
    assert result[:, 12:20].all()
    assert not result[:, :12].any()


def test_distance_velocity_tracks_moving_boundary():
    result = forecast_boundary(stripe(), [75, 50], [0, 1], 2, "distance_velocity")
    assert result[:, 12:20].all()
    assert not result[:, :12].any()


@pytest.mark.parametrize("times,future,areas", [([0, 0], 2, [75, 50]), ([0, 1], 0, [75, 50]),
                                             ([0, 1], 2, [75, np.nan])])
def test_invalid_prefix_rejected(times, future, areas):
    with pytest.raises(ValueError):
        forecast_boundary(stripe(), areas, times, future, "erosion_linear")


def test_coarse_preserves_mass():
    field = np.zeros((256, 256))
    field[:, 80:176] = 0.5
    assert coarse_occupancy(field).mean() == field.mean()
