#!/usr/bin/env python3
"""Run only frozen numerical baselines; never trains an image model."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import yaml

from ca_jepa.cli import run_baselines, source_digest, trajectory_digest
from ca_jepa.data import assert_disjoint_groups, load_trajectories
from ca_jepa.training import json_write


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--split-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists() and any(args.output.iterdir()):
        raise SystemExit("Output directory must be new and empty")

    configuration = yaml.safe_load(args.config.read_text())
    splits = json.loads(args.split_manifest.read_text())
    assert_disjoint_groups(splits)
    required_roles = {"fit", "meta", "select", "test"}
    if not required_roles <= set(splits):
        raise SystemExit(f"Split manifest is missing roles: {sorted(required_roles-set(splits))}")
    trajectories = load_trajectories(args.dataset)
    observed = {trajectory.experiment_id for trajectory in trajectories}
    assigned = set().union(*(set(groups) for groups in splits.values()))
    if assigned != observed:
        raise SystemExit(f"Split manifest does not exactly partition dataset groups: missing={sorted(observed-assigned)}, extra={sorted(assigned-observed)}")

    args.output.mkdir(parents=True)
    protocol = {
        "status": "frozen_baseline_execution",
        "claim_boundary": "Numerical development comparison only; no image utility, biological validation or prospective evidence.",
        "configuration": configuration,
        "configuration_sha256": hashlib.sha256(args.config.read_bytes()).hexdigest(),
        "dataset_content_sha256": trajectory_digest(trajectories),
        "split_manifest": splits,
        "split_manifest_sha256": hashlib.sha256(args.split_manifest.read_bytes()).hexdigest(),
        "source_sha256": source_digest(),
    }
    json_write(args.output / "protocol.json", protocol)
    result = run_baselines(trajectories, splits, configuration, args.output)
    summary = {
        name: values["mae"]
        for name, values in result.items()
        if isinstance(values, dict) and "mae" in values
    }
    json_write(args.output / "summary.json", {"status": "complete", "test_mae": summary})
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
