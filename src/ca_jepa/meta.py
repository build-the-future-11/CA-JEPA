"""One differentiable SGD look-ahead; actual model updates remain AdamW."""
from __future__ import annotations

import torch
from torch.func import functional_call

from .losses import LossConfig, hierarchical_mean, loss_bundle, protected_score


def _group_set(batch):
    ids = batch.get("group_ids")
    if ids is None:
        raise ValueError("Bilevel updates require explicit independent group_ids")
    if isinstance(ids, torch.Tensor):
        ids = ids.detach().cpu().tolist()
    return {str(x) for x in ids}


def differentiable_sgd(parameters, objective, learning_rate):
    """Return an attached one-step parameter mapping (also analytically testable)."""
    names = list(parameters)
    gradients = torch.autograd.grad(objective, [parameters[n] for n in names],
                                    create_graph=True, allow_unused=True)
    return {name: parameters[name] if gradient is None else parameters[name] - learning_rate * gradient
            for name, gradient in zip(names, gradients)}


def meta_step(model, fit_batch, meta_batch, controller_optimizer, *, inner_lr=3e-4,
              regularization=1e-3, loss_config=None, weight_mode="context", enabled_aux=(True, True, True)):
    if _group_set(fit_batch) & _group_set(meta_batch):
        raise ValueError("Inner and meta groups must be disjoint within every update")
    if not meta_batch["target_mask"].any():
        return {"skipped": True, "reason": "no_meta_primary_targets", "meta_gradient_norm": 0.0}
    loss_config = loss_config or LossConfig()
    controller_optimizer.zero_grad(set_to_none=True)
    inner = loss_bundle(model, fit_batch, config=loss_config, weight_mode=weight_mode, enabled_aux=enabled_aux)
    parameters = dict(model.named_parameters())
    names = [n for n, p in parameters.items() if p.requires_grad and not n.startswith("controller.")]
    fast = dict(parameters)
    fast.update(differentiable_sgd({n: parameters[n] for n in names}, inner["objective"], inner_lr))
    outer_output = functional_call(model, (fast, dict(model.named_buffers())), (meta_batch,))
    if not ((~outer_output["failure"][:, None]) & meta_batch["target_mask"].bool()).any():
        return {"skipped": True, "reason": "no_usable_meta_forecasts", "meta_gradient_norm": 0.0}
    score = protected_score(model, meta_batch, outer_output, loss_config)
    weights, eligible = inner["weights"], inner["eligible"]
    uniform = 1 / eligible.sum(-1, keepdim=True).clamp_min(1)
    kl = (weights * (weights.clamp_min(1e-12) / uniform).log()).sum(-1)
    penalty = hierarchical_mean(kl, eligible.any(-1), fit_batch)
    objective = score + regularization * penalty
    controller_parameters = list(model.controller.parameters())
    meta_gradients = torch.autograd.grad(objective, controller_parameters, allow_unused=True)
    for parameter, gradient in zip(controller_parameters, meta_gradients):
        parameter.grad = gradient
    norm = torch.nn.utils.clip_grad_norm_(controller_parameters, 1.0, error_if_nonfinite=True)
    controller_optimizer.step()
    return {"skipped": False, "score": float(score.detach()), "regularization": float(penalty.detach()),
            "meta_gradient_norm": float(norm), "inner_objective": float(inner["objective"].detach())}
