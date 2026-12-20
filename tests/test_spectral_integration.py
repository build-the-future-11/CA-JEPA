import copy
import dataclasses
import numpy as np
import pytest
import torch

from ca_jepa.model import CAJEPA,ModelConfig
from ca_jepa.spectral import FourierBands,ChannelFrequencyComposer
from ca_jepa.data import make_synthetic,make_batch
from ca_jepa.preprocessing import Standardizer
from ca_jepa.losses import LossConfig,loss_bundle
from ca_jepa.meta import meta_step


@pytest.mark.parametrize('kind',['composition_control','fourier_fixed','fourier_learned','spatial_filter'])
@pytest.mark.parametrize('seed',[11,23])
def test_same_shared_initialization_and_initial_encoder_mapping(kind,seed):
    cfg=ModelConfig.compact(residual_prior=True,encoder_chunk_size=2)
    torch.manual_seed(seed);raw=CAJEPA(cfg);state=torch.random.get_rng_state()
    torch.manual_seed(seed);new=CAJEPA(dataclasses.replace(cfg,image_encoder_type=kind))
    assert torch.equal(state,torch.random.get_rng_state())
    old=dict(raw.named_parameters())
    for name,p in new.named_parameters():
        if not name.startswith(('encoder.','target_encoder.')):
            assert torch.equal(p,old[name]),name
    x=torch.randn(3,1,32,32)
    torch.testing.assert_close(new.encoder(x),raw.encoder(x),atol=3e-6,rtol=3e-5)


@pytest.mark.parametrize('kind',['composition_control','fourier_fixed','fourier_learned','spatial_filter'])
def test_integrated_backward_meta_ema_and_future_invariance(kind):
    torch.manual_seed(11)
    data=make_synthetic(n_groups=4,n_frames=6,image_size=16)
    scaler=Standardizer.fit(make_batch(data,2.,[6.,10.]))
    fit=scaler.transform(make_batch(data[:2],2.,[6.,10.]))
    meta=scaler.transform(make_batch(data[2:],2.,[6.,10.]))
    cfg=ModelConfig.compact(metadata_dim=3,context_dim=1,residual_prior=True,
                           image_encoder_type=kind,fourier_padding=2,encoder_chunk_size=2)
    model=CAJEPA(cfg)
    # Exercise the learned paths away from their initial zero projection and
    # uniform-gain point, where filter derivatives cancel by construction.
    with torch.no_grad():
        model.encoder.feature_projection.weight.normal_(std=.02)
        model.encoder.composer.gain.weight.normal_(std=.03)
    changed=copy.deepcopy(fit);changed['target'].fill_(999);changed['future_images'].fill_(999)
    a=model(fit);b=model(changed)
    for key in ('mu','sigma','zero_logit','weights'):
        assert torch.equal(a[key],b[key])
    loss=LossConfig(point_weight=1.,outer_mae_weight=0.,auxiliary_budget=.1,
                    variance_weight=.05,covariance_weight=.005,branch_weight=.1)
    receipt=meta_step(model,fit,meta,torch.optim.Adam(model.controller.parameters(),lr=1e-3),loss_config=loss)
    assert np.isfinite(receipt['meta_gradient_norm']) and not receipt['skipped']
    model.zero_grad();loss_bundle(model,fit,config=loss)['objective'].backward()
    assert all(p.grad is None or torch.isfinite(p.grad).all() for p in model.parameters())
    assert model.encoder.composer.gain.weight.grad.abs().max()>0
    if kind=='fourier_learned':
        grad=model.encoder.composer.bands.raw_intervals.grad
        assert grad is not None and grad.abs().max()>0
    assert all(p.grad is None for p in model.target_encoder.parameters())
    before={n:p.detach().clone() for n,p in model.target_encoder.named_parameters()}
    model.update_target(.5)
    for name,p in model.encoder.named_parameters():
        target=dict(model.target_encoder.named_parameters())[name]
        torch.testing.assert_close(target,.5*before[name]+.5*p)


def test_chunking_and_capacity_control():
    cfg=ModelConfig.compact(image_encoder_type='fourier_learned',fourier_padding=2)
    a=CAJEPA(cfg).encoder;b=copy.deepcopy(a);b.chunk_size=2
    x=torch.randn(3,1,32,32)
    torch.testing.assert_close(a(x),b(x),atol=2e-6,rtol=2e-5)
    a(x).square().sum().backward();b(x).square().sum().backward()
    for p,q in zip(a.parameters(),b.parameters()):
        if p.grad is not None:torch.testing.assert_close(p.grad,q.grad,atol=3e-5,rtol=2e-4)
    controls=[CAJEPA(dataclasses.replace(cfg,image_encoder_type=k)) for k in
              ('composition_control','fourier_fixed','fourier_learned','spatial_filter')]
    assert len({sum(p.numel() for p in m.parameters()) for m in controls})==1


def test_full_resolution_multichannel_reconstruction():
    model=ChannelFrequencyComposer(('measured_A','measured_B'),token_pool=4)
    x=torch.randn(1,2,256,256)
    result=model(x)
    torch.testing.assert_close(result['reconstruction'],x,atol=2e-6,rtol=2e-6)
    torch.testing.assert_close(result['composed_channels'],x,atol=2e-6,rtol=2e-6)
    mask=torch.tensor([[True,False]]);changed=x.clone();changed[:,1]=float('nan')
    torch.testing.assert_close(model(x,mask)['embedding'],model(changed,mask)['embedding'],atol=0,rtol=0)


def test_learned_partition_still_sums_to_input_and_cutoffs_ordered():
    bank=FourierBands(padding=2).double()
    with torch.no_grad():bank.raw_intervals.add_(torch.tensor([.7,-.3,.5]))
    x=torch.randn(2,2,17,23,dtype=torch.float64)
    torch.testing.assert_close(bank(x).sum(1),x,atol=2e-12,rtol=2e-12)
    cuts=bank.cutoffs();assert 0<cuts[0]<cuts[1]<2**-.5
