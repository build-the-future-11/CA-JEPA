import numpy as np
import pytest

from ca_jepa.shape_baselines import ShapeRegressor, area_projection, kpp_step, spatial_baselines


def test_area_curves_use_physical_horizon():
    assert area_projection([40, 30], [0, 24], 48, "linear") == pytest.approx(0.2)
    assert area_projection([40, 30], [0, 12], 36, "linear") == pytest.approx(0.1)
    assert area_projection([40, 30], [0, 24], 48, "exponential") == pytest.approx(0.225)
    for mode in ("linear", "exponential", "logistic", "damped"):
        assert area_projection([40, 0], [0, 24], 48, mode) == 0
    with pytest.raises(ValueError):
        area_projection([40, 30], [0, 24], 12, "linear")


def test_kpp_homogeneous_equilibria_and_diffusion_mass():
    for constant in (0.0, 1.0):
        np.testing.assert_allclose(kpp_step(np.full((16, 16), constant), 1, 3, 2), constant)
    field = np.zeros((16, 16)); field[4:12, 4:12] = 1
    result = kpp_step(field, 0.2, 0, 1)
    assert result.sum() == pytest.approx(field.sum())
    assert result.min() >= 0 and result.max() <= 1


@pytest.mark.parametrize("kind", ["ridge", "rbf"])
def test_regressor_roundtrip_and_training_only_scaling(kind, tmp_path):
    x = np.arange(24).reshape(8, 3).astype(float)
    y = np.repeat(np.linspace(0, 1, 8)[:, None], 64, axis=1)
    model = ShapeRegressor(kind).fit(x[:6], y[:6], np.array(["a", "a", "b", "b", "c", "c"]))
    np.testing.assert_allclose(model.center, x[:6].mean(0))
    before = model.predict(x[6:])
    model.save(tmp_path / "model.npz")
    np.testing.assert_array_equal(before, ShapeRegressor.load(tmp_path / "model.npz").predict(x[6:]))
    assert before.shape == (2, 64) and np.all((before >= 0) & (before <= 1))


def test_optical_flow_extrapolates_translation_in_correct_direction():
    masks = np.zeros((2, 256, 256), bool)
    masks[0, 64:192, 64:128] = True
    masks[1, 64:192, 80:144] = True
    output = spatial_baselines(masks, [12.5, 12.5], [0, 1], 2)
    columns = np.arange(8)[None, :]
    old_centroid = float((output["persistence"] * columns).sum() / output["persistence"].sum())
    new_centroid = float((output["optical_flow_tvl1"] * columns).sum() / output["optical_flow_tvl1"].sum())
    assert new_centroid > old_centroid + 0.1
