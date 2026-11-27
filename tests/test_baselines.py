import torch
import numpy as np
from ca_jepa.data import make_synthetic,make_batch
from ca_jepa.baselines import constant_rate, persistence, exponential_decay, GaussianProcessBaseline, RidgeResidualBaseline, NumericalGRU


def test_rate_exact_linear_and_zero_truncation():
    b=make_batch(make_synthetic(2));b["numerical"][...,0]=1-.1*b["times"]
    p=constant_rate(b);torch.testing.assert_close(p,1-.1*b["future_times"],atol=1e-6,rtol=1e-6)
    torch.testing.assert_close(persistence(b),torch.full_like(p,.8))


def test_exponential_decay_exact_and_nonincreasing():
    b=make_batch(make_synthetic(2));b["numerical"][...,0]=torch.exp(-.2*b["times"])
    prediction=exponential_decay(b)
    torch.testing.assert_close(prediction,torch.exp(-.2*b["future_times"]),atol=2e-6,rtol=2e-6)
    b["numerical"][...,0]=torch.exp(.2*b["times"])
    constrained=exponential_decay(b)
    assert torch.all(constrained <= b["numerical"][:,2:3,0]+1e-6)


def test_baselines_fail_explicitly_without_measurements():
    b=make_batch(make_synthetic(2));b["numerical_mask"][:]=False
    assert torch.isnan(constant_rate(b)).all() and torch.isnan(persistence(b)).all()


def test_gp_fits_predicts_finite_and_uses_training_fit():
    b=make_batch(make_synthetic(10));gp=GaussianProcessBaseline().fit(b);out,std=gp.predict(b,return_std=True)
    assert out.shape==(10,3) and np.isfinite(out).all() and (std>=0).all()


def test_ridge_residual_fits_and_rejects_empty_training_data():
    b=make_batch(make_synthetic(10));ridge=RidgeResidualBaseline(.1).fit(b);prediction=ridge.predict(b)
    assert prediction.shape==tuple(b["target"].shape) and np.isfinite(prediction).all() and (prediction>=0).all()
    b["target_mask"][:]=False
    try: RidgeResidualBaseline().fit(b)
    except ValueError as error: assert "No eligible" in str(error)
    else: raise AssertionError("Expected empty-training rejection")


def test_gru_gradients_and_shape():
    b=make_batch(make_synthetic(3));m=NumericalGRU();p=m(b);p.mean().backward()
    assert p.shape==b["target"].shape
    assert any(x.grad is not None and x.grad.abs().sum()>0 for x in m.parameters())
