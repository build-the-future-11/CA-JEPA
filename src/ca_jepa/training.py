"""Audited training/evaluation harness with immutable role manifests and receipts."""
from __future__ import annotations

import dataclasses
import hashlib
import json
from pathlib import Path
import random
import time
from typing import Any

import numpy as np
import torch
from torch import nn

from .data import make_batch, select_groups, corrupt_prefix
from .distributions import HurdleLogNormalMixture
from .losses import LossConfig, loss_bundle, freeze_auxiliary_scales, primary_components, hierarchical_mean
from .meta import meta_step
from .model import CAJEPA, ModelConfig, ResidualBlock, bounded_simplex
from .preprocessing import Standardizer
from .vision_baselines import ConvLSTMForecaster


METHODS: dict[str, dict[str, Any]] = {
    "ca_jepa": {"mode":"context"},
    "fixed_jepa": {"mode":"fixed"},
    "fixed_role_matched": {"mode":"fixed", "role_matched":True},
    "global_jepa": {"mode":"global"},
    "fixed_fusion": {"mode":"context", "gate_mode":"fixed"},
    "visual_only": {"mode":"fixed", "gate_mode":"visual"},
    "numerical_gru": {"mode":"fixed", "gate_mode":"numerical", "supervised":True},
    "cnn_gru": {"mode":"fixed", "gate_mode":"visual", "supervised":True},
    "same_frame": {"mode":"fixed", "enabled_aux":(False,True,False)},
    "latent_persistence": {"mode":"fixed", "gate_mode":"visual", "supervised":True, "latent_persistence":True},
    "no_count": {"mode":"context", "enabled_aux":(True,True,False)},
    "no_invariance": {"mode":"context", "enabled_aux":(True,False,True)},
    "no_descriptor": {"mode":"context", "metadata":"zero"},
    "shuffled_descriptor": {"mode":"context", "metadata":"shuffle"},
    "gradnorm": {"mode":"fixed", "balancer":"gradnorm"},
    "uncertainty": {"mode":"fixed", "balancer":"uncertainty"},
    "convlstm": {"mode":"fixed", "supervised":True},
    "residual_ca_jepa": {"mode":"context", "residual_prior":True},
    "residual_fixed_jepa": {"mode":"fixed", "residual_prior":True},
    "residual_fixed_role_matched": {"mode":"fixed", "role_matched":True, "residual_prior":True},
    "residual_numerical": {"mode":"fixed", "gate_mode":"numerical", "supervised":True, "residual_prior":True},
    "composition_control_ca": {"mode":"context", "residual_prior":True, "image_encoder_type":"composition_control"},
    "fourier_fixed_ca": {"mode":"context", "residual_prior":True, "image_encoder_type":"fourier_fixed"},
    "fourier_learned_ca": {"mode":"context", "residual_prior":True, "image_encoder_type":"fourier_learned"},
    "spatial_filter_ca": {"mode":"context", "residual_prior":True, "image_encoder_type":"spatial_filter"},
    "safe_residual_ca_jepa": {"mode":"context", "residual_prior":True, "safe_residual_gate":True},
    "evolved_safe_ca_jepa": {"mode":"context", "residual_prior":True, "safe_residual_gate":True,
                              "temporal_delta_fusion":True},
    "bounded_temporal_ca_jepa": {"mode":"context", "residual_prior":True, "safe_residual_gate":True,
                                  "temporal_delta_fusion":True, "exact_safe_median":True,
                                  "learned_numerical_anchor":True, "temporal_rate_normalization":True},
    "bounded_static_ca_jepa": {"mode":"context", "residual_prior":True, "safe_residual_gate":True,
                                "exact_safe_median":True, "learned_numerical_anchor":True},
    "bounded_numerical": {"mode":"fixed", "role_matched":True, "gate_mode":"numerical", "supervised":True,
                          "residual_prior":True, "safe_residual_gate":True,
                          "exact_safe_median":True, "learned_numerical_anchor":True},
}


def seed_all(seed, cpu_threads=1):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    if torch.get_num_threads()!=cpu_threads:torch.set_num_threads(cpu_threads)
    torch.use_deterministic_algorithms(True)


def shuffle_metadata_rows(metadata, seed):
    """Preserve the seeded row permutation without consuming model-init RNG.

    The former global randperm immediately followed seed_all(seed), so a private
    CPU generator with that same seed preserves the exact historical row order.
    It leaves the global RNG in the same state as non-shuffled model families.
    """
    generator=torch.Generator(device="cpu").manual_seed(seed)
    indices=torch.randperm(len(metadata),generator=generator,device="cpu")
    return metadata[indices.to(metadata.device)]


def json_write(path, value):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,allow_nan=False)+"\n")


def subset_batch(batch, indices):
    n=len(batch["group_ids"])
    return {key:(value[indices] if torch.is_tensor(value) and value.ndim and value.shape[0]==n
                 else [value[i] for i in indices] if isinstance(value,list) and len(value)==n
                 else value) for key,value in batch.items()}


def move_batch(batch, device):
    """Move tensor leaves without changing identifiers or metadata containers."""
    device=torch.device(device)
    return {key:(value.to(device,non_blocking=device.type=="cuda")
                 if torch.is_tensor(value) else value) for key,value in batch.items()}


def resolve_device(requested="cpu"):
    requested=str(requested).lower()
    if requested=="auto":
        requested="cuda" if torch.cuda.is_available() else (
            "mps" if hasattr(torch.backends,"mps") and torch.backends.mps.is_available() else "cpu")
    if requested=="cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but no CUDA device is available")
    if requested=="mps" and not (hasattr(torch.backends,"mps") and torch.backends.mps.is_available()):
        raise RuntimeError("MPS was requested but no MPS device is available")
    if requested not in {"cpu","cuda","mps"}:raise ValueError(f"Unsupported device: {requested}")
    return torch.device(requested)


def configure_encoder_trainability(model, policy, blocks_per_stage):
    """Apply one declared P3 transfer policy without relying on name prefixes."""
    if policy not in {"all", "frozen", "last_two_stages"}:
        raise ValueError(f"Unknown encoder trainability policy: {policy}")
    model.encoder.requires_grad_(policy == "all")
    if policy != "last_two_stages":
        return
    body = getattr(model.encoder, "body", None)
    if body is None:
        raise ValueError("Last-two-stage transfer requires the raw P1 ImageEncoder")
    blocks = [module for module in body if isinstance(module, ResidualBlock)]
    expected = blocks_per_stage * len(model.config.widths)
    if len(blocks) != expected or len(blocks) < blocks_per_stage * 2:
        raise ValueError("ImageEncoder stage layout does not match the frozen P1 registry")
    for block in blocks[-2 * blocks_per_stage:]:
        block.requires_grad_(True)
    projections = [module for module in body if isinstance(module, nn.Linear)]
    if len(projections) != 1:
        raise ValueError("ImageEncoder must expose exactly one final latent projection")
    projections[0].requires_grad_(True)


def group_indices(batch, groups):
    groups=set(groups)
    return [i for i,g in enumerate(batch["group_ids"]) if g in groups]


def sample_groups(batch, groups, batch_size, rng):
    """Choose groups uniformly, then include their fields to retain the hierarchy."""
    chosen=rng.choice(list(groups),size=min(batch_size,len(groups)),replace=False)
    return group_indices(batch,chosen)


def model_distribution(output, config):
    def conv(x):
        return x.detach().cpu().numpy()
    failure=conv(output["failure"]).astype(bool)
    # Distribution arrays use valid cases only; full predictions retain failure rows.
    valid=~failure
    p0=conv(output["zero_logit"].sigmoid())[valid] if config.hurdle else 0.
    return HurdleLogNormalMixture(conv(output["mu"])[valid],conv(output["sigma"])[valid],
                                 conv(output["weights"])[valid],p0,config.outcome_scale),failure


@torch.no_grad()
def evaluate(model,batch):
    model.eval()
    device=next(model.parameters()).device
    if device.type=="cuda":torch.cuda.synchronize(device)
    start=time.perf_counter(); output=model(batch)
    if device.type=="cuda":torch.cuda.synchronize(device)
    elapsed=time.perf_counter()-start
    distribution,failure=model_distribution(output,model.config)
    valid_indices=np.flatnonzero(~failure)
    median=distribution.quantile(.5); low=distribution.quantile(.05); high=distribution.quantile(.95)
    truth=batch["target"].cpu().numpy(); masks=batch["target_mask"].cpu().numpy()
    nll=distribution.nll(truth[~failure]); p0=np.broadcast_to(distribution.p0,median.shape)
    rows=[]
    index={int(v):i for i,v in enumerate(valid_indices)}
    for i,g in enumerate(batch["group_ids"]):
        for h in range(truth.shape[1]):
            row={"group":g,"specimen":batch["specimen_ids"][i],"field":batch["field_ids"][i],
                 "cutoff":float(batch["cutoff"][i]),"target_time":float(batch["future_times"][i,h]),
                 "eligible":bool(masks[i,h]),"failure":bool(failure[i]),
                 "target":float(truth[i,h]) if masks[i,h] else None}
            if not failure[i]:
                j=index[i]
                row.update(prediction=float(median[j,h]),low=float(low[j,h]),high=float(high[j,h]),
                           nll=float(nll[j,h]) if masks[i,h] else None,zero_probability=float(p0[j,h]),
                           disagreement=float(output["disagreement"][i,h]))
                if getattr(model.config,"safe_residual_gate",False):
                    row.update(correction_gate=float(output["correction_gate"][i,h]),
                               support_score=float(output["support_score"][i,h]),
                               baseline_prediction=float(output["baseline_point"][i,h]),
                               proposed_correction=float(output["proposed_correction"][i,h]),
                               applied_correction=float(output["safe_point"][i,h]-output["baseline_point"][i,h]))
            rows.append(row)
    diagnostics={"inference_seconds":elapsed,"groups":len(set(batch["group_ids"])),
                 "failure_count":int(failure.sum()),"eligible_labels":int(masks.sum())}
    if getattr(model.config,"safe_residual_gate",False):
        diagnostics.update(mean_correction_gate=float(output["correction_gate"].mean()),
                           max_correction_gate=float(output["correction_gate"].max()),
                           mean_support_score=float(output["support_score"].mean()),
                           mean_absolute_applied_correction=float((output["safe_point"]-output["baseline_point"]).abs().mean()))
    if "embeddings" in output:
        z=output["embeddings"][:,-1].detach().double().cpu().numpy()
        centered=z-z.mean(0); singular=np.linalg.svd(centered,compute_uv=False)
        mass=singular**2
        if mass.sum()>0:
            p=mass[mass>0]/mass.sum(); rank=float(np.exp(-(p*np.log(p)).sum()))
        else: rank=0.
        diagnostics.update(effective_rank=rank,rank_ceiling=min(z.shape[1],len(z)-1),
                           median_coordinate_std=float(np.median(z.std(0))))
    return rows,diagnostics,output


def summarize_rows(rows):
    eligible=[r for r in rows if r["eligible"]]
    good=[r for r in eligible if not r["failure"]]
    def grouped(metric):
        groups: dict[tuple[str, str, str], list[float]] = {}
        for r in good:
            key=(r["group"],r["specimen"],r["field"])
            groups.setdefault(key,[]).append(metric(r))
        specimens: dict[tuple[str, str], list[float]] = {}
        for (g,s,f),vals in groups.items(): specimens.setdefault((g,s),[]).append(float(np.mean(vals)))
        experiments: dict[str, list[float]] = {}
        for (g,s),vals in specimens.items(): experiments.setdefault(g,[]).append(float(np.mean(vals)))
        return {g:float(np.mean(vals)) for g,vals in experiments.items()}
    metrics={"mae":grouped(lambda r:abs(r["target"]-r["prediction"])),
             "mse":grouped(lambda r:(r["target"]-r["prediction"])**2),
             "nll":grouped(lambda r:r["nll"]),
             "coverage90":grouped(lambda r:float(r["low"]<=r["target"]<=r["high"])),
             "interval_width":grouped(lambda r:r["high"]-r["low"]),
             "zero_brier":grouped(lambda r:(r["zero_probability"]-float(r["target"]==0))**2)}
    result={key:float(np.mean(list(value.values()))) if value else None for key,value in metrics.items()}
    mse=result.pop("mse")
    result["rmse"]=float(np.sqrt(mse)) if mse is not None else None
    result.update(eligible_labels=len(eligible),scored_labels=len(good),failed_labels=len(eligible)-len(good),
                  groups=len({r["group"] for r in eligible}),group_mae=metrics["mae"],
                  all_case_complete=len(eligible)==len(good))
    # No finite error summary masquerades as an all-case metric if forecasts fail.
    result["all_case_mae"]=result["mae"] if result["all_case_complete"] else None
    return result


class AuxiliaryBalancer:
    """Protected, fixed-budget GradNorm/uncertainty adaptations, explicitly variants.

    These keep the paper's primary anchors and simplex constraints, so they are
    budgeted adaptations of the original algorithms, not exact reproductions.
    """
    def __init__(self,mode,lr=1e-3,device="cpu"):
        self.mode=mode; self.logits=nn.Parameter(torch.zeros(3,device=device))
        self.optimizer=torch.optim.Adam([self.logits],lr=lr); self.initial=None

    def weights(self,eligible):
        return bounded_simplex(self.logits[None].expand(len(eligible),-1),eligible,.05)

    def step(self,model,bundle):
        eligible=bundle["eligible"]; active=eligible.any(0)
        if active.sum()<2:return 0.
        losses=(bundle["normalized_auxiliaries"]*eligible).sum(0)/eligible.sum(0).clamp_min(1)
        if self.initial is None:self.initial=losses.detach().clamp_min(1e-6)
        weights=self.weights(active[None])[0]
        if self.mode=="uncertainty":
            objective=(weights[active]*losses.detach()[active]-.1*weights[active].log()).sum()
        else:
            shared=list(model.encoder.parameters())
            norms=[]
            for j in range(3):
                grads=torch.autograd.grad(losses[j],shared,retain_graph=True,allow_unused=True)
                norm=torch.sqrt(sum((g.detach().square().sum() for g in grads if g is not None),start=losses.new_tensor(0)))
                norms.append(norm)
            g=torch.stack(norms)*weights
            rates=(losses.detach()/self.initial).clamp_min(1e-6)
            relative=rates[active]/rates[active].mean()
            desired=g[active].detach().mean()*relative**1.5
            objective=(g[active]-desired).abs().sum()
        self.optimizer.zero_grad(); objective.backward();self.optimizer.step()
        return float(objective.detach())


def train_run(trajectories,splits,configuration,method,seed,output_dir):
    """One independent seed. Checkpoint selection never reads test/calibration labels."""
    if method not in METHODS:raise ValueError(f"Unknown method {method}")
    output_dir=Path(output_dir)
    if (output_dir/"receipt.json").exists():raise FileExistsError("Run receipt exists; use a new run directory")
    output_dir.mkdir(parents=True,exist_ok=True)
    seed_all(seed,configuration.get("cpu_threads",1)); spec=METHODS[method]; started=time.perf_counter()
    device=resolve_device(configuration.get("device","cpu"))
    precision=configuration.get("precision","fp32").lower()
    if precision not in {"fp32","bf16"}:raise ValueError("Precision must be fp32 or bf16")
    if precision=="bf16" and device.type not in {"cpu","cuda"}:
        raise ValueError("BF16 autocast is qualified only on CPU or CUDA")
    autocast_enabled=precision=="bf16"
    if device.type=="cuda":torch.cuda.reset_peak_memory_stats(device)
    cutoff=configuration.get("cutoff",2.); future=configuration.get("future_times",[5.,8.,10.])
    development=splits["fit"]+splits["meta"]
    raw=make_batch(select_groups(trajectories,development),cutoff,future)
    scaler=Standardizer.fit(raw)
    full=scaler.transform(raw)
    selection=scaler.transform(make_batch(select_groups(trajectories,splits["select"]),cutoff,future))
    if spec.get("metadata")=="zero":
        full["metadata"].zero_();selection["metadata"].zero_()
    if spec.get("metadata")=="shuffle":
        full["metadata"]=shuffle_metadata_rows(full["metadata"],seed)
    base: dict[str, Any] = dict(image_channels=full["images"].shape[2],numerical_dim=full["numerical"].shape[-1],metadata_dim=full["metadata"].shape[-1],
              context_dim=full["context"].shape[-1],hurdle=configuration.get("hurdle",True),
              gate_mode=spec.get("gate_mode","learned"))
    base.update(configuration.get("model",{}))
    if spec.get("residual_prior"):base["residual_prior"]=True
    if spec.get("safe_residual_gate"):base["safe_residual_gate"]=True
    if spec.get("temporal_delta_fusion"):base["temporal_delta_fusion"]=True
    for flag in ("exact_safe_median", "learned_numerical_anchor", "temporal_rate_normalization"):
        if spec.get(flag):base[flag]=True
    if spec.get("image_encoder_type"):base["image_encoder_type"]=spec["image_encoder_type"]
    if spec.get("latent_persistence"):base["latent_persistence"]=True
    cfg=ModelConfig.compact(**base) if configuration.get("capacity","compact")=="compact" else ModelConfig(**base)
    model: Any
    if method=="convlstm":
        model=ConvLSTMForecaster(cfg.metadata_dim,hurdle=cfg.hurdle);model.config=cfg
        parameters=list(model.parameters())
    else:
        model=CAJEPA(cfg);parameters=model.online_parameters()
    initialization=None
    if configuration.get("encoder_checkpoint"):
        if method=="convlstm":raise ValueError("Encoder transfer requires the declared CA-JEPA image encoder")
        if configuration.get("warm_start_suite"):raise ValueError("Choose one initialization source")
        path=Path(configuration["encoder_checkpoint"])
        checkpoint_digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if checkpoint_digest!=configuration.get("encoder_checkpoint_sha256"):
            raise ValueError("Pretrained encoder hash must be frozen in the configuration")
        pretrained=torch.load(path,map_location="cpu",weights_only=True)
        if pretrained["data_sha256"]!=configuration.get("pretraining_data_sha256"):
            raise ValueError("Pretraining data hash must match the frozen configuration")
        model.encoder.load_state_dict(pretrained["encoder_state"])
        model.target_encoder.load_state_dict(pretrained["encoder_state"])
        legacy_policy = "frozen" if configuration.get("freeze_encoder",False) else "all"
        policy = configuration.get("encoder_trainable_policy",legacy_policy)
        if configuration.get("freeze_encoder",False) and policy != "frozen":
            raise ValueError("freeze_encoder conflicts with encoder_trainable_policy")
        configure_encoder_trainability(model,policy,cfg.blocks_per_stage)
        parameters=model.online_parameters()
        initialization={"encoder_path":str(path),"sha256":checkpoint_digest,
                        "encoder_trainable_policy":policy,
                        "frozen_encoder":policy=="frozen",
                        "pretraining_data_sha256":pretrained["data_sha256"]}
    if configuration.get("warm_start_suite"):
        checkpoint_path=Path(configuration["warm_start_suite"])/method/f"seed_{seed}"/"checkpoint.pt"
        initial=torch.load(checkpoint_path,map_location="cpu",weights_only=True)
        model.load_state_dict(initial["model_state"])
        initialization={"path":str(checkpoint_path),"sha256":hashlib.sha256(checkpoint_path.read_bytes()).hexdigest(),"selected_epoch":initial["best_epoch"]}
    model=model.to(device)
    full=move_batch(full,device);selection=move_batch(selection,device)
    parameters=list(model.parameters()) if method=="convlstm" else model.online_parameters()
    optimizer=torch.optim.AdamW(parameters,lr=configuration.get("learning_rate",3e-4),weight_decay=1e-4)
    controller_optimizer=None if method=="convlstm" else torch.optim.Adam(model.controller.parameters(),lr=configuration.get("controller_lr",1e-4))
    loss_cfg=LossConfig(**configuration.get("loss",{}))
    enabled=spec.get("enabled_aux",(True,True,True))
    if spec.get("supervised"):
        enabled=(False,False,False)
        loss_cfg.variance_weight=0.;loss_cfg.covariance_weight=0.;loss_cfg.auxiliary_budget=0.
    balancer=AuxiliaryBalancer(spec["balancer"],device=device) if "balancer" in spec else None
    epochs=configuration.get("epochs",30);warmup=configuration.get("warmup_epochs",5)
    steps=configuration.get("steps_per_epoch",2);batch_size=configuration.get("batch_size",16)
    history=[];warmup_records=[];best=float("inf");best_epoch=-1;best_state=None
    rng=np.random.default_rng(seed)
    meta_rng=np.random.default_rng(seed+982451653)
    base_loss_cfg=dataclasses.replace(loss_cfg)
    selection_start=configuration.get("selection_start_epoch",0)
    if not 0<=selection_start<epochs:raise ValueError("Selection start must precede the epoch budget")
    for epoch in range(epochs):
        epoch_start=time.perf_counter();model.train()
        ramp=configuration.get("auxiliary_ramp_epochs",0)
        fraction=min(1.,(epoch-warmup+1)/ramp) if ramp and epoch>=warmup else 1.
        loss_cfg=dataclasses.replace(base_loss_cfg,auxiliary_budget=base_loss_cfg.auxiliary_budget*fraction)
        # Frozen deterministic cross-fitting schedule swaps original role blocks.
        if epoch%2: fit_groups,meta_groups=splits["meta"],splits["fit"]
        else:fit_groups,meta_groups=splits["fit"],splits["meta"]
        if spec["mode"]=="fixed" and not spec.get("role_matched"):
            fit_groups=development
        logs=[]
        for step in range(steps):
            fit_index=sample_groups(full,fit_groups,batch_size,rng)
            fit=subset_batch(full,fit_index);meta_log={}
            with torch.autocast(device_type=device.type,dtype=torch.bfloat16,enabled=autocast_enabled):
                if epoch>=warmup and spec["mode"] in {"context","global"}:
                    meta_index=sample_groups(full,meta_groups,batch_size,meta_rng)
                    meta_log=meta_step(model,fit,subset_batch(full,meta_index),controller_optimizer,
                                       inner_lr=configuration.get("learning_rate",3e-4),loss_config=loss_cfg,
                                       weight_mode=spec["mode"],enabled_aux=enabled)
                optimizer.zero_grad(set_to_none=True)
                bundle: dict[str, Any]
                if method=="convlstm":
                    output=model(fit);primary,branch,valid,_,_=primary_components(model,fit,output)
                    objective=hierarchical_mean(primary+.25*branch,valid,fit)
                    bundle={"objective":objective,"primary":hierarchical_mean(primary,valid,fit)}
                else:
                    fixed_override=configuration.get("fixed_auxiliary_weights") if spec["mode"]=="fixed" and epoch>=warmup else None
                    bundle=loss_bundle(model,fit,config=loss_cfg,weight_mode="fixed" if epoch<warmup else spec["mode"],enabled_aux=enabled,aux_override=fixed_override)
                    if balancer is not None and epoch>=warmup:
                        balancer.step(model,bundle)
                        optimizer.zero_grad(set_to_none=True)
                        bundle=loss_bundle(model,fit,config=loss_cfg,weight_mode="fixed",enabled_aux=enabled,
                                           aux_override=balancer.weights(bundle["eligible"]).detach())
                    if epoch<warmup:
                        warmup_records.append({**{k:bundle[k].detach().clone() for k in ("auxiliaries","eligible")},"hierarchy":bundle["hierarchy"]})
            if not torch.isfinite(bundle["objective"]):raise FloatingPointError(f"Nonfinite training objective at epoch {epoch}")
            bundle["objective"].backward();grad=torch.nn.utils.clip_grad_norm_(parameters,1.,error_if_nonfinite=True)
            optimizer.step()
            if method!="convlstm":model.update_target(.99+.009*epoch/max(1,epochs-1))
            log={"objective":float(bundle["objective"].detach()),"primary":float(bundle["primary"].detach()),"gradient_norm":float(grad),**meta_log}
            if "weights" in bundle:
                log.update(weights=bundle["weights"].detach().mean(0).tolist(),
                           raw_auxiliaries=bundle["auxiliaries"].detach().mean(0).tolist(),
                           normalized_auxiliaries=bundle["normalized_auxiliaries"].detach().mean(0).tolist(),
                           representation_batch=bundle["representation_batch"])
            if getattr(model.config,"safe_residual_gate",False):
                log.update(do_no_harm=float(bundle["do_no_harm"].detach()),
                           gate_supervision=float(bundle["gate_supervision"].detach()),
                           gate_activation=float(bundle["gate_activation"].detach()),
                           mean_correction_gate=float(bundle["output"]["correction_gate"].detach().mean()),
                           mean_support_score=float(bundle["output"]["support_score"].detach().mean()))
            logs.append(log)
        if epoch==warmup-1 and method!="convlstm":freeze_auxiliary_scales(model,warmup_records,configuration.get("auxiliary_scale_floor",1e-6));warmup_records=[]
        with torch.autocast(device_type=device.type,dtype=torch.bfloat16,enabled=autocast_enabled):
            selection_rows,diagnostic,_=evaluate(model,selection)
        score=summarize_rows(selection_rows)["all_case_mae"]
        if score is None:raise RuntimeError("Selection forecast failure")
        history.append({"epoch":epoch,"selection_mae":score,"elapsed_seconds":time.perf_counter()-epoch_start,
                        "steps":logs,"selection_diagnostics":diagnostic})
        json_write(output_dir/"training_progress.json",{"epoch":epoch,"selection_mae":score,
                   "seconds":time.perf_counter()-started,"test_outcomes_used_for_selection":False})
        if epoch>=selection_start and score<best:
            best=score;best_epoch=epoch;best_state={k:v.detach().clone() for k,v in model.state_dict().items()}
        if best_state is not None and configuration.get("patience",15)>0 and epoch-best_epoch>=configuration.get("patience",15):break
    if best_state is None:
        raise RuntimeError("No finite selection checkpoint was produced")
    model.load_state_dict(best_state)
    checkpoint=output_dir/"checkpoint.pt"
    torch.save({"model_state":best_state,"model_config":dataclasses.asdict(cfg),"method":method,
                "preprocessing":scaler.to_dict(),"seed":seed,"best_epoch":best_epoch},checkpoint)
    evaluations={};prediction_files={}
    for role in configuration.get("evaluation_roles",("select","calibration","test")):
        if role not in {"select","calibration","test"}:raise ValueError("Unknown evaluation role")
        raw_role=make_batch(select_groups(trajectories,splits[role]),cutoff,future)
        conditions: dict[str, dict[str, Any]] = {"clean":{}}
        if role=="test":conditions.update(image_missing={"image_missing":.5},image_absent={"image_missing":1.},
                                         numerical_delayed={"numerical_missing":.5},blur={"blur":True},
                                         both_absent={"image_missing":1.,"numerical_missing":1.})
        if role=="test" and configuration.get("image_interventions", False):
            conditions.update(image_shuffled={}, temporal_static={})
        for condition,corruption in conditions.items():
            batch=move_batch(scaler.transform(corrupt_prefix(raw_role,seed=90210,**corruption)),device)
            if condition=="image_shuffled":
                groups=sorted(set(batch["group_ids"]))
                if len(groups)<2:raise ValueError("Image shuffle requires two held-out groups")
                donors={group:next(i for i,g in enumerate(batch["group_ids"]) if g==groups[(j+1)%len(groups)])
                        for j,group in enumerate(groups)}
                indices=[donors[g] for g in batch["group_ids"]]
                batch["images"]=batch["images"][indices].clone()
                # Retain recipient missingness and all numerical observations.
                batch["images"]*=batch["image_mask"][...,None,None,None]
            if condition=="temporal_static":
                for i in range(len(batch["images"])):
                    observed=torch.where(batch["image_mask"][i])[0]
                    if len(observed):batch["images"][i,observed]=batch["images"][i,observed[0]].clone()
            if spec.get("metadata")=="zero":batch["metadata"].zero_()
            with torch.autocast(device_type=device.type,dtype=torch.bfloat16,enabled=autocast_enabled):
                rows,diagnostics,raw_output=evaluate(model,batch)
            key=f"{role}_{condition}"
            json_write(output_dir/f"predictions_{key}.json",rows)
            retained_names=["mu","sigma","weights","zero_logit","failure"]
            if getattr(model.config,"safe_residual_gate",False):
                retained_names += ["correction_gate","support_score","baseline_point","proposed_correction","safe_point"]
            np.savez_compressed(output_dir/f"distribution_{key}.npz",**{
                name:raw_output[name].detach().cpu().numpy() for name in retained_names})
            evaluations[key]={**summarize_rows(rows),"diagnostics":diagnostics}
            prediction_files[key]=f"predictions_{key}.json"
    if device.type=="cuda":torch.cuda.synchronize(device)
    receipt={"status":"completed","evidence_type":configuration["evidence_type"],"method":method,"seed":seed,
             "configuration":configuration,"model_config":dataclasses.asdict(cfg),"loss_config":dataclasses.asdict(loss_cfg),
             "parameters_total":sum(p.numel() for p in model.parameters()),
             "parameters_optimized":sum(p.numel() for p in parameters),"epochs_run":len(history),"selected_epoch":best_epoch,
             "selection_mae":best,"training_and_evaluation_seconds":time.perf_counter()-started,
             "device":str(device),"precision":precision,
             "cuda_device_name":torch.cuda.get_device_name(device) if device.type=="cuda" else None,
             "cuda_peak_memory_bytes":torch.cuda.max_memory_allocated(device) if device.type=="cuda" else None,
             "torch_version":torch.__version__,"numpy_version":np.__version__,
             "checkpoint_sha256":hashlib.sha256(checkpoint.read_bytes()).hexdigest(),
             "preprocessing":scaler.to_dict(),"splits":splits,"evaluations":evaluations,
             "initialization":initialization,"cpu_threads":torch.get_num_threads(),
             "predictions":prediction_files,"auxiliary_scales":model.auxiliary_scales.tolist() if hasattr(model,"auxiliary_scales") else None,
             "balancer_variant":"protected simplex budget; not an exact original algorithm reproduction" if balancer else None}
    json_write(output_dir/"history.json",history);json_write(output_dir/"receipt.json",receipt)
    return receipt
