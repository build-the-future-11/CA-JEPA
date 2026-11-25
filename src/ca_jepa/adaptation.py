"""Resettable, bounded low-rank updates using strictly already observed targets."""
from __future__ import annotations

import torch

from .losses import hierarchical_mean, primary_components, protected_score
from .model import AdapterLinear


def adapter_modules(model):
    return [module for module in model.modules() if isinstance(module, AdapterLinear)]


@torch.no_grad()
def reset_adapters(model):
    for module in adapter_modules(model):
        module.reset_adapter()


def _groups(batch):
    values = batch.get("group_ids", [])
    if isinstance(values, torch.Tensor):
        values = values.detach().cpu().tolist()
    return {str(v) for v in values}


def _validate_windows(fit_windows, check_window, current_cutoff):
    groups = set()
    for window in [*fit_windows, check_window]:
        window_groups = _groups(window)
        if len(window_groups) != 1:
            raise ValueError("Every adaptation window must explicitly identify one group")
        groups |= window_groups
        cutoff = window.get("cutoff", window["times"].max(1).values)
        future = window["future_times"]
        if (future <= cutoff[:, None]).any() or (future > current_cutoff).any():
            raise ValueError("Adaptation targets must follow their input and be observed by current_cutoff")
    if len(groups) != 1:
        raise ValueError("Adapters are local to one explicitly identified independent experiment")
    check_start = float(check_window.get("cutoff", check_window["times"].max(1).values).min())
    if any(float(window["future_times"].max()) > check_start for window in fit_windows):
        raise ValueError("Reserved check segment overlaps adaptation training targets")


def adapt_prefix(model, fit_windows, check_window, *, current_cutoff, steps=5,
                 learning_rate=1e-4, penalty=1e-2, relative_cap=0.02,
                 improvement_tolerance=1e-8):
    """Reset first, fit earlier windows, retain only if reserved-prefix score improves.

    The caller must then re-encode the identical full observed prefix for frozen
    and adapted future forecasts. No evaluation suffix is consumed here.
    """
    reset_adapters(model)
    if not fit_windows or check_window is None:
        return {"accepted": False, "skipped": True, "reason": "fewer_than_two_disjoint_windows", "steps": 0}
    if not 0 <= steps <= 5 or relative_cap < 0:
        raise ValueError("Adaptation permits at most five steps and a nonnegative correction cap")
    _validate_windows(fit_windows, check_window, current_cutoff)
    if not check_window["target_mask"].any() or not any(w["target_mask"].any() for w in fit_windows):
        return {"accepted": False, "skipped": True, "reason": "missing_prefix_labels", "steps": 0}
    flags = {name: param.requires_grad for name, param in model.named_parameters()}
    original_training = model.training
    model.eval()
    model.requires_grad_(False)
    modules = adapter_modules(model)
    parameters = [p for module in modules for p in (module.adapter_A, module.adapter_B)]
    for parameter in parameters:
        parameter.requires_grad_(True)
    optimizer = torch.optim.Adam(parameters, lr=learning_rate)
    accepted, completed = False, 0
    try:
        with torch.no_grad():
            before = float(protected_score(model, check_window))
        for _ in range(steps):
            optimizer.zero_grad(set_to_none=True)
            objectives = []
            for window in fit_windows:
                output = model(window)
                primary, branch, valid, _, _ = primary_components(model, window, output)
                if valid.any():
                    objectives.append(hierarchical_mean(primary + 0.25 * branch, valid, window))
            if not objectives:
                break
            regularizer = sum((module.adapter_A @ module.adapter_B.T).square().sum() for module in modules)
            objective = torch.stack(objectives).mean() + penalty * regularizer
            if not torch.isfinite(objective):
                break
            objective.backward()
            torch.nn.utils.clip_grad_norm_(parameters, 1.0)
            optimizer.step()
            for module in modules:
                module.project_adapter(relative_cap)
            completed += 1
        with torch.no_grad():
            after = float(protected_score(model, check_window))
        accepted = bool(torch.isfinite(torch.tensor(after))) and after < before - improvement_tolerance
        ratios = [float((module.adapter_A @ module.adapter_B.T).detach().norm() /
                        module.weight.detach().norm().clamp_min(1e-6)) for module in modules]
        if not accepted:
            reset_adapters(model)
        return {"accepted": accepted, "skipped": False, "steps": completed,
                "prefix_score_before": before, "prefix_score_after": after,
                "max_relative_correction": max(ratios, default=0.0),
                "reason": "reserved_prefix_improved" if accepted else "reserved_prefix_not_improved"}
    except BaseException:
        # Failure must not leave an experiment's partially fitted adapters live.
        reset_adapters(model)
        raise
    finally:
        for name, parameter in model.named_parameters():
            parameter.requires_grad_(flags[name])
        model.train(original_training)
