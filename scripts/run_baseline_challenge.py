#!/usr/bin/env python3
"""Expanded matched baseline comparison; every SKOV-3 rank is development-only."""
import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ca_jepa.shape_baselines import ShapeRegressor, prefix_calibrated_kpp, prefix_features, spatial_baselines
from evaluate_external_future_shape import digest, metric_set, paired_summary, write


def group_score(target, prediction, groups, domains):
    return float(np.mean([
        np.mean([np.abs(target[groups == g] - prediction[groups == g]).mean()
                 for g in np.unique(groups[domains == d])]) for d in np.unique(domains)
    ]))


def group_folds(indices, groups, domains, count):
    chunks = [[] for _ in range(count)]
    for domain in sorted(np.unique(domains[indices])):
        unique = sorted(np.unique(groups[indices][domains[indices] == domain]))
        rng = np.random.default_rng(20261201)
        rng.shuffle(unique)
        for i, group in enumerate(unique):
            chunks[i % count].append(group)
    return [indices[np.isin(groups[indices], chunk)] for chunk in chunks if chunk]


def select_fit(x, target, groups, domains, train, kind):
    trials = []
    scales = (0.5, 1.0, 2.0) if kind == "rbf" else (1.0,)
    splits = group_folds(train, groups, domains, 3)
    for penalty in (0.01, 0.1, 1.0, 10.0):
        for scale in scales:
            predictions, actual, labels, domain_labels = [], [], [], []
            for valid in splits:
                fitting = train[~np.isin(train, valid)]
                assert not set(groups[fitting]) & set(groups[valid])
                model = ShapeRegressor(kind, penalty, scale).fit(x[fitting], target[fitting], groups[fitting])
                predictions.append(model.predict(x[valid]))
                actual.append(target[valid]); labels.append(groups[valid]); domain_labels.append(domains[valid])
            score = group_score(np.concatenate(actual), np.concatenate(predictions),
                                np.concatenate(labels), np.concatenate(domain_labels))
            trials.append({"penalty": penalty, "scale": scale, "score": score})
    choice = min(trials, key=lambda r: (r["score"], r["penalty"], r["scale"]))
    model = ShapeRegressor(kind, choice["penalty"], choice["scale"]).fit(x[train], target[train], groups[train])
    return model, choice, trials


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("results/baseline_challenge_cache_20261201"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    cache_receipt = json.loads((args.cache / "receipt.json").read_text())
    for name, expected in cache_receipt["artifacts"].items():
        if digest(args.cache / name) != expected:
            raise ValueError("Cache hash mismatch")
    protocol = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "Expanded exposed-data development, no protected confirmation",
        "source_training": "GigaDB and HUVEC; no SKOV-3 outcomes enter fitting or source selection",
        "selection": "Five outer acquisition-group folds, three inner folds for ridge/RBF hyperparameters",
        "selection_metric": "Equal-domain mean of acquisition-balanced shape MAE",
        "methods": ["empty", "persistence", "scalar persistence/linear/damped/exponential/logistic uniform",
                    "shape linear/exponential/damped/logistic", "linear/exponential erosion", "distance/pixel velocity",
                    "constant front speed", "TV-L1 optical flow", "prefix-calibrated Fisher-KPP occupancy surrogate",
                    "training group-mean/median shape", "numerical ridge/RBF", "image ridge/RBF",
                    "frozen numerical", "fixed boundary hybrid"],
        "fitted_grid": {"penalty": [0.01, 0.1, 1, 10], "rbf_scale": [0.5, 1, 2]},
        "kpp_grid": {"diffusion": [0, 0.05, 0.2, 1], "growth": [0, 0.1, 0.3, 1, 3]},
        "kpp_scope": "Prefix-fitted occupancy surrogate, not measured cell-density or biological parameter reproduction",
        "skov3_ranking": "Descriptive exposed outcome ranking; not used to substitute source-selected primary",
        "sources": {"cache_receipt": digest(args.cache / "receipt.json"), "runner": digest(Path(__file__)),
                    "baselines": digest(Path("src/ca_jepa/shape_baselines.py")),
                    "boundary": digest(Path("src/ca_jepa/boundary_forecast.py"))},
    }
    write(args.output / "protocol.json", protocol)
    with np.load(args.cache / "cache.npz", allow_pickle=False) as cache:
        data = {k: cache[k].copy() for k in cache.files}
    n = len(data["groups"])
    target, groups, domains = data["target"], data["groups"], data["domains"]
    predictions, kpp_parameters = {}, []
    for i in range(n):
        values = [data[k][i] for k in ("masks", "areas", "times", "future")]
        row = spatial_baselines(*values)
        row["kpp_occupancy_surrogate"], parameters = prefix_calibrated_kpp(values[0], values[2], values[3])
        kpp_parameters.append(parameters)
        for name, value in row.items():
            predictions.setdefault(name, []).append(value)
        if (i + 1) % 10 == 0:
            print(json.dumps({"spatial_cases_complete": i + 1, "total": n}), flush=True)
    predictions = {k: np.stack(v) for k, v in predictions.items()}
    predictions["frozen_numerical"] = data["numerical"]
    predictions["fixed_boundary_hybrid"] = 0.5 * (data["numerical"] + predictions["erosion_linear"])
    source = np.flatnonzero(domains != "SKOV3")
    transfer = np.flatnonzero(domains == "SKOV3")
    outer = group_folds(source, groups, domains, 5)
    fitting_records = []
    for name, reducer in (("training_mean_shape", np.mean), ("training_median_shape", np.median)):
        prediction = np.empty_like(target)
        for test in outer + [transfer]:
            train = source[~np.isin(source, test)]
            group_means = np.stack([target[train[groups[train] == g]].mean(0) for g in np.unique(groups[train])])
            prediction[test] = reducer(group_means, axis=0)
        predictions[name] = prediction
    for image in (False, True):
        x = np.stack([prefix_features(*[data[k][i] for k in ("masks", "areas", "times", "future")], image=image)
                      for i in range(n)])
        for kind in ("ridge", "rbf"):
            name = ("image_" if image else "numerical_") + kind
            prediction = np.empty_like(target)
            for fold, test in enumerate(outer + [transfer]):
                train = source[~np.isin(source, test)]
                assert not set(groups[train]) & set(groups[test])
                model, choice, trials = select_fit(x, target.reshape(n, 64), groups, domains, train, kind)
                prediction[test] = model.predict(x[test]).reshape(-1, 8, 8)
                path = args.output / f"{name}_fold{fold}.npz"
                model.save(path)
                reload_error = float(np.max(np.abs(model.predict(x[test]) - ShapeRegressor.load(path).predict(x[test]))))
                if reload_error != 0:
                    raise ValueError("Checkpoint replay mismatch")
                fitting_records.append({"method": name, "fold": fold, "training_groups": sorted(set(groups[train])),
                                        "test_groups": sorted(set(groups[test])), "choice": choice, "trials": trials,
                                        "reload_error": reload_error, "source_fit": fold == len(outer)})
            predictions[name] = prediction
            print(json.dumps({"completed_fitted_family": name}), flush=True)
    source_scores = {name: group_score(target[source], p[source], groups[source], domains[source])
                     for name, p in predictions.items()}
    selected = min(source_scores, key=lambda name: (source_scores[name], name))
    write(args.output / "selection.json", {"method": selected, "source_scores": source_scores,
          "skov3_used_for_selection": False, "note": "Source family choice is optimistic; SKOV-3 is already exposed development"})
    reports = {}
    for domain in sorted(np.unique(domains)):
        use = domains == domain
        unit_errors = {str(g): {name: float(np.abs(p[groups == g] - target[groups == g]).mean())
                               for name, p in predictions.items()} for g in np.unique(groups[use])}
        metrics = {name: metric_set(target[use], p[use], groups[use]) for name, p in predictions.items()}
        best = min(metrics, key=lambda name: (metrics[name]["shape_mae"], name))
        comparisons = {}
        for baseline in sorted({"frozen_numerical", selected, best}):
            comparisons[baseline] = paired_summary(np.array([
                scores["fixed_boundary_hybrid"] - scores[baseline] for scores in unit_errors.values()]))
        reports[domain] = {"cases": int(use.sum()), "groups": len(unit_errors), "metrics": metrics,
                           "observed_best": best, "source_selected": selected,
                           "hybrid_minus": comparisons, "per_unit": unit_errors,
                           "leave_one_unit_out_hybrid_difference": {
                               str(g): float(np.mean([v["fixed_boundary_hybrid"] - v[best]
                                                     for key, v in unit_errors.items() if key != g]))
                               for g in unit_errors}}
    np.savez_compressed(args.output / "predictions.npz", target=target, groups=groups, domains=domains, **predictions)
    write(args.output / "fits.json", fitting_records)
    write(args.output / "kpp_prefix_parameters.json", kpp_parameters)
    summary = {"status": "complete_expanded_development_baseline_challenge", "method_count": len(predictions),
               "selected_on_source": selected, "domains": reports, "protected_confirmation": False,
               "source_family_fits": len(fitting_records), "hyperparameter_trials": sum(len(r["trials"]) for r in fitting_records)}
    write(args.output / "summary.json", summary)
    for path in (Path(__file__), Path("src/ca_jepa/shape_baselines.py"), Path("src/ca_jepa/boundary_forecast.py")):
        shutil.copy2(path, args.output / path.name)
    write(args.output / "receipt.json", {"status": summary["status"], "artifacts": {
        p.name: digest(p) for p in sorted(args.output.iterdir()) if p.is_file()}})
    print(json.dumps({"methods": len(predictions), "source_selected": selected, "domains": {
        d: {"best": r["observed_best"], "ranking": sorted([(m, v["shape_mae"]) for m, v in r["metrics"].items()], key=lambda x: x[1])}
        for d, r in reports.items()}}, indent=2))


if __name__ == "__main__":
    main()
