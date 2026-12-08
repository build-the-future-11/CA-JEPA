#!/usr/bin/env python3
"""Qualify pinned full-width architecture definitions without framework trainers.

The loader retains the official model/module definitions. Only PredFormer's
unused profiling imports are omitted, with an AST check that those imported
names never occur elsewhere. No class, forward, loss or layer is rewritten.
Third-party source is referenced locally, not copied into release artifacts.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
import shutil
import sys
import time
import types
from pathlib import Path

import torch

SOURCE = Path("results/portfolio_execution_20261202/official_sources_attempt02")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_sources():
    receipt = json.loads((SOURCE / "RECOVERY.json").read_text())
    count = 0
    for family in receipt["source_recovery"]:
        if family["status"] != "PINNED_SOURCE_RECOVERED":
            raise ValueError("Incomplete pinned source recovery")
        for row in family["files"]:
            if sha(SOURCE / family["family"] / row["path"]) != row["sha256"]:
                raise ValueError("Changed official source: " + row["path"])
            count += 1
    return count


def namespace(name, path):
    value = types.ModuleType(name)
    value.__path__ = [str(path.resolve())]
    sys.modules[name] = value
    return value


def module(name, path, *, omit_profiling=False):
    tree = ast.parse(path.read_text(), filename=str(path))
    if omit_profiling:
        removed = []
        body = []
        for node in tree.body:
            if isinstance(node, ast.ImportFrom) and node.module in ("openstl.utils", "fvcore.nn"):
                removed.extend(a.asname or a.name for a in node.names)
            else:
                body.append(node)
        used = {n.id for node in body for n in ast.walk(node) if isinstance(n, ast.Name)}
        if set(removed) & used or set(removed) != {"measure_throughput", "FlopCountAnalysis", "flop_count_table"}:
            raise ValueError("Profiling import omission would affect model computation")
        tree.body = body
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(tree, str(path), "exec"), value.__dict__)
    return value


def load(family):
    if family not in ("OpenSTL", "PredFormer"):
        raise ValueError("Unknown official family")
    for key in list(sys.modules):
        if key == "openstl" or key.startswith("openstl."):
            del sys.modules[key]
    root = SOURCE / family / "openstl"
    namespace("openstl", root)
    modules = namespace("openstl.modules", root / "modules")
    namespace("openstl.models", root / "models")
    if family == "OpenSTL":
        definitions = module("openstl.modules.simvp_modules", root / "modules/simvp_modules.py")
        for key, value in vars(definitions).items():
            if not key.startswith("_"):
                setattr(modules, key, value)
        model = module("openstl.models.simvp_model", root / "models/simvp_model.py")
        return model.SimVP_Model((2, 4, 64, 64), hid_S=64, hid_T=512, N_S=4, N_T=8, model_type="gSTA", mlp_ratio=8.)
    definitions = module("openstl.modules.PredFormer_modules", root / "modules/PredFormer_modules.py")
    for key in ("Attention", "PreNorm", "FeedForward"):
        setattr(modules, key, getattr(definitions, key))
    model = module("openstl.models.PredFormer_Quadruplet_TSST", root / "models/PredFormer_Quadruplet_TSST.py", omit_profiling=True)
    return model.PredFormer_Model({"height": 64, "width": 64, "num_channels": 4, "pre_seq": 2, "after_seq": 2,
        "patch_size": 8, "dim": 256, "heads": 8, "dim_head": 32, "dropout": 0., "attn_dropout": 0.,
        "drop_path": 0., "scale_dim": 4, "depth": 1, "Ndepth": 6})


def pool(output):
    if tuple(output.shape[1:]) != (2, 4, 64, 64):
        raise ValueError("Wrong official architecture output")
    return output[:, -1, 0].reshape(-1, 8, 8, 8, 8).mean((2, 4))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--device", choices=("cpu", "mps"), default="mps")
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--memory-fraction", type=float, default=.2)
    parser.add_argument("--family", choices=("OpenSTL", "PredFormer"), required=True)
    args = parser.parse_args()
    if not 0 < args.memory_fraction <= .5 or args.batch_size < 1:
        parser.error("Require a positive batch and memory fraction in (0, .5]")
    args.output.mkdir(parents=True, exist_ok=False)
    result = {"status": "failed", "family": args.family, "device": args.device,
              "batch_size": args.batch_size, "official_fits_completed": 0, "protected_confirmation": False}
    try:
        result["verified_source_files"] = verify_sources()
        torch.set_num_threads(1)
        torch.manual_seed(11)
        torch.use_deterministic_algorithms(True, warn_only=args.device == "mps")
        if args.device == "mps":
            if not torch.backends.mps.is_available():
                raise RuntimeError("MPS unavailable")
            torch.mps.set_per_process_memory_fraction(args.memory_fraction)
            result["allocator_fraction_limit"] = args.memory_fraction
        started = time.monotonic()
        model = load(args.family).to(args.device)
        result["parameters"] = sum(p.numel() for p in model.parameters())
        result["fp32_weight_bytes"] = 4 * result["parameters"]
        optimizer = torch.optim.AdamW(model.parameters(), lr=.001, weight_decay=.0001)
        # Synthetic qualification is deliberately not scientific training data.
        x = torch.rand(args.batch_size, 2, 4, 64, 64, device=args.device)
        target = torch.rand(args.batch_size, 8, 8, device=args.device)
        for step in range(2):
            optimizer.zero_grad(set_to_none=True)
            loss = (pool(model(x)) - target).square().mean()
            if not torch.isfinite(loss):
                raise FloatingPointError("Nonfinite qualification loss")
            loss.backward()
            gradients = [p.grad for p in model.parameters() if p.grad is not None]
            if not gradients or not all(torch.isfinite(g).all() for g in gradients):
                raise FloatingPointError("Invalid qualification gradient")
            result["loss"] = float(loss.detach())
            result["nonzero_gradient_tensors"] = sum(bool(torch.count_nonzero(g)) for g in gradients)
            optimizer.step()
        if args.device == "mps":
            torch.mps.synchronize()
            result["observed_driver_allocated_bytes"] = torch.mps.driver_allocated_memory()
        result["elapsed_seconds"] = time.monotonic() - started
        result["status"] = "qualified_two_synthetic_steps_not_a_fit"
        result["free_project_bytes"] = shutil.disk_usage(args.output).free
    except Exception as error:
        result["error"] = f"{type(error).__name__}: {error}"
    result["runner_sha256"] = sha(Path(__file__))
    (args.output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result), flush=True)
    if result["status"] == "failed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
