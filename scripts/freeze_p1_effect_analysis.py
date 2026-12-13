#!/usr/bin/env python3
"""Freeze the exact P1.07 parent-level development analysis."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
P1_PROTOCOL = ROOT / "results/conference_ready_20261207/P1/protocol_v8/p1_protocol.json"
P1_UNITS = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/biological_units.json"
MATRIX_RUNNER = ROOT / "scripts/run_p1_matrix.py"
BASELINE_PROTOCOL = ROOT / "results/conference_ready_20261207/P1/baseline_protocol_v1/p1_baselines.json"
BASELINE_RUNNER = ROOT / "scripts/run_p1_baselines.py"
INTERVENTION_PROTOCOL = ROOT / "results/conference_ready_20261207/P1/intervention_protocol_v1/p1_interventions.json"
INTERVENTION_RUNNER = ROOT / "scripts/run_p1_interventions.py"
ANALYSIS_RUNNER = ROOT / "scripts/run_p1_effect_analysis.py"
DEFAULT_OUTPUT = ROOT / "results/conference_ready_20261207/P1/analysis_protocol_v1"


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_sha256(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def freeze(output: Path) -> dict[str, Any]:
    p1 = json.loads(P1_PROTOCOL.read_text(encoding="utf-8"))
    baselines = json.loads(BASELINE_PROTOCOL.read_text(encoding="utf-8"))
    interventions = json.loads(INTERVENTION_PROTOCOL.read_text(encoding="utf-8"))
    if len(p1.get("slots", [])) != 125 or p1.get("status") != "frozen_not_dispatched":
        raise ValueError("P1 protocol v8 is not the frozen 125-slot design")
    if baselines.get("status") != "frozen_not_dispatched":
        raise ValueError("P1 baseline protocol is not frozen")
    if interventions.get("status") != "frozen_not_dispatched":
        raise ValueError("P1 intervention protocol is not frozen")

    protocol: dict[str, Any] = {
        "schema_version": 1,
        "project": "P1",
        "task": "P1.07",
        "revision": 1,
        "status": "frozen_not_executed",
        "frozen_date": "2026-12-13",
        "dependencies": [
            "P1.05 all 125 learned slots",
            "P1.05 all four baseline families across five outer folds",
            "P1.06 all 750 intervention evaluations",
        ],
        "claim_boundary": (
            "Parent-level exposed-source development analysis only. It cannot establish "
            "independent replication, cross-laboratory transfer, protected confirmation, "
            "causal image attribution, or deployment efficacy."
        ),
        "bindings": {
            "p1_protocol_sha256": file_sha256(P1_PROTOCOL),
            "p1_units_sha256": file_sha256(P1_UNITS),
            "matrix_runner_sha256": file_sha256(MATRIX_RUNNER),
            "baseline_protocol_sha256": file_sha256(BASELINE_PROTOCOL),
            "baseline_runner_sha256": file_sha256(BASELINE_RUNNER),
            "intervention_protocol_sha256": file_sha256(INTERVENTION_PROTOCOL),
            "intervention_runner_sha256": file_sha256(INTERVENTION_RUNNER),
            "analysis_runner_sha256": file_sha256(ANALYSIS_RUNNER),
            "freeze_script_sha256": file_sha256(Path(__file__)),
        },
        "primary": {
            "question": (
                "Does the bounded temporal causal image model reduce parent-balanced absolute "
                "wound-area error versus the separately fitted bounded numerical anchor?"
            ),
            "candidate": "bounded_temporal_ca_jepa",
            "comparator": "bounded_numerical",
            "endpoint": "absolute wound-area error",
            "contrast": "candidate minus comparator; negative favors candidate",
            "analysis_unit": "biological parent",
            "within_parent_aggregation": "equal mean over eligible horizons and five paired seeds",
            "seed_role": "optimization repeat within parent, never an independent replicate",
        },
        "failure_rule": {
            "all_declared_attempts_count": True,
            "any_eligible_candidate_or_comparator_failure": (
                "primary completeness fails and decision retains numerical; accepted-case analysis cannot rescue it"
            ),
            "missing_target": "excluded only by the frozen target mask",
            "missing_parent_effect": "primary completeness fails",
        },
        "bootstrap": {
            "method": "percentile cluster bootstrap over 31 biological parents",
            "repetitions": 10000,
            "seed": 271828,
            "interval": 0.95,
            "resampled_object": "complete parent-level paired effects",
        },
        "practical_margin": {
            "value": None,
            "reason": ("No independent pilot/domain-relevance margin exists; historical 0.01 is not inherited."),
            "consequence": "P1.07 cannot authorize promotion even if its development interval is favorable",
        },
        "intervention_gate": {
            "candidate_arm": "bounded_temporal_ca_jepa",
            "required_conditions": ["missing_image", "image_shuffled"],
            "effect": "condition absolute error minus clean absolute error; positive means image disruption harms",
            "pass": "both complete 95% parent-bootstrap intervals have lower bound greater than zero",
            "failure": "image-utility hypothesis is falsified for this architecture",
        },
        "decision_rules_in_order": [
            "incomplete primary -> retain_numerical_incomplete",
            "primary interval lower bound > 0 -> retain_numerical_harm",
            "primary interval upper bound >= 0 -> retain_numerical_inconclusive",
            "incomplete required interventions -> retain_numerical_incomplete_intervention_gate",
            "required intervention lower bound <= 0 -> retain_numerical_image_utility_falsified",
            "otherwise -> development_signal_no_promotion_margin",
        ],
        "default_after_analysis": "bounded_numerical",
        "promotion_allowed": False,
        "secondary": {
            "hierarchy": "descriptive/exploratory; no secondary result can rescue the primary",
            "absolute_performance": "parent-balanced MAE for all five learned and four baseline families",
            "learned_metrics": [
                "NLL",
                "CRPS",
                "90 percent coverage",
                "90 percent interval width",
                "horizon-specific MAE",
            ],
            "crps_method": "midpoint quantile-loss integral using the retained exact hurdle mixture",
            "crps_quantile_midpoints": 1000,
            "paired_harm": "number of parents with candidate-minus-comparator MAE greater than zero and worst effect",
            "interventions": interventions["interventions"],
            "cell_line_treatment": "descriptive mean primary effect and parent count",
            "laboratory_contrast": "unavailable because all 31 admitted parents come from one source laboratory",
            "multiplicity_adjustment": None,
        },
        "integrity": {
            "cached_artifacts_hash_revalidated": True,
            "analysis_output_overwrite_allowed": False,
            "model_refit_allowed": False,
            "model_selection_allowed": False,
            "outcome_driven_protocol_change_allowed": False,
        },
        "analysis_started_during_freeze": False,
    }
    protocol["protocol_content_sha256"] = canonical_sha256(protocol)
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite frozen P1.07 protocol: {output}")
    output.mkdir(parents=True)
    protocol_path = output / "p1_analysis.json"
    protocol_path.write_text(json.dumps(protocol, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    receipt = {
        "schema_version": 1,
        "task": "P1.07",
        "status": "passed",
        "protocol_path": str(protocol_path.relative_to(ROOT)),
        "protocol_file_sha256": file_sha256(protocol_path),
        "protocol_content_sha256": protocol["protocol_content_sha256"],
        "bootstrap_repetitions": 10000,
        "bootstrap_seed": 271828,
        "practical_margin": None,
        "promotion_allowed": False,
        "analysis_started": False,
        "outcomes_opened_during_freeze": False,
        "claim_boundary": protocol["claim_boundary"],
    }
    (output / "receipt.json").write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return receipt


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    print(json.dumps(freeze(args.output.resolve()), indent=2))


if __name__ == "__main__":
    main()
