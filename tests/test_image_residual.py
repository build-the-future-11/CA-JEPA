import numpy as np

from ca_jepa.image_residual import (
    ResidualKernel,
    SelectiveBenefitGate,
    causal_shape_fallback,
    cross_fitted_selective_gate,
    group_mae,
)


def test_weighted_kernel_matches_direct_linear_system():
    rng = np.random.default_rng(17)
    xn, xi = rng.normal(size=(6, 3)), rng.normal(size=(6, 5))
    y, anchor = rng.uniform(size=6), rng.uniform(size=6)
    groups = np.array([0, 0, 1, 2, 2, 2])
    model = ResidualKernel(penalty=.7, image_weight=.4, scale=2., bound=.25)
    model.fit(xn, xi, y, anchor, groups)
    kn, ki = model.parts(xn, xi)
    weights = np.array([1/2, 1/2, 1, 1/3, 1/3, 1/3])*2
    expected_dual = np.linalg.solve(kn+.4*ki+.7*np.diag(1/weights), y-anchor)
    np.testing.assert_allclose(model.dual, expected_dual, atol=1e-12)
    expected = np.maximum(0, anchor+np.clip((kn+.4*ki)@expected_dual, -.25, .25))
    np.testing.assert_allclose(model.predict(xn, xi, anchor), expected)


def test_reopens_zero_anchor_and_preserves_reload(tmp_path):
    xn = np.array([[0.], [1.], [2.], [3.]])
    xi = np.array([[0., 1.], [1., 0.], [0., 1.], [1., 0.]])
    model = ResidualKernel(penalty=.01, image_weight=1.)
    model.fit(xn, xi, np.full(4, .2), np.zeros(4), np.arange(4))
    before = model.predict(xn, xi, np.zeros(4))
    assert (before > .15).all()
    assert (before <= .25).all()
    model.save(tmp_path/'model.npz')
    after = ResidualKernel.load(tmp_path/'model.npz').predict(xn, xi, np.zeros(4))
    np.testing.assert_array_equal(before, after)


def test_kernel_supports_bounded_multioutput_forecasts(tmp_path):
    xn = np.arange(12, dtype=float).reshape(6, 2)
    xi = np.eye(6)
    target = np.column_stack([np.linspace(0, 1, 6), np.linspace(1, 0, 6)])
    anchor = np.full_like(target, .5)
    model = ResidualKernel(penalty=.1, image_weight=1., bound=.4)
    model.fit(xn, xi, target, anchor, np.arange(6))
    predicted = model.predict(xn, xi, anchor)
    assert predicted.shape == target.shape
    assert (predicted >= 0).all()
    assert (np.abs(predicted-anchor) <= .4+1e-12).all()
    model.save(tmp_path/'multi.npz')
    np.testing.assert_allclose(ResidualKernel.load(tmp_path/'multi.npz').predict(xn, xi, anchor), predicted)


def test_causal_shape_fallback_projects_last_observed_support():
    shapes = np.array([
        [[1.0, 0.5], [0.0, 0.0]],
        [[0.8, 0.4], [0.0, 0.0]],
        [[0.6, 0.3], [0.0, 0.0]],
    ])
    areas = np.array([1.0, 0.8, 0.4])
    times = np.array([0.0, 8.0, 12.0])
    exponential = causal_shape_fallback(shapes, areas, times, 24.0)
    linear = causal_shape_fallback(shapes, areas, times, 24.0, mode="linear")
    np.testing.assert_allclose(exponential, shapes[-1] * 0.5**3)
    assert np.all(linear == 0)


def test_causal_shape_fallback_validates_causal_inputs():
    shapes = np.ones((2, 2, 2))
    with np.testing.assert_raises_regex(ValueError, "target time"):
        causal_shape_fallback(shapes, np.ones(2), np.array([0.0, 1.0]), 1.0)
    with np.testing.assert_raises_regex(ValueError, "mode"):
        causal_shape_fallback(shapes, np.ones(2), np.array([0.0, 1.0]), 2.0, mode="chosen_after_scoring")


def test_numerical_model_is_independent_of_images_and_group_balanced():
    rng = np.random.default_rng(3)
    xn, xi = rng.normal(size=(5, 3)), rng.normal(size=(5, 4))
    model = ResidualKernel(image_weight=0.)
    model.fit(xn, xi, rng.uniform(size=5), np.ones(5), np.arange(5))
    np.testing.assert_array_equal(model.predict(xn, xi, np.ones(5)),
                                  model.predict(xn, xi+1000, np.ones(5)))
    assert group_mae(np.array([0., 0., 0.]), np.array([1., 1., 3.]), np.array([0, 0, 1])) == 2.


def test_selective_gate_learns_group_cross_fitted_image_use_and_reloads(tmp_path):
    groups = np.repeat(np.arange(8), 2)
    horizon = np.tile([-1., 1.], 8)
    features = np.column_stack([horizon, groups/7])
    target = np.zeros(len(groups))
    numerical = np.full(len(groups), .2)
    image = np.where(horizon < 0, .05, .35)
    gate, choice, search, prediction, benefit = cross_fitted_selective_gate(
        features, target, image, numerical, groups, penalties=(.1, 1.), margins=(0., .01))
    assert len(search) == 4
    assert np.isfinite(benefit).all()
    assert choice['image_selection_fraction'] == .5
    assert group_mae(target, prediction, groups) < group_mae(target, numerical, groups)
    gate.save(tmp_path/'gate.npz')
    restored = SelectiveBenefitGate.load(tmp_path/'gate.npz')
    np.testing.assert_array_equal(gate.image_selected(features), restored.image_selected(features))
    np.testing.assert_allclose(gate.predict(features, image, numerical),
                               restored.predict(features, image, numerical))


def test_selective_gate_refuses_nonfinite_or_single_group_inputs():
    features = np.ones((4, 2))
    values = np.ones(4)
    with np.testing.assert_raises(ValueError):
        SelectiveBenefitGate().fit(features, values, values, values, np.zeros(4))
    features[0, 0] = np.nan
    with np.testing.assert_raises(ValueError):
        SelectiveBenefitGate().fit(features, values, values, values, np.arange(4))
