#!/usr/bin/env python3
"""CPU-only synthetic numerical qualification, never scientific study admission.

Exercises the bounded temporal model at compact and registered full capacity,
three encoder policies, and FP32/BF16 arithmetic. No private data, pretrained
weights, frozen study slots, or outer outcomes are accessed.
"""
from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import math
from pathlib import Path
import platform
import time

import torch

from ca_jepa.data import make_batch, make_synthetic
from ca_jepa.losses import LossConfig, loss_bundle, outcome_nll
from ca_jepa.meta import clip_controller_gradients, meta_step
from ca_jepa.model import CAJEPA, ModelConfig
from ca_jepa.preprocessing import Standardizer
from ca_jepa.training import configure_encoder_trainability, seed_all, subset_batch


ROOT = Path(__file__).resolve().parents[1]


def likelihood_cases():
    rows = []
    for dtype in (torch.float16, torch.bfloat16, torch.float32, torch.float64):
        for value in (0., 1.):
            mu = torch.zeros(1, 1, 2, dtype=dtype, requires_grad=True)
            sigma = torch.full_like(mu, .01, requires_grad=True)
            zero = torch.zeros(1, 1, dtype=dtype, requires_grad=True)
            output = dict(mu=mu, sigma=sigma, weights=torch.ones_like(mu) / 2, zero_logit=zero)
            loss, _ = outcome_nll(output, torch.full((1, 1), value, dtype=dtype))
            first = torch.autograd.grad(loss.sum(), (mu, sigma, zero), create_graph=True)
            second = torch.autograd.grad(sum(g.sum() for g in first), (mu, sigma, zero))
            rows.append({"dtype": str(dtype), "target": value, "loss": float(loss.detach()),
                         "first_finite": all(bool(torch.isfinite(g).all()) for g in first),
                         "second_finite": all(bool(torch.isfinite(g).all()) for g in second)})
    return rows


def norm_case():
    reference = torch.nn.Parameter(torch.zeros(2))
    reference.grad = torch.tensor([3e30, 4e30])
    reference_rejected = False
    try:
        torch.nn.utils.clip_grad_norm_([reference], 1., error_if_nonfinite=True)
    except RuntimeError:
        reference_rejected = True
    gradients = {"weight": torch.tensor([3e30, 4e30])}
    norm = clip_controller_gradients(gradients)
    return {"input_entries_finite": True, "torch_fp32_norm_rejected": reference_rejected,
            "stable_preclip_norm": norm, "clipped": gradients["weight"].tolist(),
            "passed": math.isfinite(norm) and torch.allclose(gradients["weight"], torch.tensor([.6, .8]))}


def training_case(capacity, policy, precision, seed):
    seed_all(seed, 1)
    raw = make_batch(make_synthetic(n_groups=8, image_size=16, seed=1701), 2., [5., 8., 10.])
    batch = Standardizer.fit(raw).transform(raw)
    fit, meta = subset_batch(batch, list(range(4))), subset_batch(batch, list(range(4, 8)))
    flags = dict(residual_prior=True, safe_residual_gate=True, temporal_delta_fusion=True,
                 exact_safe_median=True, learned_numerical_anchor=True, temporal_rate_normalization=True)
    if capacity == "full":
        registered = json.loads((ROOT / "configs/conference_ready/p1_model_registry.json").read_text())
        config = ModelConfig(**registered["model_config"], **flags)
    else:
        config = ModelConfig.compact(metadata_dim=3, context_dim=1, **flags)
    model = CAJEPA(config)
    configure_encoder_trainability(model, policy, config.blocks_per_stage)
    parameters = model.online_parameters()
    optimizer = torch.optim.AdamW(parameters, lr=2e-4)
    controller = torch.optim.Adam(model.controller.parameters(), lr=5e-4)
    loss_config = LossConfig(outer_mae_weight=0., point_weight=1.)
    result = {"capacity": capacity, "encoder_policy": policy, "precision": precision, "seed": seed,
              "image_size": 16, "model_config": dataclasses.asdict(config),
              "parameters": sum(p.numel() for p in model.parameters()),
              "fit_groups": fit["group_ids"], "meta_groups": meta["group_ids"],
              "steps_planned": 5 if capacity == "compact" else 2, "steps": []}
    started = time.perf_counter()
    try:
        for step in range(result["steps_planned"]):
            with torch.autocast("cpu", dtype=torch.bfloat16, enabled=precision == "bf16"):
                update = meta_step(model, fit, meta, controller, inner_lr=2e-4, loss_config=loss_config)
                optimizer.zero_grad(set_to_none=True)
                bundle = loss_bundle(model, fit, config=loss_config)
            if not torch.isfinite(bundle["objective"]):
                raise FloatingPointError("Non-finite model objective")
            bundle["objective"].backward()
            norm = torch.nn.utils.clip_grad_norm_(parameters, 1., error_if_nonfinite=True)
            optimizer.step()
            model.update_target(.99)
            with torch.no_grad():
                output = model(meta)
                correction = (output["safe_point"] - output["baseline_point"]).abs().max().item()
            if not math.isfinite(correction) or correction > config.residual_bound * config.safe_gate_max + 1e-6:
                raise AssertionError("Bounded forecast invariant failed")
            result["steps"].append({"step": step, **update, "objective": float(bundle["objective"].detach()),
                                    "model_gradient_norm": float(norm), "max_absolute_correction": correction})
            fit, meta = meta, fit
        result["status"] = "passed"
    except Exception as error:
        result.update(status="failed", error_type=type(error).__name__, error=str(error))
    result["elapsed_seconds"] = time.perf_counter() - started
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    # Reserve the result path before running; never overwrite a prior attempt.
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as handle:
        digest = hashlib.sha256()
        for path in sorted((ROOT / "src/ca_jepa").glob("*.py")):
            digest.update(path.name.encode())
            digest.update(path.read_bytes())
        report = {"schema_version": 1, "evidence_type": "synthetic_cpu_numerical_qualification_only",
                  "biological_efficacy_established": False, "p3_failure_cause_established": False,
                  "scientific_dispatch_admitted": False, "outer_test_outcomes_opened": False,
                  "compute_spend_usd": 0, "device": "cpu", "python": platform.python_version(),
                  "torch": torch.__version__, "platform": platform.platform(),
                  "source_tree_sha256": digest.hexdigest(),
                  "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  "likelihood_cases": likelihood_cases(), "gradient_norm_case": norm_case(), "training_cases": []}
        for capacity, seeds in (("compact", (11, 23, 37)), ("full", (11,))):
            for policy in ("all", "frozen", "last_two_stages"):
                for precision in ("fp32", "bf16"):
                    for seed in seeds:
                        row = training_case(capacity, policy, precision, seed)
                        report["training_cases"].append(row)
                        print(f"{capacity}/{policy}/{precision}/{seed}: {row['status']}", flush=True)
        good_likelihoods = all(row["first_finite"] and row["second_finite"] and math.isfinite(row["loss"])
                               for row in report["likelihood_cases"])
        report["status"] = "passed" if good_likelihoods and report["gradient_norm_case"]["passed"] and all(
            row["status"] == "passed" for row in report["training_cases"]) else "failed"
        json.dump(report, handle, indent=2, allow_nan=False)
        handle.write("\n")
    print(json.dumps({"status": report["status"], "output": str(args.output),
                      "training_cases": len(report["training_cases"])}))
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
