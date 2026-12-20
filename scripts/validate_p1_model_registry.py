#!/usr/bin/env python3
"""Validate and instantiate every P1 model/comparator registry entry."""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path
from typing import Any

from ca_jepa.model import CAJEPA, ModelConfig
from ca_jepa.training import METHODS
from ca_jepa.vision_baselines import ConvLSTMForecaster


EXPECTED_METHODS = [
    "bounded_numerical",
    "bounded_static_ca_jepa",
    "bounded_temporal_ca_jepa",
    "cnn_gru",
    "convlstm",
]


def _resolve(path: str) -> Any:
    module_name, name = path.rsplit(".", 1)
    return getattr(importlib.import_module(module_name), name)


def _model_config(base: dict[str, Any], method: str) -> ModelConfig:
    values = dict(base)
    values["widths"] = tuple(values["widths"])
    spec = METHODS[method]
    values["gate_mode"] = spec.get("gate_mode", "learned")
    for flag in (
        "residual_prior",
        "safe_residual_gate",
        "temporal_delta_fusion",
        "exact_safe_median",
        "learned_numerical_anchor",
        "temporal_rate_normalization",
    ):
        values[flag] = bool(spec.get(flag, False))
    return ModelConfig(**values)


def validate(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("schema_version") != 1 or payload.get("project") != "P1":
        raise ValueError("Invalid P1 registry identity")
    arms = payload.get("learned_arms")
    if not isinstance(arms, list) or [arm.get("id") for arm in arms] != EXPECTED_METHODS:
        raise ValueError("P1 learned arms changed or reordered")
    matrix = payload.get("matrix", {})
    calculated = matrix.get("outer_folds", 0) * len(matrix.get("seeds", [])) * matrix.get("learned_arms", 0)
    if calculated != 125 or matrix.get("declared_learned_fits") != calculated:
        raise ValueError("P1 learned-fit matrix must equal 125")
    if len(set(matrix["seeds"])) != len(matrix["seeds"]):
        raise ValueError("P1 seeds must be unique")
    if payload["model_config"].get("metadata_dim") != 3 or payload["model_config"].get("context_dim") != 1:
        raise ValueError("P1 registry must bind the three metadata and one context features")

    observed: dict[str, dict[str, int]] = {}
    for arm in arms:
        method = arm["id"]
        if method not in METHODS:
            raise ValueError(f"Unknown P1 method: {method}")
        config = _model_config(payload["model_config"], method)
        model = ConvLSTMForecaster(config.metadata_dim, hurdle=config.hurdle) if method == "convlstm" else CAJEPA(config)
        counts = {
            "parameters": sum(parameter.numel() for parameter in model.parameters()),
            "trainable_parameters": sum(parameter.numel() for parameter in model.parameters() if parameter.requires_grad),
        }
        if counts["parameters"] != arm["expected_parameters"]:
            raise ValueError(f"Parameter mismatch for {method}")
        if counts["trainable_parameters"] != arm["expected_trainable_parameters"]:
            raise ValueError(f"Trainable-parameter mismatch for {method}")
        observed[method] = counts

    for baseline in payload.get("deterministic_and_kernel_baselines", []):
        if not callable(_resolve(baseline["callable"])):
            raise ValueError(f"Non-callable baseline: {baseline['id']}")
    if len(payload.get("interventions", [])) != len(set(payload.get("interventions", []))):
        raise ValueError("P1 interventions must be unique")
    return {
        "schema_version": 1,
        "status": "passed",
        "task": "P1.02",
        "registry": str(path),
        "registry_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "learned_fit_slots": calculated,
        "observed_models": observed,
        "baseline_count": len(payload["deterministic_and_kernel_baselines"]),
        "intervention_count": len(payload["interventions"]),
        "truth_boundary": "Registry validation instantiates code and checks arithmetic only; no P1 scientific fit ran.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = validate(args.registry)
    if args.output:
        if args.output.exists():
            raise FileExistsError(args.output)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        temporary = args.output.with_name(f".{args.output.name}.tmp-{os.getpid()}")
        temporary.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(temporary, args.output)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
