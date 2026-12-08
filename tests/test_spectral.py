import math
import pytest
import torch

from ca_jepa.spectral import FourierBands, ChannelFrequencyComposer, spatial_filter_bands


@pytest.mark.parametrize('shape,padding', [((2, 1, 32, 32), 0), ((1, 3, 31, 47), 7),
                                          ((1, 1, 256, 256), 8)])
def test_partition_and_exact_reconstruction(shape, padding):
    torch.manual_seed(7)
    x = torch.randn(shape, dtype=torch.float64)
    bank = FourierBands(padding=padding).double()
    bands = bank(x)
    torch.testing.assert_close(bands.sum(1), x, atol=2e-12, rtol=2e-12)
    masks = bank.masks(shape[-2] + 2 * padding, shape[-1] + 2 * padding,
                       device=x.device, dtype=x.dtype)
    assert masks.min() >= 0
    torch.testing.assert_close(masks.sum(0), torch.ones_like(masks[0]), atol=1e-15, rtol=1e-15)


def test_dc_stays_in_coarse_band():
    x = torch.full((1, 2, 32, 32), 3., dtype=torch.float64)
    bands = FourierBands(padding=0).double()(x)
    torch.testing.assert_close(bands[:, 0], x, atol=1e-12, rtol=0)
    assert bands[:, 1:].abs().max() < 1e-12


@pytest.mark.parametrize('mode,dominant', [(2, 0), (8, 1), (24, 2)])
def test_known_sinusoid_routes_to_expected_band(mode, dominant):
    coords = torch.arange(64, dtype=torch.float64)
    x = torch.cos(2 * math.pi * mode * coords / 64)[None, None, None].expand(1, 1, 64, 64)
    bands = FourierBands(padding=0).double()(x)
    energy = bands.square().mean((0, 2, 3, 4))
    assert energy.argmax() == dominant
    assert energy[dominant] > 0.7 * energy.sum()


def test_translation_preserves_phase_without_padding():
    torch.manual_seed(2)
    x = torch.randn(1, 1, 32, 32, dtype=torch.float64)
    bank = FourierBands(padding=0).double()
    torch.testing.assert_close(bank(x.roll((3, 7), (-2, -1))),
                               bank(x).roll((3, 7), (-2, -1)), atol=1e-12, rtol=1e-12)


def test_learned_cutoffs_have_finite_nonzero_gradients_and_remain_ordered():
    torch.manual_seed(11)
    x = torch.randn(1, 2, 32, 32, dtype=torch.float64, requires_grad=True)
    bank = FourierBands().double()
    bank(x)[:, 1].square().mean().backward()
    assert torch.isfinite(x.grad).all()
    assert torch.isfinite(bank.raw_intervals.grad).all()
    assert bank.raw_intervals.grad.abs().max() > 1e-8
    with torch.no_grad():
        bank.raw_intervals.copy_(torch.tensor([-20., 10., -10.]))
    edges = bank.cutoffs()
    assert 0 < edges[0] < edges[1] < math.sqrt(0.5)


def test_multichannel_identity_initialization_and_finite_gradients():
    torch.manual_seed(3)
    model = ChannelFrequencyComposer(('synthetic_A', 'synthetic_B')).double()
    x = torch.randn(2, 2, 32, 32, dtype=torch.float64)
    out = model(x)
    torch.testing.assert_close(out['composed_channels'], x, atol=1e-12, rtol=1e-12)
    torch.testing.assert_close(out['channel_band_weights'].sum((1, 2)), torch.ones(2, dtype=x.dtype))
    loss = out['composed_channels'].square().mean() + out['embedding'].square().mean()
    loss.backward()
    assert model.gain.weight.grad.abs().max() > 0
    assert all(p.grad is None or torch.isfinite(p.grad).all() for p in model.parameters())


def test_missing_channel_is_excluded_even_if_its_pixels_are_nan():
    torch.manual_seed(4)
    model = ChannelFrequencyComposer(('synthetic_A', 'synthetic_B')).eval()
    x = torch.randn(2, 2, 32, 32)
    mask = torch.tensor([[True, False], [False, True]])
    first = model(x, mask)
    replaced = x.clone()
    replaced[~mask] = float('nan')
    second = model(replaced, mask)
    for key in ('embedding', 'composed_channels', 'channel_band_weights'):
        torch.testing.assert_close(first[key], second[key], rtol=0, atol=0)
    assert (first['channel_band_weights'] * (~mask)[:, None]).sum() == 0
    assert first['composed_channels'][~mask].abs().max() == 0
    with pytest.raises(ValueError):
        model(x, torch.zeros_like(mask))


def test_learned_composition_retains_original_decomposition():
    model = ChannelFrequencyComposer(('synthetic_A', 'synthetic_B')).double()
    with torch.no_grad():
        model.gain.bias.fill_(1.)
    x = torch.randn(1, 2, 32, 32, dtype=torch.float64)
    out = model(x)
    torch.testing.assert_close(out['reconstruction'], x, atol=1e-12, rtol=1e-12)
    assert not torch.allclose(out['composed_channels'], x)
    assert out['gains'].min() >= 0.5 and out['gains'].max() <= 1.5


def test_invalid_observed_pixels_and_channel_identity_fail():
    model = ChannelFrequencyComposer()
    with pytest.raises(ValueError):
        model(torch.full((1, 1, 32, 32), float('nan')))
    with pytest.raises(ValueError):
        model(torch.zeros(1, 2, 32, 32))
    with pytest.raises(ValueError):
        FourierBands(cutoffs=(0.2, 0.1))


def test_spatial_filter_control_is_sum_preserving_and_capacity_matched():
    torch.manual_seed(17)
    values = torch.randn(2, 2, 32, 40, dtype=torch.float64)
    bands = spatial_filter_bands(values)
    torch.testing.assert_close(bands.sum(1), values, atol=2e-12, rtol=2e-12)
    spatial = ChannelFrequencyComposer(('a', 'b'), decomposition='spatial').double()
    fourier = ChannelFrequencyComposer(('a', 'b'), decomposition='fourier').double()
    assert sum(parameter.numel() for parameter in spatial.parameters()) == sum(
        parameter.numel() for parameter in fourier.parameters()
    )
    output = spatial(values)
    torch.testing.assert_close(output['reconstruction'], values, atol=2e-12, rtol=2e-12)
    output['embedding'].square().mean().backward()
    assert all(parameter.grad is None or torch.isfinite(parameter.grad).all() for parameter in spatial.parameters())
