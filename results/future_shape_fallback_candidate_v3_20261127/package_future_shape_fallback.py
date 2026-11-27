#!/usr/bin/env python3
"""Package the fixed causal future-shape fallback and its evidence boundary."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import shutil


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write(path: Path, value) -> None:
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--external", type=Path, default=Path("results/external_shape_fallbacks_20261127"))
    parser.add_argument("--gigadb", type=Path, default=Path("results/future_shape_fallback_gigadb_20261127"))
    parser.add_argument("--skov3", type=Path, default=Path("results/skov3_future_shape_transfer_20261127"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    external = args.external.resolve()
    gigadb = args.gigadb.resolve()
    skov3 = args.skov3.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)

    external_receipt = json.loads((external / "receipt.json").read_text())
    gigadb_receipt = json.loads((gigadb / "receipt.json").read_text())
    skov3_receipt = json.loads((skov3 / "receipt.json").read_text())
    expected = {
        external: "complete_post_failure_exploratory_diagnostic",
        gigadb: "complete_reused_development_diagnostic",
        skov3: "complete_skov3_no_retuning_transfer_check",
    }
    for study, status in expected.items():
        receipt = external_receipt if study == external else gigadb_receipt if study == gigadb else skov3_receipt
        if receipt.get("status") != status:
            raise ValueError(f"Incomplete evidence package: {study}")
        for name in ["protocol.json", "summary.json", "predictions.npz"]:
            if digest(study / name) != receipt["artifacts"][name]:
                raise ValueError(f"Changed evidence artifact: {study / name}")

    external_summary = json.loads((external / "summary.json").read_text())
    gigadb_summary = json.loads((gigadb / "summary.json").read_text())
    skov3_summary = json.loads((skov3 / "summary.json").read_text())
    external_primary = external_summary["comparisons"]["exponential_scaled_last_minus_frozen_numerical"]
    gigadb_primary = gigadb_summary["comparisons"]["exponential_fallback_minus_numerical"]
    specification = {
        "name": "causal_exponential_shape_fallback_v1",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "implementation": "ca_jepa.image_residual.causal_shape_fallback",
        "mode": "exponential",
        "inputs": [
            "At least two causal coarse wound-occupancy masks",
            "Matched nonnegative wound-area measurements",
            "Strictly increasing prefix times and a future target time",
        ],
        "algorithm": (
            "Keep the last observed coarse wound support and multiply its occupancy by "
            "min(1, last_area/previous_area) raised to horizon/prefix_interval; clip to [0,1]"
        ),
        "fitted_parameters": 0,
        "default_policy": (
            "Use this fallback only as a frozen coarse-shape development candidate. Retain the learned anatomy "
            "kernel as experimental and the numerical comparator as the conservative transfer default until an "
            "untouched independent cohort supports broader use."
        ),
    }
    model_card = {
        "status": "frozen_development_candidate_with_mixed_transfer_requires_independent_confirmation",
        "task": "Forecast future 8x8 wound-gap occupancy from causal prefix masks and areas",
        "candidate": specification["name"],
        "evidence": {
            "gigadb_reused_development": {
                "movies": gigadb_summary["movies"],
                "fallback_shape_mae": gigadb_summary["metrics"]["exponential_fallback"]["shape_mae"],
                "numerical_shape_mae": gigadb_summary["metrics"]["numerical"]["shape_mae"],
                "learned_image_shape_mae": gigadb_summary["metrics"]["learned_image"]["shape_mae"],
                "fallback_minus_numerical": gigadb_primary,
            },
            "huvec_retrospective_external_transfer": {
                "series": external_summary["series"],
                "acquisition_units": external_summary["analysis_units"],
                "fallback_shape_mae": external_summary["metrics"]["exponential_scaled_last"]["shape_mae"],
                "numerical_shape_mae": external_summary["metrics"]["frozen_numerical"]["shape_mae"],
                "fallback_minus_numerical": external_primary,
            },
            "failed_learned_transfer_retained": {
                "learned_image_shape_mae": 0.094035811813368,
                "numerical_shape_mae": 0.07571800638458578,
                "result": "negative",
            },
            "skov3_no_retuning_transfer": {
                "series": skov3_summary["series"],
                "acquisition_units": skov3_summary["analysis_units"],
                "fallback_shape_mae": skov3_summary["metrics"]["fallback"]["shape_mae"],
                "numerical_shape_mae": skov3_summary["metrics"]["frozen_numerical"]["shape_mae"],
                "fallback_minus_numerical": skov3_summary["comparison"]["fallback_minus_frozen_numerical"],
                "result": "negative",
            },
        },
        "required_confirmation": {
            "practical_shape_mae_margin": 0.01,
            "complete_authoritative_independent_parents": 67,
            "recruited_at_15_percent_attrition": 79,
            "requirements": [
                "Frozen code and endpoint before outcome access",
                "Authoritative biological-parent grouping",
                "Blinded external outcome custody",
                "Report every included and excluded unit plus all failures",
            ],
        },
        "limitations": [
            "GigaDB movies are reused development acquisitions with unresolved biological parentage.",
            "HUVEC is retrospective and was previously examined for scalar-area development.",
            "Only 11 HUVEC acquisition units were available; they are not confirmed independent biological parents.",
            "The no-retuning SKOV-3 check has only six units and favors the numerical comparator.",
            "The rule requires prefix masks and does not include an automated segmenter.",
            "No clinical, biological-treatment, or scalar-area superiority claim follows.",
        ],
    }
    confirmation_template = {
        "status": "template_not_executed",
        "candidate": specification["name"],
        "primary_estimand": "Mean per-parent shape-MAE difference: fallback minus frozen numerical comparator",
        "success_threshold": "Upper two-sided 95% confidence bound below -0.01",
        "minimum_complete_independent_parents": 67,
        "target_recruitment_at_15_percent_attrition": 79,
        "grouping": "Authoritative biological parent; all fields/replicates from a parent remain together",
        "exclusions": "Only frozen technical exclusions adjudicated without outcome access",
        "secondary_metrics": ["8x8 thresholded IoU", "coarse-area MAE"],
        "mandatory_reporting": ["all failures", "missingness", "exclusions", "unit-level paired errors"],
    }
    write(output / "FALLBACK_SPEC.json", specification)
    write(output / "MODEL_CARD.json", model_card)
    write(output / "CONFIRMATION_PROTOCOL_TEMPLATE.json", confirmation_template)
    shutil.copy2(root / "src/ca_jepa/image_residual.py", output / "image_residual.py")
    shutil.copy2(__file__, output / Path(__file__).name)
    artifacts = {
        str(path.relative_to(output)): digest(path)
        for path in sorted(output.rglob("*"))
        if path.is_file()
    }
    write(output / "receipt.json", {
        "status": "verified_frozen_development_candidate_with_mixed_transfer",
        "external_evidence_receipt_sha256": digest(external / "receipt.json"),
        "gigadb_evidence_receipt_sha256": digest(gigadb / "receipt.json"),
        "skov3_evidence_receipt_sha256": digest(skov3 / "receipt.json"),
        "artifacts": artifacts,
        "claim_boundary": "Positive GigaDB/HUVEC development evidence and negative SKOV-3 transfer; untouched independent confirmation is required.",
    })
    print(json.dumps({
        "status": "verified_frozen_development_candidate_with_mixed_transfer",
        "candidate": specification["name"],
        "artifacts": len(artifacts),
    }, indent=2))


if __name__ == "__main__":
    main()
