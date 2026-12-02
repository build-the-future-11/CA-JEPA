import pytest
import torch

from ca_jepa.shape_neural_baselines import ShapeConvLSTM, ShapeNumericalMLP, ShapeTemporalCNN


@pytest.mark.parametrize("constructor", [ShapeConvLSTM, ShapeTemporalCNN, ShapeNumericalMLP])
def test_neural_shapes_and_nonzero_gradient(constructor):
    torch.manual_seed(11)
    model = constructor()
    prefix = torch.rand(3, 2, 8, 8)
    numeric = torch.rand(3, 5)
    output = model(prefix, numeric)
    assert output.shape == (3, 8, 8)
    assert torch.isfinite(output).all() and (output >= 0).all() and (output <= 1).all()
    output.mean().backward()
    assert sum(float(p.grad.abs().sum()) for p in model.parameters() if p.grad is not None) > 0
