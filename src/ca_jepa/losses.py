"""Group-balanced, masked objectives. Primary and collapse weights stay fixed."""
from __future__ import annotations

import math
from dataclasses import dataclass

import torch
from torch.nn import functional as F

from .model import mixture_mean


@dataclass
class LossConfig:
    branch_weight: float = 0.25
    variance_weight: float = 1.0
    covariance_weight: float = 0.1
    auxiliary_budget: float = 1.0
    variance_target: float = 1.0
    outer_mae_weight: float = 0.1
    count_scale: float = 1.0
    point_weight: float = 0.0
    do_no_harm_weight: float = 0.0
    gate_supervision_weight: float = 0.0
    gate_activation_weight: float = 0.0
    gate_help_margin: float = 0.0


def masked_mean(values, mask, dim=-1):
    mask = mask.to(values.dtype)
    safe = torch.where(mask.bool(), values, 0)
    return safe.sum(dim) / mask.sum(dim).clamp_min(1)


def _ids(batch, name, n):
    value = batch.get(name)
    if value is None:
        return list(range(n))
    if isinstance(value, torch.Tensor):
        value = value.detach().cpu().tolist()
    return [str(v) for v in value]


def hierarchical_mean(values, valid, batch):
    """Mean windows/fields/specimens/groups without weighting large experiments."""
    n = len(values)
    groups = _ids(batch, "group_ids", n)
    specimens = _ids(batch, "specimen_ids", n)
    fields = _ids(batch, "field_ids", n)
    hierarchy: dict[str, dict[str, dict[str, list[int]]]] = {}
    for i in range(n):
        if bool(valid[i]):
            hierarchy.setdefault(groups[i], {}).setdefault(specimens[i], {}).setdefault(fields[i], []).append(i)
    if not hierarchy:
        return values.sum() * 0
    group_values = []
    for specimens_in_group in hierarchy.values():
        specimen_values = []
        for fields_in_specimen in specimens_in_group.values():
            specimen_values.append(torch.stack([values[index].mean() for index in fields_in_specimen.values()]).mean())
        group_values.append(torch.stack(specimen_values).mean())
    return torch.stack(group_values).mean()


def outcome_nll(output, target, *, scale=1.0, hurdle=True, raw_scale=True):
    """Full hurdle lognormal mixture NLL and separately anchored branch NLLs."""
    # Likelihood arithmetic needs at least FP32 even under model autocast.
    # Keep FP64 inputs in FP64 for numerical verification and high precision use.
    dtype = torch.promote_types(target.dtype, torch.float32)
    for name in ("mu", "sigma", "weights", "zero_logit"):
        if name in output:
            dtype = torch.promote_types(dtype, output[name].dtype)
    target = target.to(dtype=dtype)
    mu, sigma = output["mu"].to(dtype=dtype), output["sigma"].to(dtype=dtype)
    positive = target > 0
    safe_target = target.clamp_min(torch.finfo(target.dtype).tiny)
    if hurdle:
        # At zero only the atom's log probability is defined. Evaluating the
        # unused positive density at log(tiny) can overflow before torch.where
        # masks it, poisoning first/second derivatives of an otherwise finite
        # zero-outcome loss. Use benign operands on that inactive branch.
        safe_target = torch.where(positive, safe_target, torch.full_like(target, scale))
        mu = torch.where(positive[..., None], mu, torch.zeros_like(mu))
        sigma = torch.where(positive[..., None], sigma, torch.ones_like(sigma))
    transformed = (safe_target / scale).log()
    z = (transformed[..., None] - mu) / sigma
    log_density = -0.5 * z.square() - sigma.log() - 0.5 * math.log(2 * math.pi)
    if raw_scale:
        log_density = log_density - safe_target.log()[..., None]
    weights = output["weights"].to(dtype=dtype)
    fallback = torch.zeros_like(weights)
    fallback[..., 0] = 1
    weights = torch.where(weights.sum(-1, keepdim=True) > 0, weights, fallback)
    log_weights = torch.where(weights > 0, weights.clamp_min(torch.finfo(target.dtype).tiny).log(), -torch.inf)
    mixture = torch.logsumexp(log_weights + log_density, -1)
    if hurdle:
        zero_logit = output["zero_logit"].to(dtype=dtype)
        log_zero = F.logsigmoid(zero_logit)
        log_positive = F.logsigmoid(-zero_logit)
        mix_nll = -torch.where(positive, log_positive + mixture, log_zero)
        branch_nll = -torch.where(positive[..., None], log_positive[..., None] + log_density,
                                  log_zero[..., None])
    else:
        mix_nll, branch_nll = -mixture, -log_density
    return mix_nll, branch_nll


def primary_components(model, batch, output):
    raw_target = batch["target"].to(device=output["mu"].device)
    mask = batch["target_mask"].bool()
    if (~torch.isfinite(raw_target) & mask).any():
        raise ValueError("Observed outcomes must be finite; missing values need a false mask")
    target = torch.nan_to_num(raw_target)
    if ((target < 0) & mask).any() or ((target == 0) & mask).any() and not model.config.hurdle:
        raise ValueError("Invalid observed target for the configured outcome distribution")
    mask = mask & ~output["failure"][:, None]
    mixture, branch = outcome_nll(output, target, scale=model.config.outcome_scale,
                                 hurdle=model.config.hurdle)
    availability = output["available"][:, None, :].expand_as(branch)
    branch = masked_mean(branch, availability, dim=-1)
    return masked_mean(mixture, mask), masked_mean(branch, mask), mask.any(1), mask, target


def protected_score(model, batch, output=None, config=None):
    config = config or LossConfig()
    output = model(batch) if output is None else output
    primary, _, valid, mask, target = primary_components(model, batch, output)
    # A disabled term must not enter the autograd graph: 0 * exp(large)
    # is NaN, even when the active NLL and median score are finite.
    score = primary
    if config.outer_mae_weight:
        mean = mixture_mean(output, model.config.outcome_scale, model.config.hurdle)
        error = masked_mean((mean - target).abs() / model.config.outcome_scale, mask)
        score = score + config.outer_mae_weight * error
    if config.point_weight:
        score = score + config.point_weight * branch_point_error(model, output, target, mask)
    return hierarchical_mean(score, valid, batch)


def branch_point_error(model, output, target, mask):
    """Exact component medians; this auxiliary point score is not a mixture median."""
    dtype = torch.promote_types(torch.promote_types(target.dtype, output["mu"].dtype), torch.float32)
    target = target.to(dtype=dtype)
    p0=output["zero_logit"].to(dtype=dtype).sigmoid() if model.config.hurdle else torch.zeros_like(target)
    q=((.5-p0)/(1-p0).clamp_min(1e-7)).clamp(1e-6,1-1e-6)
    z=math.sqrt(2)*torch.erfinv(2*q-1)
    positive=model.config.outcome_scale*torch.exp((output["mu"].to(dtype=dtype)+output["sigma"].to(dtype=dtype)*z[...,None]).clamp(-30,30))
    medians=torch.where((p0<.5)[...,None],positive,0.)
    per_horizon=masked_mean((medians-target[...,None]).abs()/model.config.outcome_scale,
                           output["available"][:,None,:].expand_as(medians))
    return masked_mean(per_horizon,mask)


def collapse_penalties(z, variance_target=1.0):
    if z.shape[0] < 2:
        # No fake differentiable batch supplied by a detached memory buffer.
        return z.sum() * 0, z.sum() * 0
    centered = z - z.mean(0)
    covariance = centered.T @ centered / (z.shape[0] - 1)
    std = (covariance.diagonal() + 1e-4).sqrt()
    variance = (variance_target - std).clamp_min(0).mean()
    offdiagonal = covariance - torch.diag_embed(covariance.diagonal())
    cov = offdiagonal.square().sum() / max(1, z.shape[1] * (z.shape[1] - 1))
    return variance, cov


def loss_bundle(model, batch, output=None, *, config=None, weight_mode="context",
                aux_override=None, enabled_aux=(True, True, True)):
    """Return objective and per-trajectory terms for transparent comparator reuse.

    ``aux_override`` is [3] or [B,3] nonnegative weights. It is normalized over
    eligible tasks; only the adaptive auxiliary budget can change its allocation.
    Primary, branch and collapse coefficients are never part of this override.
    """
    cfg = config or LossConfig()
    output = model(batch) if output is None else output
    primary, branch, primary_valid, target_mask, target = primary_components(model, batch, output)
    b, k = target.shape
    zero = output["mu"].sum((1, 2)) * 0
    auxiliary = [zero, zero, zero]
    eligible = torch.zeros(b, 3, device=target.device, dtype=torch.bool)
    if enabled_aux[0] and "future_images" in batch:
        future_images = torch.nan_to_num(batch["future_images"].to(batch["images"]))
        future_mask = batch.get("future_image_mask", torch.ones(b, k, device=target.device, dtype=torch.bool)).bool()
        future_mask = future_mask & output["available"][:, 0, None]
        with torch.no_grad():
            targets = model.target_encoder(future_images.flatten(0, 1)).reshape(b, k, -1)
        auxiliary[0] = masked_mean((output["latent"] - targets).square().mean(-1), future_mask)
        eligible[:, 0] = future_mask.any(1)
    image_mask = batch["image_mask"].bool()
    last_index = (torch.arange(image_mask.shape[1], device=target.device)[None, :] * image_mask).amax(1)
    row = torch.arange(b, device=target.device)
    images = torch.nan_to_num(batch["images"])[row, last_index]
    z1 = output["embeddings"][row, last_index]
    # Reflection preserves whole-field area and radial-spread endpoints.
    z2 = model.encoder(images.flip(-1))
    if enabled_aux[1]:
        auxiliary[1] = (z1 - z2).square().mean(-1)
        eligible[:, 1] = image_mask.any(1)
    if enabled_aux[2] and "count" in batch:
        count_mask = batch.get("count_mask", torch.zeros_like(target_mask)).bool() & output["available"][:, 0, None]
        count = torch.nan_to_num(batch["count"].to(target))
        if ((count < 0) & count_mask).any():
            raise ValueError("Observed cell counts cannot be negative")
        log_count = torch.log1p(count)
        count_loss = F.huber_loss(output["count_log"] / cfg.count_scale, log_count / cfg.count_scale, reduction="none")
        event_loss = F.binary_cross_entropy_with_logits(output["presence_logit"], (count > 0).to(target), reduction="none")
        auxiliary[2] = masked_mean(0.5 * (count_loss + event_loss), count_mask)
        eligible[:, 2] = count_mask.any(1)
    auxiliaries = torch.stack(auxiliary, -1)
    normalized = auxiliaries / model.auxiliary_scales.clamp_min(1e-6)
    features = output["controller_features"].mean(1)
    weights = model.auxiliary_weights(features, eligible, weight_mode)
    if aux_override is not None:
        override = torch.as_tensor(aux_override, device=target.device, dtype=target.dtype).expand_as(weights)
        if (override < 0).any():
            raise ValueError("Auxiliary weights must be nonnegative")
        weights = override * eligible
        if ((weights.sum(-1) == 0) & eligible.any(-1)).any():
            raise ValueError("Positive mass required on some eligible auxiliary")
        weights = weights / weights.sum(-1, keepdim=True).clamp_min(1e-12)
    weighted = (weights * normalized).sum(-1)
    # One representative per independent trajectory, never repeated windows.
    field_ids = _ids(batch, "field_ids", b)
    specimen_ids = _ids(batch, "specimen_ids", b)
    group_ids = _ids(batch, "group_ids", b)
    selected, seen = [], set()
    for i, key in enumerate(zip(group_ids, specimen_ids, field_ids)):
        if image_mask[i].any() and key not in seen:
            selected.append(i)
            seen.add(key)
    variance1, covariance1 = collapse_penalties(z1[selected], cfg.variance_target)
    variance2, covariance2 = collapse_penalties(z2[selected], cfg.variance_target)
    variance, covariance = (variance1 + variance2) / 2, (covariance1 + covariance2) / 2
    main = hierarchical_mean(primary, primary_valid, batch)
    branch_scalar = hierarchical_mean(branch, primary_valid, batch)
    point_scalar = hierarchical_mean(branch_point_error(model,output,target,target_mask),primary_valid,batch)
    do_no_harm = gate_supervision = gate_activation = main.new_tensor(0.)
    if getattr(model.config, "safe_residual_gate", False):
        scale = model.config.outcome_scale
        baseline_error = (output["baseline_point"]-target).abs()/scale
        corrected_error = (output["safe_point"]-target).abs()/scale
        harm = masked_mean((corrected_error-baseline_error-cfg.gate_help_margin).clamp_min(0), target_mask)
        do_no_harm = hierarchical_mean(harm, primary_valid, batch)
        proposed = output["baseline_point"] + output["proposed_correction"]
        helpful = ((proposed-target).abs()+cfg.gate_help_margin*scale < (output["baseline_point"]-target).abs()).to(target)
        normalized_gate = (output["correction_gate"]/model.config.safe_gate_max).clamp(1e-6,1-1e-6)
        # The frozen CUDA protocol declares BF16 model autocast with FP32 losses.
        # PyTorch rejects probability-space BCE inside CUDA autocast even when
        # its inputs are cast, so make the loss boundary explicit here.
        with torch.autocast(device_type=target.device.type, enabled=False):
            gate_bce_values = F.binary_cross_entropy(
                normalized_gate.float(), helpful.float(), reduction="none"
            )
        gate_bce = masked_mean(gate_bce_values, target_mask)
        gate_supervision = hierarchical_mean(gate_bce, primary_valid, batch)
        activation = masked_mean(output["correction_gate"], target_mask)
        gate_activation = hierarchical_mean(activation, primary_valid, batch)
    aux_scalar = hierarchical_mean(weighted, eligible.any(-1), batch)
    objective = (main + cfg.branch_weight * branch_scalar + cfg.variance_weight * variance
                 + cfg.covariance_weight * covariance + cfg.auxiliary_budget * aux_scalar + cfg.point_weight*point_scalar
                 + cfg.do_no_harm_weight*do_no_harm + cfg.gate_supervision_weight*gate_supervision
                 + cfg.gate_activation_weight*gate_activation)
    return dict(objective=objective, objective_scalar=objective, primary=main, branch=branch_scalar,
                variance=variance, covariance=covariance, auxiliary=aux_scalar,
                auxiliaries=auxiliaries, normalized_auxiliaries=normalized, eligible=eligible, weights=weights,
                do_no_harm=do_no_harm, gate_supervision=gate_supervision, gate_activation=gate_activation,
                per_sample=dict(primary=primary, branch=branch, auxiliary=weighted, primary_valid=primary_valid),
                output=output, primary_count=int(target_mask.sum()),
                failed_forecasts=int(output["failure"].sum()), representation_batch=len(selected),
                hierarchy={name: batch[name] for name in ("group_ids", "specimen_ids", "field_ids") if name in batch})


@torch.no_grad()
def freeze_auxiliary_scales(model, warmup_bundles, floor=1e-6):
    """Median positive per-group loss from fit-only fixed-weight warm-up."""
    scales = []
    for j in range(3):
        values = []
        for bundle in warmup_bundles:
            v = bundle["auxiliaries"][:, j].detach()
            mask = bundle["eligible"][:, j] & torch.isfinite(v)
            hierarchy = bundle.get("hierarchy", {})
            groups = _ids(hierarchy, "group_ids", len(v))
            group_values = []
            for group in set(groups):
                group_mask = torch.tensor([g == group for g in groups], device=v.device) & mask
                if group_mask.any():
                    group_value = hierarchical_mean(v, group_mask, hierarchy)
                    if group_value > 0:
                        group_values.append(group_value)
            values.append(torch.stack(group_values) if group_values else v.new_empty(0))
        joined = torch.cat(values) if values else model.auxiliary_scales.new_empty(0)
        scales.append(joined.median().clamp_min(floor) if len(joined) else model.auxiliary_scales.new_tensor(1.0))
    model.auxiliary_scales.copy_(torch.stack(scales))
