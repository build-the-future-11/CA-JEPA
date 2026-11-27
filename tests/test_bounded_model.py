import copy

import torch

from ca_jepa.data import corrupt_prefix, make_batch, make_synthetic
from ca_jepa.model import CAJEPA, ModelConfig, mixture_quantile
from ca_jepa.preprocessing import Standardizer


def setup():
    torch.set_num_threads(1)
    raw = make_batch(make_synthetic(n_groups=4, image_size=16), 2., [5., 8., 10.])
    scaler = Standardizer.fit(raw)
    model = CAJEPA(ModelConfig.compact(metadata_dim=3, context_dim=1, residual_prior=True,
                   safe_residual_gate=True, temporal_delta_fusion=True, exact_safe_median=True,
                   learned_numerical_anchor=True, temporal_rate_normalization=True))
    with torch.no_grad():
        model.visual_head.weight.normal_(std=.1)
        model.numerical_head.weight.normal_(std=.02)
        model.delta_projection.weight.normal_(std=.1)
        model.gate[-1].bias[:] = torch.tensor([2., -2.])
    return raw, scaler, model


def test_reported_median_is_bounded_forecast_after_learning():
    raw, scaler, model = setup()
    output = model(scaler.transform(raw))
    actual = mixture_quantile(output)
    assert torch.allclose(actual, output['safe_point'], atol=2e-6, rtol=2e-5)
    bound = model.config.residual_bound * model.config.safe_gate_max
    assert ((actual-output['baseline_point']).abs() <= bound+2e-6).all()
    assert ((actual-output['baseline_point']).abs() > 1e-7).any()


def test_numerical_control_and_missing_image_fallback_match():
    raw, scaler, model = setup()
    control = copy.deepcopy(model)
    control.config = copy.deepcopy(model.config)
    control.config.gate_mode = 'numerical'
    absent = scaler.transform(corrupt_prefix(raw, image_missing=1.))
    output = model(absent)
    expected = control(absent)
    assert torch.allclose(mixture_quantile(output), mixture_quantile(expected), atol=2e-6)
    assert output['correction_gate'].eq(0).all()
    # Conditional on identical numerical/missingness inputs, image pixels cannot
    # affect the anchor, even when every branch has nonzero learned weights.
    batch = scaler.transform(raw)
    altered = copy.deepcopy(batch)
    altered['images'].normal_(mean=10., std=3.)
    assert torch.equal(model(batch)['baseline_point'], model(altered)['baseline_point'])
    assert torch.equal(mixture_quantile(control(batch)), mixture_quantile(control(altered)))
    # Availability must also be isolated through all shared feature/context
    # paths, including time-varying conditioning during the forecast rollout.
    assert torch.equal(model(batch)['baseline_point'], model(absent)['baseline_point'])
    assert torch.equal(mixture_quantile(control(batch)), mixture_quantile(control(absent)))
    altered['context'].fill_(999.)
    altered['future_context']=torch.full((4,3,1),-999.)
    altered['numerical'][...,3].fill_(100.)
    assert torch.equal(model(batch)['baseline_point'], model(altered)['baseline_point'])


def test_future_and_missing_image_values_do_not_enter_temporal_path():
    raw, scaler, model = setup()
    raw['image_mask'][:, 1] = False
    batch = scaler.transform(raw)
    altered = copy.deepcopy(batch)
    altered['images'][:, 1] = 123.
    altered['target'][:] = 999.
    altered['future_images'][:] = -100.
    for key in ('mu', 'sigma', 'weights', 'zero_logit'):
        assert torch.equal(model(batch)[key], model(altered)[key])
