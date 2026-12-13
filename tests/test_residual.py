import copy
import dataclasses
import numpy as np
import pytest
import torch
import torch.nn.functional as F
from ca_jepa.data import make_synthetic,make_batch,corrupt_prefix,split_groups
from ca_jepa.preprocessing import Standardizer
from ca_jepa.model import CAJEPA,ModelConfig,mixture_quantile,ImageEncoder
from ca_jepa.baselines import constant_rate
from ca_jepa.losses import loss_bundle,LossConfig
from ca_jepa.meta import meta_step
from ca_jepa.training import train_run


def fixture():
    data=make_synthetic(n_groups=4,n_frames=11,image_size=16)
    raw=make_batch(data,2.,[5.,8.,10.]);scaler=Standardizer.fit(raw)
    cfg=ModelConfig.compact(metadata_dim=3,context_dim=1,residual_prior=True,stem_stride=2)
    return data,raw,scaler,CAJEPA(cfg)


def test_initial_residual_median_is_causal_rate():
    _,raw,scaler,model=fixture();batch=scaler.transform(raw)
    expected=constant_rate(raw)
    actual=mixture_quantile(model(batch))
    assert torch.allclose(actual,expected,atol=2e-6,rtol=2e-6)
    assert torch.equal(batch['raw_numerical'],raw['numerical'])
    assert not torch.equal(batch['numerical'][...,0],raw['numerical'][...,0])


def test_future_targets_never_enter_prior_or_residual():
    _,raw,scaler,model=fixture();batch=scaler.transform(raw);changed=copy.deepcopy(batch)
    changed['target'][:]=99;changed['future_images'][:]=99
    for name in ('mu','sigma','weights','zero_logit'):
        assert torch.equal(model(batch)[name],model(changed)[name])


def test_numerical_residual_forecast_cannot_read_image_pixels():
    _,raw,scaler,model=fixture();model.config.gate_mode='numerical'
    # Use nonzero heads so this also detects an image leak through the shared
    # hurdle head, rather than merely testing the zero-initialized rate prior.
    for head in (model.zero_head,model.visual_head,model.numerical_head):
        torch.nn.init.normal_(head.weight,std=.1)
    batch=scaler.transform(raw);changed=copy.deepcopy(batch)
    changed['images']=torch.randn_like(changed['images'])*10
    a=model(batch);b=model(changed)
    assert torch.equal(a['zero_logit'],b['zero_logit'])
    assert torch.equal(a['mu'][...,1],b['mu'][...,1])
    assert torch.equal(a['sigma'][...,1],b['sigma'][...,1])
    assert torch.equal(mixture_quantile(a),mixture_quantile(b))


def test_missing_numeric_branch_has_finite_fallback_and_all_missing_fails():
    _,raw,scaler,model=fixture()
    missing=scaler.transform(corrupt_prefix(raw,seed=1,numerical_missing=1.))
    out=model(missing);assert not out['failure'].any();assert torch.isfinite(out['mu']).all()
    absent=scaler.transform(corrupt_prefix(raw,seed=1,numerical_missing=1.,image_missing=1.))
    assert model(absent)['failure'].all()


def test_raw_prefix_is_required_not_reconstructed_from_future():
    _,raw,_,model=fixture()
    with pytest.raises(ValueError,match='unstandardized'):model(raw)


def test_closed_rate_prior_can_learn_a_positive_correction():
    _,raw,scaler,model=fixture();batch=scaler.transform(raw)
    batch['raw_numerical'][...,0]=torch.linspace(1.,.1,batch['times'].shape[1])
    assert (constant_rate({**batch,'numerical':batch['raw_numerical']})==0).all()
    output=model(batch)
    assert (mixture_quantile(output)==0).all()
    model.zero_grad();output['mu'].sum().backward()
    assert model.visual_head.bias.grad[0].abs()>0
    assert model.numerical_head.bias.grad[0].abs()>0


def test_chunking_preserves_outputs_and_parameter_gradients():
    cfg=ModelConfig.compact();one=ImageEncoder(cfg);two=copy.deepcopy(one);two.chunk_size=2
    x=torch.randn(5,1,16,16)
    assert torch.allclose(one(x),two(x),atol=1e-6,rtol=1e-5)
    one(x).square().sum().backward();two(x).square().sum().backward()
    for a,b in zip(one.parameters(),two.parameters()):assert torch.allclose(a.grad,b.grad,atol=2e-5,rtol=1e-4)


def test_high_resolution_stem_actually_processes_256_pixels():
    enc=ImageEncoder(ModelConfig.compact(stem_stride=4));shapes=[]
    handle=enc.body[0].register_forward_hook(lambda m,i,o:shapes.append((i[0].shape[-2:],o.shape[-2:])))
    enc(torch.randn(2,1,256,256));handle.remove()
    assert shapes==[(torch.Size([256,256]),torch.Size([64,64]))]


def test_residual_primary_and_meta_gradients_are_finite():
    data,raw,scaler,model=fixture()
    fit=scaler.transform(make_batch(data[:2],2.,[5.,8.,10.]));meta=scaler.transform(make_batch(data[2:],2.,[5.,8.,10.]))
    loss=LossConfig(point_weight=1.,auxiliary_budget=.1,variance_weight=.05,covariance_weight=.005)
    r=meta_step(model,fit,meta,torch.optim.Adam(model.controller.parameters(),lr=1e-4),loss_config=loss)
    assert not r['skipped'] and np.isfinite(r['meta_gradient_norm'])
    model.zero_grad();loss_bundle(model,fit,config=loss)['objective'].backward()
    assert all(torch.isfinite(p.grad).all() for p in model.online_parameters() if p.grad is not None)


def test_safe_gate_starts_near_numerical_fallback_and_is_bounded():
    data=make_synthetic(n_groups=4,n_frames=11,image_size=16)
    raw=make_batch(data,2.,[5.,8.,10.]);scaler=Standardizer.fit(raw)
    cfg=ModelConfig.compact(metadata_dim=3,context_dim=1,residual_prior=True,
                            safe_residual_gate=True,safe_gate_max=.4,stem_stride=2)
    model=CAJEPA(cfg);batch=scaler.transform(raw);output=model(batch)
    assert (output['correction_gate']>=0).all()
    assert (output['correction_gate']<=.4).all()
    assert output['correction_gate'].max()<.02
    assert torch.allclose(output['safe_point'],output['baseline_point'],atol=2e-6,rtol=2e-6)


def test_safe_gate_uses_numerical_fallback_when_images_are_absent():
    data=make_synthetic(n_groups=4,n_frames=11,image_size=16)
    raw=make_batch(data,2.,[5.,8.,10.]);scaler=Standardizer.fit(raw)
    model=CAJEPA(ModelConfig.compact(metadata_dim=3,context_dim=1,residual_prior=True,
                                     safe_residual_gate=True,stem_stride=2))
    batch=scaler.transform(corrupt_prefix(raw,seed=4,image_missing=1.));output=model(batch)
    assert not output['failure'].any()
    assert torch.equal(output['correction_gate'],torch.zeros_like(output['correction_gate']))
    assert torch.equal(output['weights'][...,0],torch.zeros_like(output['weights'][...,0]))
    assert torch.equal(output['weights'][...,1],torch.ones_like(output['weights'][...,1]))
    assert torch.allclose(mixture_quantile(output),constant_rate(raw),atol=2e-6,rtol=2e-6)


def test_safe_gate_loss_terms_are_finite_and_differentiable():
    data=make_synthetic(n_groups=4,n_frames=11,image_size=16)
    raw=make_batch(data,2.,[5.,8.,10.]);scaler=Standardizer.fit(raw)
    model=CAJEPA(ModelConfig.compact(metadata_dim=3,context_dim=1,residual_prior=True,
                                     safe_residual_gate=True,stem_stride=2))
    cfg=LossConfig(point_weight=1.,do_no_harm_weight=2.,gate_supervision_weight=.25,
                   gate_activation_weight=.01,gate_help_margin=.005)
    bundle=loss_bundle(model,scaler.transform(raw),config=cfg)
    assert all(torch.isfinite(bundle[name]) for name in ('objective','do_no_harm','gate_supervision','gate_activation'))
    bundle['objective'].backward()
    assert any(p.grad is not None and p.grad.abs().sum()>0 for p in model.gate.parameters())


def test_safe_gate_bce_is_fp32_outside_autocast(monkeypatch):
    data=make_synthetic(n_groups=4,n_frames=11,image_size=16)
    raw=make_batch(data,2.,[5.,8.,10.]);scaler=Standardizer.fit(raw)
    model=CAJEPA(ModelConfig.compact(metadata_dim=3,context_dim=1,residual_prior=True,
                                     safe_residual_gate=True,stem_stride=2))
    observed=[];original=F.binary_cross_entropy

    def guarded(values, targets, *args, **kwargs):
        observed.append((values.dtype,targets.dtype,torch.is_autocast_enabled(values.device.type)))
        return original(values,targets,*args,**kwargs)

    monkeypatch.setattr(F,'binary_cross_entropy',guarded)
    with torch.autocast(device_type='cpu',dtype=torch.bfloat16):
        bundle=loss_bundle(model,scaler.transform(raw))
    assert torch.isfinite(bundle['objective'])
    assert observed==[(torch.float32,torch.float32,False)]


def test_evolved_temporal_path_starts_as_safe_model_and_learns_from_change():
    data=make_synthetic(n_groups=4,n_frames=11,image_size=16)
    raw=make_batch(data,2.,[5.,8.,10.]);scaler=Standardizer.fit(raw);batch=scaler.transform(raw)
    base_cfg=ModelConfig.compact(metadata_dim=3,context_dim=1,residual_prior=True,
                                 safe_residual_gate=True,stem_stride=2)
    torch.manual_seed(731);base=CAJEPA(base_cfg)
    torch.manual_seed(731);evolved=CAJEPA(dataclasses.replace(base_cfg,temporal_delta_fusion=True))
    base_output=base(batch);evolved_output=evolved(batch)
    assert torch.equal(base_output['mu'],evolved_output['mu'])
    assert torch.equal(base_output['weights'],evolved_output['weights'])
    assert 0 < evolved_output['temporal_delta_gate'] < base_cfg.temporal_delta_max
    cfg=LossConfig(point_weight=1.,do_no_harm_weight=1.,gate_supervision_weight=.25)
    loss_bundle(evolved,batch,config=cfg)['objective'].backward()
    assert evolved.delta_projection.weight.grad is not None
    assert torch.isfinite(evolved.delta_projection.weight.grad).all()
    assert evolved.delta_projection.weight.grad.abs().sum()>0


def test_selection_requires_post_warmup_updates(tmp_path):
    data=make_synthetic(n_groups=20,n_frames=6,image_size=8)
    cfg={'evidence_type':'synthetic_engineering','capacity':'compact','cutoff':2.,'future_times':[6.,10.],
         'epochs':4,'steps_per_epoch':1,'warmup_epochs':1,'selection_start_epoch':2,'batch_size':2,
         'auxiliary_scale_floor':.01,'auxiliary_ramp_epochs':2,'patience':0,'model':{'stem_stride':2},
         'loss':{'auxiliary_budget':.1,'variance_weight':.05,'covariance_weight':.005,'point_weight':1.}}
    receipt=train_run(data,split_groups(data),cfg,'residual_ca_jepa',11,tmp_path/'run')
    assert receipt['selected_epoch']>=2
    assert min(receipt['auxiliary_scales'])>=.009999


def test_role_matched_control_sees_identical_fit_minibatches(tmp_path,monkeypatch):
    import ca_jepa.training as training
    data=make_synthetic(n_groups=20,n_frames=6,image_size=8);splits=split_groups(data)
    cfg={'evidence_type':'synthetic_engineering','capacity':'compact','cutoff':2.,'future_times':[6.,10.],
         'epochs':3,'steps_per_epoch':2,'warmup_epochs':1,'batch_size':2,'patience':0}
    observed=[];original=training.loss_bundle
    def record(model,batch,**kwargs):
        observed.append(tuple(batch['group_ids']))
        return original(model,batch,**kwargs)
    monkeypatch.setattr(training,'loss_bundle',record)
    training.train_run(data,splits,cfg,'ca_jepa',11,tmp_path/'ca');adaptive=list(observed);observed.clear()
    training.train_run(data,splits,cfg,'fixed_role_matched',11,tmp_path/'fixed')
    assert len(adaptive)==6 and observed==adaptive
