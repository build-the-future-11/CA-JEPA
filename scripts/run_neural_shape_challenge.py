#!/usr/bin/env python3
"""Fixed-budget, three-seed grouped neural forecast baselines."""
import argparse
import json
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch

from ca_jepa.shape_baselines import prefix_features
from ca_jepa.shape_neural_baselines import ShapeConvLSTM, ShapeNumericalMLP, ShapeTemporalCNN
from evaluate_external_future_shape import digest, metric_set, paired_summary, write
from run_baseline_challenge import group_folds, group_score


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("results/baseline_challenge_cache_20261201"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    receipt = json.loads((args.cache / "receipt.json").read_text())
    if digest(args.cache / "cache.npz") != receipt["artifacts"]["cache.npz"]:
        raise ValueError("Changed cache")
    seeds, epochs = (11, 23, 37), 120
    families = {"compact_convlstm": ShapeConvLSTM, "compact_temporal_cnn": ShapeTemporalCNN,
                "numerical_mlp": ShapeNumericalMLP}
    write(args.output / "protocol.json", {
        "created_utc": datetime.now(timezone.utc).isoformat(), "families": list(families),
        "epochs": epochs, "seeds": list(seeds), "optimizer": "AdamW lr=0.003 weight_decay=0.0001",
        "loss": "Acquisition-weighted MSE, equal domain weights", "augmentation": "D4 for spatial models only",
        "selection": "Fixed budget and all seeds; no epoch selection, no SKOV-3 tuning",
        "evaluation": "Five whole-acquisition source folds plus all-source to SKOV-3 transfer",
        "input": "Two reference prefix 8x8 occupancies, causal area features and relative horizon",
        "limits": "Compact adaptations, not published full-scale SimVP/PredFormer replicas; exposed development",
        "cache_receipt_sha256": digest(args.cache / "receipt.json"),
        "source_sha256": digest(Path("src/ca_jepa/shape_neural_baselines.py")),
        "runner_sha256": digest(Path(__file__)),
    })
    with np.load(args.cache / "cache.npz", allow_pickle=False) as cache:
        data = {k: cache[k].copy() for k in cache.files}
    groups, domains, targets = data["groups"], data["domains"], data["target"]
    source = np.flatnonzero(domains != "SKOV3")
    transfer = np.flatnonzero(domains == "SKOV3")
    folds = group_folds(source, groups, domains, 5) + [transfer]
    masks = torch.tensor(data["masks"].reshape(-1, 2, 8, 32, 8, 32).mean((3, 5)), dtype=torch.float32)
    x = torch.tensor(np.stack([prefix_features(*[data[k][i] for k in ("masks", "areas", "times", "future")], image=False)
                               for i in range(len(groups))]), dtype=torch.float32)
    y = torch.tensor(targets, dtype=torch.float32)
    predictions, training_records = {}, []
    for name, constructor in families.items():
        per_seed = []
        for seed in seeds:
            prediction = np.full_like(targets, np.nan)
            for fold, test in enumerate(folds):
                started = time.monotonic()
                train = source[~np.isin(source, test)]
                if set(groups[train]) & set(groups[test]):
                    raise ValueError("Training/test group overlap")
                weights = np.array([1 / np.sum(groups[train] == groups[i]) /
                                    len(np.unique(groups[train][domains[train] == domains[i]])) for i in train])
                weights /= weights.sum()
                weight = torch.tensor(weights, dtype=torch.float32)
                torch.manual_seed(seed + fold * 1000)
                model = constructor()
                optimizer = torch.optim.AdamW(model.parameters(), lr=0.003, weight_decay=0.0001)
                history, first_gradient = [], None
                for epoch in range(epochs):
                    model.train()
                    prefix, target = masks[train], y[train]
                    if name != "numerical_mlp":
                        rotation = epoch % 4
                        prefix = torch.rot90(prefix, rotation, (-2, -1))
                        target = torch.rot90(target, rotation, (-2, -1))
                        if (epoch // 4) % 2:
                            prefix = prefix.flip(-1); target = target.flip(-1)
                    optimizer.zero_grad()
                    output = model(prefix, x[train])
                    loss = (((output - target) ** 2).mean((1, 2)) * weight).sum()
                    if not torch.isfinite(loss):
                        raise ValueError("Nonfinite neural loss")
                    loss.backward()
                    gradient = sum(float(p.grad.abs().sum()) for p in model.parameters() if p.grad is not None)
                    if first_gradient is None:
                        first_gradient = gradient
                        if gradient <= 0:
                            raise ValueError("Zero training gradient")
                    torch.nn.utils.clip_grad_norm_(model.parameters(), 5)
                    optimizer.step()
                    history.append(float(loss.detach()))
                model.eval()
                with torch.no_grad():
                    forecast = model(masks[test], x[test]).numpy()
                prediction[test] = forecast
                checkpoint = args.output / f"{name}_seed{seed}_fold{fold}.pt"
                torch.save(model.state_dict(), checkpoint)
                restored = constructor()
                restored.load_state_dict(torch.load(checkpoint, weights_only=True)); restored.eval()
                with torch.no_grad():
                    replay = restored(masks[test], x[test]).numpy()
                if not np.array_equal(forecast, replay):
                    raise ValueError("Neural checkpoint replay mismatch")
                training_records.append({"method": name, "seed": seed, "fold": fold,
                    "training_groups": sorted(set(groups[train])), "test_groups": sorted(set(groups[test])),
                    "parameters": sum(p.numel() for p in model.parameters()), "loss_history": history,
                    "first_gradient_l1": first_gradient, "checkpoint": checkpoint.name,
                    "reload_max_error": float(np.max(np.abs(forecast - replay))), "seconds": time.monotonic() - started})
                print(json.dumps({"method": name, "seed": seed, "fold": fold, "final_loss": history[-1]}), flush=True)
            per_seed.append(prediction)
            predictions[f"{name}_seed{seed}"] = prediction
        predictions[name] = np.mean(per_seed, axis=0)
    source_scores = {name: group_score(targets[source], predictions[name][source], groups[source], domains[source])
                     for name in families}
    selected = min(source_scores, key=source_scores.get)
    write(args.output / "selection.json", {"method": selected, "source_scores": source_scores, "skov3_selection": False})
    with np.load("results/baseline_challenge_20261201/predictions.npz", allow_pickle=False) as retained:
        if not np.array_equal(retained["groups"], groups) or not np.array_equal(retained["target"], targets):
            raise ValueError("Comparison ordering mismatch")
        hybrid = retained["fixed_boundary_hybrid"].copy()
    reports = {}
    for domain in sorted(np.unique(domains)):
        use = domains == domain
        reports[domain] = {"metrics": {name: metric_set(targets[use], p[use], groups[use]) for name, p in predictions.items()},
                           "hybrid_minus": {name: paired_summary(np.array([
                               np.abs(hybrid[groups == g] - targets[groups == g]).mean() -
                               np.abs(predictions[name][groups == g] - targets[groups == g]).mean()
                               for g in np.unique(groups[use])])) for name in families}}
    np.savez_compressed(args.output / "predictions.npz", target=targets, groups=groups, domains=domains, **predictions)
    write(args.output / "training.json", training_records)
    summary = {"status": "complete_compact_neural_development", "fits": len(training_records),
               "source_selected": selected, "domains": reports, "protected_confirmation": False}
    write(args.output / "summary.json", summary)
    for path in (Path(__file__), Path("src/ca_jepa/shape_neural_baselines.py")):
        shutil.copy2(path, args.output / path.name)
    write(args.output / "receipt.json", {"status": summary["status"], "artifacts": {
        p.name: digest(p) for p in sorted(args.output.iterdir()) if p.is_file()}})
    print(json.dumps({"fits": len(training_records), "domains": {d: {
        name: r["metrics"][name]["shape_mae"] for name in families} for d, r in reports.items()}}, indent=2))


if __name__ == "__main__":
    main()
