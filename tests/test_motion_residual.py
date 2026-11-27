import numpy as np
import torch

from ca_jepa.motion_residual import MotionResidual, WindowTransform
from ca_jepa.pixel_residual import PixelResidual


def test_transform_roundtrip_and_training_state_is_immutable():
    rng = np.random.default_rng(44)
    arrays = [rng.normal(size=(12, n)) for n in [4,24,6]]
    fitted = WindowTransform().fit(*arrays)
    saved = {k:v.copy() for k,v in vars(fitted).items()}
    expected = fitted.transform(*arrays)
    fitted.transform(*(a+100 for a in arrays))
    for k,v in saved.items():
        np.testing.assert_array_equal(vars(fitted)[k],v)
    restored = WindowTransform.from_state(fitted.state()).transform(*arrays)
    for before,after in zip(expected,restored):
        np.testing.assert_array_equal(before,after)


def test_direct_network_can_reopen_closed_anchor_without_gate():
    torch.manual_seed(17)
    model = MotionResidual(4,6,True)
    numerical,image = torch.randn(8,4),torch.randn(8,6)
    anchor = torch.zeros(8)
    before = model(numerical,image,anchor)
    assert torch.equal(before,anchor)
    optimizer = torch.optim.SGD(model.parameters(),lr=.1)
    (before-.2).square().mean().backward()
    optimizer.step()
    after = model(numerical,image,anchor)
    assert torch.all(after > 0)
    assert torch.all(after <= .25)


def test_pixel_auxiliary_reaches_encoder_at_zero_residual_initialization():
    torch.manual_seed(17)
    model = PixelResidual(4,True)
    numerical,pixels = torch.randn(4,4),torch.randn(4,4,128,128)
    anchor = torch.full((4,),.4)
    forecast,area = model(numerical,pixels,anchor)
    assert torch.equal(forecast,anchor)
    ((area-.7)**2).mean().backward()
    assert model.encoder[0].weight.grad.abs().sum() > 0
    assert all(torch.isfinite(p.grad).all() for p in model.parameters() if p.grad is not None)


def test_negative_raw_forecast_receives_training_gradient():
    model = MotionResidual(2,2,True)
    with torch.no_grad():
        model.fusion[-1].bias.fill_(-1.)
    x = torch.ones(3,2)
    anchor = torch.zeros(3)
    assert torch.equal(model(x,x,anchor),anchor)
    raw = model(x,x,anchor,project=False)
    assert torch.all(raw < 0)
    (raw-.1).square().mean().backward()
    assert model.fusion[-1].bias.grad.item() < 0
