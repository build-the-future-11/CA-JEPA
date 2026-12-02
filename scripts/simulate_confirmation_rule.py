#!/usr/bin/env python3
"""Hypothetical operating characteristics, never an empirical power guarantee."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.stats import t

from evaluate_external_future_shape import digest, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    specification = json.loads(Path("protocols/future_shape_confirmation_v1/specification.template.json").read_text())
    analysis = specification["analysis"]
    repetitions, experiments = analysis["bootstrap_repetitions"], 400
    margin, sd = 0.01, 0.03
    write(args.output / "protocol.json", {
        "created_utc": datetime.now(timezone.utc).isoformat(), "script_sha256": digest(Path(__file__)),
        "analysis": analysis, "experiments_per_scenario": experiments, "parents": [67, 100],
        "true_advantages": [0.0, 0.01, 0.02], "paired_sd": sd,
        "distributions": ["normal", "centered_exponential", "student_t_3"],
        "per_parent_failure": [0.0, 0.01], "failure_policy": "Any failure prevents support",
        "scope": "Hypothetical independent-parent scenarios only; empirical parent dispersion and intended candidate are unavailable",
        "production_source_sha256": digest(Path("src/ca_jepa/confirmation.py")),
    })
    rows = []
    for n in (67, 100):
        # Exact same fixed-seed indices as production choice(differences, ...).
        rng = np.random.default_rng(analysis["bootstrap_seed"])
        indices = rng.choice(np.arange(n), (repetitions, n), replace=True)
        counts = np.zeros((repetitions, n), dtype=float)
        np.add.at(counts, (np.arange(repetitions)[:, None], indices), 1)
        counts /= n
        probe = np.linspace(-0.05, 0.02, n)
        if not np.allclose(counts @ probe, probe[indices].mean(1), rtol=0, atol=1e-15):
            raise AssertionError("Bootstrap matrix differs from production resampling")
        for distribution in ("normal", "centered_exponential", "student_t_3"):
            for advantage in (0.0, 0.01, 0.02):
                draw = np.random.default_rng(20261201 + n)
                if distribution == "normal":
                    noise = draw.normal(size=(n, experiments))
                elif distribution == "centered_exponential":
                    noise = draw.exponential(size=(n, experiments)) - 1
                else:
                    noise = t.rvs(3, size=(n, experiments), random_state=draw) / np.sqrt(3)
                differences = -advantage + sd * noise
                out_of_bounds = int(np.sum(np.abs(differences) > 1))
                differences = differences.clip(-1, 1)
                supported = []
                for start in range(0, experiments, 20):
                    sample_means = counts @ differences[:, start:start + 20]
                    upper = np.quantile(sample_means, 0.975, axis=0)
                    supported.extend((upper < -margin).tolist())
                for probability in (0.0, 0.01):
                    completed = draw.random((n, experiments)).min(0) >= probability
                    decisions = np.asarray(supported) & completed
                    rate = float(decisions.mean())
                    rows.append({"parents": n, "distribution": distribution, "true_advantage_before_clipping": advantage,
                        "sd_before_clipping": sd, "clipped_values": out_of_bounds, "failure_probability_per_parent": probability,
                        "support_rate": rate, "monte_carlo_se": float(np.sqrt(rate * (1 - rate) / experiments)),
                        "complete_rate": float(completed.mean()), "supported": int(decisions.sum()), "experiments": experiments})
        print(json.dumps({"parents_completed": n}), flush=True)
    write(args.output / "summary.json", {"status": "hypothetical_simulation_complete", "scenarios": rows,
        "final_power_plan": False, "warning": "Not a validated sample-size recommendation; shape, SD and failure rates are assumptions"})
    write(args.output / "receipt.json", {"artifacts": {p.name: digest(p) for p in sorted(args.output.iterdir()) if p.is_file()}})


if __name__ == "__main__":
    main()
