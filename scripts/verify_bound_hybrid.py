#!/usr/bin/env python3
"""Replay all six exposed SKOV-3 cases through prefix-only bound issuance."""
import argparse
import json
from pathlib import Path

import numpy as np

from ca_jepa.bound_hybrid import CONTRACT, digest, issue_batch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    cache = Path("results/baseline_challenge_cache_20261201")
    cache_receipt = json.loads((cache / "receipt.json").read_text())
    for name in ("cache.npz", "cases.json"):
        if digest(cache / name) != cache_receipt["artifacts"][name]:
            raise ValueError("Changed development cache")
    cases = json.loads((cache / "cases.json").read_text())
    manifest = {"schema_version": 1, "contract": CONTRACT, "cases": []}
    with np.load(cache / "cache.npz", allow_pickle=False) as data:
        selected = np.flatnonzero(data["domains"] == "SKOV3")
        targets = data["target"][selected]
        numerical = data["numerical"][selected]
        for index in selected:
            path = args.output / f"prefix_{index:03d}.npz"
            np.savez_compressed(path, **{key: data[key][index] for key in ("masks", "areas", "times", "future")})
            manifest["cases"].append({"case_id": cases[index]["case"], "input_path": path.name,
                                      "input_sha256": digest(path)})
    path = args.output / "manifest.json"
    path.write_text(json.dumps(manifest, indent=2) + "\n")
    receipt = issue_batch(path, Path("results/future_shape_candidate_20261127"), args.output / "issued")
    if not receipt["complete"] or len(receipt["cases"]) != 6:
        raise ValueError("Replay did not issue all six cases")
    replay_numeric = np.asarray([row["predictions"]["numerical"] for row in receipt["cases"]])
    replay_hybrid = np.asarray([row["predictions"]["hybrid"] for row in receipt["cases"]])
    # The reference comparison is outside issuance; target arrays never enter its manifest.
    historical = Path("results/boundary_hybrid_20261201")
    old_receipt = json.loads((historical / "receipt.json").read_text())
    name = "SKOV3_predictions.npz"
    if digest(historical / name) != old_receipt["artifacts"][name]:
        raise ValueError("Changed historical hybrid predictions")
    with np.load(historical / name, allow_pickle=False) as old:
        np.testing.assert_array_equal(targets, old["target"])
        np.testing.assert_allclose(replay_hybrid, old["hybrid"], rtol=0, atol=1e-12)
        hybrid_error = float(np.max(np.abs(replay_hybrid - old["hybrid"])))
    np.testing.assert_allclose(replay_numeric, numerical, rtol=0, atol=1e-12)
    report = {"status": "passed", "cases": 6, "comparison_atol": 1e-12,
              "maximum_numerical_error": float(np.max(np.abs(replay_numeric - numerical))),
              "maximum_hybrid_error": hybrid_error,
              "replayed_hybrid_mae": float(np.abs(replay_hybrid - targets).mean()),
              "new_efficacy_evidence": False, "protected_confirmation": False,
              "source_sha256": digest(Path(__file__)),
              "input_manifest_sha256": digest(path),
              "issued_receipt_sha256": digest(args.output / "issued/receipt.json")}
    (args.output / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
