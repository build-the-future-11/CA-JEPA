#!/usr/bin/env python3
"""Build the 20 December development manuscript from retained evidence.

This dated revision refuses changed scientific states. A later outcome requires
a newly reviewed manuscript, not silently reusing the prose in this snapshot.
No fitting, checkpoint selection, or held-out scoring occurs here.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import shutil
import statistics

ROOT = Path(__file__).resolve().parents[1]
PREVIOUS = ROOT / "manuscript/automation_20261203"
EVIDENCE = Path("results/conference_ready_20261207")
INPUTS = {
    "ledger": Path("docs/CONFERENCE_READY_EXECUTION_LEDGER_20261207.json"),
    "registry": Path("configs/conference_ready/p1_model_registry.json"),
    "parents": EVIDENCE / "P1/parent_folds_v2/receipt.json",
    "capacity": EVIDENCE / "P1/resource_admission_v1/receipt.json",
    "p1_protocol": EVIDENCE / "P1/protocol_v8/p1_protocol.json",
    "p1_interventions": EVIDENCE / "P1/intervention_protocol_v1/p1_interventions.json",
    "p1_analysis": EVIDENCE / "P1/analysis_protocol_v1/p1_analysis.json",
    "p2_protocol": EVIDENCE / "P2/protocol_v2/p2_protocol.json",
    "p4_protocol": EVIDENCE / "P4/protocol_v1/p4_protocol.json",
    "p5_protocol": EVIDENCE / "P5/architecture_protocol_v1/p5_architecture_protocol.json",
    "p6_inquiry": EVIDENCE / "P0/final_review_20261220/license_inquiry.json",
    "pretraining": EVIDENCE / "P3/kaggle_five_seed_matrix_v2/attempt_02_terminal_success.json",
    "pretraining_protocol": EVIDENCE / "P3/pretraining_five_seed_kaggle_v2/runs/seed-101/attempt-001/run/protocol.json",
    "transfer": EVIDENCE / "P3/transfer_stage1_dispatch_v2/attempt_02_terminal_failure.json",
    "transfer_validation": EVIDENCE / "P3/transfer_stage1_dispatch_v2/attempt_02_validation_v2/receipt.json",
    "verification": EVIDENCE / "P0/model_hardening_20261220/verification.json",
    "numerics": EVIDENCE / "P0/model_hardening_20261220/attempt_001.json",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def replace_once(text: str, old: str, new: str) -> str:
    require(text.count(old) == 1, f"Expected one manuscript anchor: {old[:100]}")
    return text.replace(old, new, 1)


def table(columns: str, header: str, rows: list[str]) -> str:
    return "\n".join([
        rf"\begin{{tabular}}{{{columns}}}", r"\toprule", header + r" \\",
        r"\midrule", *[row + r" \\" for row in rows], r"\bottomrule", r"\end{tabular}", "",
    ])


def build(output: Path) -> dict:
    evidence = {name: json.loads((ROOT / path).read_text()) for name, path in INPUTS.items()}
    tasks = {task["id"]: task for task in evidence["ledger"]["tasks"]}
    counts = Counter(task["status"] for task in tasks.values())
    require(counts == {"passed": 24, "planned": 49, "externally_blocked": 11, "failed": 1},
            "The dated manuscript requires a new review after ledger changes")
    for key, status in {"P1.05": "externally_blocked", "P3.03": "passed", "P3.05": "failed",
                        "P0.11": "externally_blocked", "P6.01": "externally_blocked"}.items():
        require(tasks[key]["status"] == status, f"Changed scientific state: {key}")
    pre = evidence["pretraining"]
    require(pre["status"] == "verified_complete" and pre["completed_slots"] == pre["declared_slots"] == 5,
            "Incomplete five-seed evidence")
    require([run["seed"] for run in pre["runs"]] == [101, 211, 307, 401, 503], "Changed seed set")
    scores = [run["selected_validation_balanced_mse"] for run in pre["runs"]]
    for key, value in [("mean", statistics.fmean(scores)), ("sample_standard_deviation", statistics.stdev(scores))]:
        require(math.isclose(value, pre["selected_validation_balanced_mse"][key], abs_tol=1e-12),
                f"Pretraining aggregate disagrees: {key}")
    transfer = evidence["transfer"]
    require(transfer["classification"] == "frozen_protocol_shadow_failure", "Changed failure classification")
    require(transfer["completed_shadow_fits"] == transfer["completed_final_slots"] == 0, "Unexpected completed fit")
    require(transfer["outer_test_outcomes_opened"] is False, "Unexpected outer outcome opening")
    require(transfer["policy_selection_completed"] is False, "Unexpected policy selection")
    require(evidence["transfer_validation"]["status"] == "failed_attempt_retained", "Unvalidated failure")
    require([row["completed_epochs"] for row in transfer["failed_shadow_rotations"]] == [7, 6, 6],
            "Changed failure epochs")
    capacity = evidence["capacity"]
    require(capacity["completed_final_slots"] == capacity["completed_shadow_fits"] == 0, "P1 outcome exists")
    require(evidence["parents"]["verified_parent_count"] == 31, "Changed development grouping")
    require(evidence["p2_protocol"]["declared_final_slots"] == 150, "Changed spectral design")
    require(evidence["p2_protocol"]["declared_shadow_fits"] == 450, "Changed spectral shadow count")
    require(evidence["p5_protocol"]["declared_final_slots"] == 75, "Changed architecture design")
    require(evidence["p6_inquiry"]["comments"] == [], "License inquiry requires fresh review")
    verification = evidence["verification"]
    require(verification["status"] == "passed", "Engineering checks incomplete")
    numerics = evidence["numerics"]
    require(numerics["status"] == "passed", "Numerical qualification incomplete")
    require(numerics["evidence_type"] == "synthetic_cpu_numerical_qualification_only",
            "Numerical qualification evidence type changed")
    require(not numerics["outer_test_outcomes_opened"] and not numerics["scientific_dispatch_admitted"],
            "Numerical qualification must not admit a scientific study")
    cases = numerics["training_cases"]
    expected_cases = {(capacity, policy, precision, seed)
                      for capacity, seeds in (("compact", (11, 23, 37)), ("full", (11,)))
                      for policy in ("all", "frozen", "last_two_stages")
                      for precision in ("fp32", "bf16") for seed in seeds}
    require(len(cases) == 24 and {(c["capacity"], c["encoder_policy"], c["precision"], c["seed"])
                                for c in cases} == expected_cases, "Numerical qualification matrix changed")
    require(all(c["status"] == "passed" and len(c["steps"]) == c["steps_planned"] for c in cases)
            and sum(len(c["steps"]) for c in cases) == 102, "Incomplete numerical update accounting")
    require(all(c["parameters"] == 6021391 for c in cases if c["capacity"] == "full"),
            "Full-capacity numerical qualification has changed")
    require(len(numerics["likelihood_cases"]) == 8 and all(c["first_finite"] and c["second_finite"]
            for c in numerics["likelihood_cases"]), "Likelihood derivative checks incomplete")
    require(numerics["gradient_norm_case"]["passed"], "Gradient norm qualification failed")

    output.mkdir(parents=True, exist_ok=True)
    source_files = sorted(p for p in PREVIOUS.rglob("*") if p.suffix in {".tex", ".png"})
    for source in source_files:
        destination = output / source.relative_to(PREVIOUS)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
    template = ROOT / "manuscript/templates/evidence_20261220.tex"
    shutil.copyfile(template, output / "current_evidence.tex")
    generated = output / "generated"
    (generated / "pretraining_seeds.tex").write_text(table(
        "rrrr", "Seed & Epochs & Selected epoch & Validation MSE",
        [f"{r['seed']} & {r['epochs']} & {r['selected_epoch']} & {r['selected_validation_balanced_mse']:.6f}"
         for r in pre["runs"]]))
    labels = ["Bounded numerical", "Bounded static image", "Bounded temporal image", "CNN--GRU", "Compact ConvLSTM"]
    (generated / "registered_models.tex").write_text(table(
        "lrr", "Registered arm & Total parameters & Trainable parameters",
        [f"{label} & {r['expected_parameters']:,} & {r['expected_trainable_parameters']:,}"
         for label, r in zip(labels, evidence["registry"]["learned_arms"], strict=True)]))
    names = ["Infrastructure", "Image utility", "Spectral controls", "Representation transfer",
             "Geometry", "Segmentation", "Official video models", "Confirmation", "Publication"]
    ledger_rows = []
    for number, name in enumerate(names):
        group = Counter(t["status"] for t in tasks.values() if t["project"] == f"P{number}")
        ledger_rows.append(f"P{number}: {name} & " + " & ".join(str(group[s]) for s in
                           ["passed", "planned", "externally_blocked", "failed"]))
    ledger_rows.append(r"\textbf{Total} & 24 & 49 & 11 & 1")
    (generated / "program_accounting.tex").write_text(table(
        "lrrrr", "Project & Passed & Planned & Blocked & Failed", ledger_rows))
    projection = capacity["measured_projection"]
    (generated / "current_numbers.tex").write_text("\n".join([
        rf"\newcommand{{\PretrainMean}}{{{statistics.fmean(scores):.6f}}}",
        rf"\newcommand{{\PretrainSD}}{{{statistics.stdev(scores):.6f}}}",
        rf"\newcommand{{\ShadowHours}}{{{projection['375_shadow_gpu_hours_before_contingency']:.3f}}}",
        rf"\newcommand{{\ShadowHoursContingency}}{{{projection['375_shadow_gpu_hours_with_1_25_contingency']:.3f}}}",
        rf"\newcommand{{\CurrentTests}}{{{verification['tests']['passed']}}}",
        rf"\newcommand{{\CurrentCoverage}}{{{verification['coverage']['rounded_percent']}}}", "",
    ]))

    main = (PREVIOUS / "main.tex").read_text()
    main = replace_once(main, r"\begin{document}", r"\input{generated/current_numbers.tex}" + "\n" + r"\begin{document}")
    main = replace_once(main, r"\date{3 December 2026\\\small Full development revision for author review; not submitted}",
                        r"\date{20 December 2026\\\small Consolidated development manuscript; scientific program incomplete}")
    main = replace_once(main, "We\nreport area and spatial diagnostics, annotation sensitivity, rejection bounds,\nand all seed outcomes.",
        "A subsequent five-seed, 100-epoch masked-reconstruction study completes\n"
        "with mean selected validation MSE \\PretrainMean{} (sample SD \\PretrainSD{}).\n"
        "Its first transfer slot fails on non-finite controller gradients in all\n"
        "three source-only rotations, before any outer outcome is opened. The\n"
        "500-fit forecasting matrix remains unexecuted for lack of admitted capacity.\n"
        "We report spatial diagnostics, rejection bounds, all seed outcomes, and\n"
        "the distinction between unsuccessful execution and negative efficacy.")
    grouping_start = main.index("The source authors describe replicate experiments")
    grouping_end = main.index("\n\nAs an additional sensitivity", grouping_start)
    main = main[:grouping_start] + (
        "The source paper describes independent experiments and maps all 31 movie names "
        "to cell-line/treatment conditions in Table 2 \\cite{zaritsky}. A subsequent "
        "source-to-cache audit matched every 256-pixel trajectory hash and admitted whole "
        "named experiments as development parents for the new P1 folds. Dates, plates, "
        "and well identifiers remain unavailable and are not inferred. This later "
        "admission does not retroactively make the exposed historical evaluations "
        "confirmatory, certify external HUVEC/SKOV-3 parentage, or establish a common "
        "physical clock. Earlier results retain their original acquisition grouping "
        "and analysis. All frames, windows, and horizons from a movie stay together "
        "within each split. Blocking should follow the intended generalization setting "
        "and dependence structure \\cite{roberts}."
    ) + main[grouping_end:]
    main = replace_once(main, "one pretraining initialization, and repeated outcome exposure",
                        "one pretraining initialization for the historical forecasts, and repeated outcome exposure")
    main = replace_once(main, r"\section{All raw-automation seeds}",
                        r"\clearpage" + "\n" + r"\section{All raw-automation seeds}")
    main = replace_once(main, r"\section{Interpretation and limits}",
                        r"\input{current_evidence.tex}" + "\n\n" + r"\section{Interpretation and limits}")
    main = replace_once(main, "The current local test receipt is distributed with this revision; none of these checks constitutes independent laboratory replication.",
        r"The 20 December refresh passes \CurrentTests{} tests with \CurrentCoverage{}\% aggregate statement/branch coverage; Ruff and full-package mypy pass. These checks do not constitute independent laboratory replication.")
    main = replace_once(main, "Public repository redistribution details and author declarations remain to be finalized by the author.",
        r"Code and retained development evidence are maintained at \url{https://github.com/build-the-future-11/CA-JEPA}; the working revision is reviewed in draft pull request 1. Large datasets and checkpoints retain separate access and source terms. A branch push does not establish an approved publication release; author declarations and final release review remain open.")
    main = replace_once(main, r"\begin{thebibliography}{99}",
        "The subsequent representation experiment adds five completed pretraining seeds\n"
        "but no successful transfer result. Its retained numerical failure and the\n"
        "unexecuted forecasting matrix prevent a claim that the full experimental\n"
        "program is complete. No new model is promoted by this revision.\n\n" + r"\begin{thebibliography}{99}")
    (output / "main.tex").write_text(main)
    bindings = {str(path): sha256(ROOT / path) for path in INPUTS.values()}
    for source in [*source_files, template, Path(__file__).resolve()]:
        bindings[str(source.relative_to(ROOT))] = sha256(source)
    artifact_hashes = {str(p.relative_to(output)): sha256(p) for p in sorted(output.rglob("*"))
                       if p.suffix in {".tex", ".png"}}
    result = {"schema_version": 1, "status": "generated_development_manuscript",
              "date": "2026-12-20", "input_sha256": bindings, "output_sha256": artifact_hashes,
              "ledger_counts": dict(counts), "scientific_program_complete": False,
              "new_fits_executed_by_build": 0, "outer_outcomes_opened_by_build": False,
              "synthetic_numerical_configurations": len(cases), "synthetic_paired_updates": 102}
    (output / "evidence_bindings.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "manuscript/evidence_20261220")
    args = parser.parse_args()
    result = build(args.output)
    print(json.dumps({key: result[key] for key in ["status", "ledger_counts", "scientific_program_complete"]}))


if __name__ == "__main__":
    main()
