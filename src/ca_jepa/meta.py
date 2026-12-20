"""One differentiable SGD look-ahead; actual model updates remain AdamW."""
from __future__ import annotations

import math

import torch
from torch.func import functional_call

from .losses import LossConfig, hierarchical_mean, loss_bundle, protected_score


class NonFiniteMetaUpdateError(FloatingPointError):
    """Identify the failed numerical stage without exposing training examples."""

    def __init__(self, stage: str, parameter_names: list[str] | None = None):
        self.stage = stage
        self.parameter_names = parameter_names or []
        detail = f": {', '.join(self.parameter_names)}" if self.parameter_names else ""
        super().__init__(f"Non-finite meta update at {stage}{detail}; optimizer was not stepped")


def _require_finite(values, stage):
    present = [(name, value) for name, value in values.items() if value is not None]
    if not present:
        return
    # A single device synchronization on the healthy path, rather than one per
    # parameter. Only materialize individual names when an update is invalid.
    valid = torch.stack([torch.isfinite(value.detach()).all() for _, value in present])
    if not bool(valid.all()):
        bad = [name for (name, _), finite in zip(present, valid.cpu().tolist()) if not finite]
        raise NonFiniteMetaUpdateError(stage, bad)


def clip_controller_gradients(named_gradients, max_norm=1.0):
    """Clip finite controller gradients without overflowing an FP32 norm.

    Controller gradients are small in number; FP64 norm accumulation prevents
    finite FP32 values (e.g. 1e30) from being mistaken for non-finite gradients.
    No non-finite entry is replaced, zeroed, or admitted to the optimizer.
    """
    if not math.isfinite(max_norm) or max_norm <= 0:
        raise ValueError("Controller max_norm must be finite and positive")
    _require_finite(named_gradients, "controller_gradients")
    gradients = [gradient for gradient in named_gradients.values() if gradient is not None]
    if not gradients:
        return 0.0
    # MPS does not support float64. Transfer only these small, detached
    # controller gradients to CPU for norm accumulation on that backend.
    norms = [torch.linalg.vector_norm(gradient.detach().to(
        device="cpu" if gradient.device.type == "mps" else gradient.device, dtype=torch.float64
    )) for gradient in gradients]
    norm = torch.linalg.vector_norm(torch.stack(norms))
    _require_finite({"total_norm": norm}, "controller_gradient_norm")
    coefficient = (max_norm / (norm + 1e-6)).clamp(max=1.0)
    with torch.no_grad():
        for gradient in gradients:
            gradient.mul_(coefficient.to(device=gradient.device))
    return float(norm)


def _group_set(batch):
    ids = batch.get("group_ids")
    if ids is None:
        raise ValueError("Bilevel updates require explicit independent group_ids")
    if isinstance(ids, torch.Tensor):
        ids = ids.detach().cpu().tolist()
    return {str(x) for x in ids}


def differentiable_sgd(parameters, objective, learning_rate):
    """Return an attached one-step parameter mapping (also analytically testable)."""
    if not math.isfinite(learning_rate) or learning_rate <= 0:
        raise ValueError("Look-ahead learning_rate must be finite and positive")
    _require_finite({"objective": objective}, "inner_objective")
    names = list(parameters)
    gradients = torch.autograd.grad(objective, [parameters[n] for n in names],
                                    create_graph=True, allow_unused=True)
    _require_finite(dict(zip(names, gradients)), "inner_gradients")
    updated = {name: parameters[name] if gradient is None else parameters[name] - learning_rate * gradient
               for name, gradient in zip(names, gradients)}
    _require_finite(updated, "lookahead_parameters")
    return updated


def meta_step(model, fit_batch, meta_batch, controller_optimizer, *, inner_lr=3e-4,
              regularization=1e-3, loss_config=None, weight_mode="context", enabled_aux=(True, True, True)):
    if not math.isfinite(regularization) or regularization < 0:
        raise ValueError("Meta regularization must be finite and nonnegative")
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
    _require_finite({"score": score}, "outer_score")
    weights, eligible = inner["weights"], inner["eligible"]
    uniform = 1 / eligible.sum(-1, keepdim=True).clamp_min(1)
    kl = (weights * (weights.clamp_min(1e-12) / uniform).log()).sum(-1)
    penalty = hierarchical_mean(kl, eligible.any(-1), fit_batch)
    _require_finite({"penalty": penalty}, "regularization")
    objective = score + regularization * penalty if regularization else score
    _require_finite({"objective": objective}, "meta_objective")
    controller_named = dict(model.controller.named_parameters())
    controller_parameters = list(controller_named.values())
    meta_gradients = torch.autograd.grad(objective, controller_parameters, allow_unused=True)
    norm = clip_controller_gradients(dict(zip(controller_named, meta_gradients)))
    for parameter, gradient in zip(controller_parameters, meta_gradients):
        parameter.grad = gradient
    controller_optimizer.step()
    return {"skipped": False, "score": float(score.detach()), "regularization": float(penalty.detach()),
            "meta_gradient_norm": float(norm), "inner_objective": float(inner["objective"].detach())}
