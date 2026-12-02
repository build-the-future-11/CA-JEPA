#!/usr/bin/env python3
"""Write the evidence-led closeout, remaining-work ledger, and scientific figure."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from ca_jepa.study_design import paired_margin_sample_size
from evaluate_external_future_shape import digest, write


def main():
    out = Path("results/research_closeout_20261201")
    audit = json.loads((out / "challenge_audit.json").read_text())
    planning = {
        "status": "new_confirmation_not_ready",
        "observed_skov3_advantage_vs_strongest": -audit["domains"]["SKOV3"]["hybrid_minus_strongest"]["mean_difference"],
        "practical_margin": 0.01,
        "current_effect_exceeds_margin": False,
        "current_effect_sample_size": None,
        "reason": "The assumed current gain is below the margin; increasing n does not produce 80% power to exceed it.",
        "historical_67_parent_plan_validated_for_new_hybrid": False,
        "scenarios": [],
        "limits": "Hypothetical paired-t planning, not bootstrap-rule power or an independent biological-parent pilot",
    }
    for sd in (0.03, 0.06):
        for advantage in (0.015, 0.02, 0.03):
            planning["scenarios"].append({"assumed_sd": sd, **paired_margin_sample_size(advantage, 0.01, sd)})
    write(out / "margin_power_planning.json", planning)
    literature = [
        {"name": "Fisher-KPP wound closure", "url": "https://doi.org/10.1016/j.mbs.2014.03.009",
         "finding": "Mechanistic wound model; published limitations under activated/inhibited migration.",
         "action": "Ran prefix-calibrated occupancy surrogate; not a reproduction using measured cell density."},
        {"name": "Fisher-Kolmogorov parameter estimation", "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC4506581/",
         "finding": "Original parameter estimation uses cell-density and leading-edge measurements.",
         "action": "Identified missing density/calibration inputs; no claim of biological parameter recovery."},
        {"name": "TV-L1 optical flow implementation", "url": "https://scikit-image.org/docs/stable/api/skimage.registration.html",
         "finding": "Official coarse-to-fine image motion estimator.", "action": "Ran causal mask advection; tested translation direction."},
        {"name": "ConvLSTM", "url": "https://arxiv.org/abs/1506.04214",
         "finding": "Convolutional input/state recurrent prediction architecture.",
         "action": "Ran compact horizon-conditioned adaptation, three seeds and grouped source evaluation."},
        {"name": "SimVP", "url": "https://openaccess.thecvf.com/content/CVPR2022/html/Gao_SimVP_Simpler_Yet_Better_Video_Prediction_CVPR_2022_paper.html",
         "finding": "CNN video prediction baseline evaluated on other datasets.",
         "action": "Ran an explicitly distinct compact temporal CNN; did not claim a SimVP reproduction."},
        {"name": "SimVPv2", "url": "https://arxiv.org/abs/2211.12509",
         "finding": "Gated spatiotemporal-attention video model; generic benchmark evidence is not SKOV-3 superiority.",
         "action": "Full original implementation not executed in this small-cohort challenge."},
        {"name": "OpenSTL", "url": "https://github.com/chengtan9907/OpenSTL",
         "finding": "Official benchmark framework for multiple video predictors.",
         "action": "Identified for a future matched full-scale benchmark; no published score transplanted into our ranking."},
        {"name": "PredFormer", "url": "https://github.com/yyyujintang/PredFormer",
         "finding": "Official TMLR 2026 transformer video predictor with stronger results on other video datasets.",
         "action": "Relevant full-scale comparator; no SKOV-3 score established and no claim that our compact CNN reproduces it."},
        {"name": "HUVEC/SKOV-3 source v2", "url": "https://zenodo.org/records/21779854",
         "finding": "Version 2 uses acquisition-group partitions and documents automatic-measurement failures.",
         "action": "Kept acquired identities and explicit segmentation failures; did not import v1 frame-split scores."},
        {"name": "Prospective candidate cohort", "url": "https://zenodo.org/records/21031330",
         "finding": "Still publicly listed as restricted on 1 December 2026.",
         "action": "Access remains ungranted; no outcomes downloaded."},
        {"name": "TRIPOD+AI", "url": "https://www.bmj.com/content/385/bmj-2023-078378",
         "finding": "Reporting guidance for clinical prediction models.",
         "action": "Used relevant transparency principles; this nonclinical assay report is not certified checklist compliance."},
        {"name": "PROBAST+AI", "url": "https://www.bmj.com/content/388/bmj-2024-082505",
         "finding": "Risk-of-bias and applicability assessment for prediction models.",
         "action": "Recorded high analysis bias and uncertain applicability in this exposed, small-sample study."},
    ]
    write(out / "literature.json", {"checked_date": "2026-12-01", "sources": literature,
                                   "global_strongest_claim": "Not established by the search or experiments"})
    write(out / "access_recheck.json", {
        "checked_date": "2026-12-01", "tool": "Gmail batch_read_email_threads",
        "threads": [{"thread_id": thread, "message_count": 1, "messages": "sent inquiry only", "reply_present": False}
                    for thread in ("1a215db797acb278", "1a2166308658afda", "1a216b6d5c74179f")],
        "access_granted": False, "new_messages_sent": False,
        "scope": "Existing three inquiry threads; no claim about unrelated or newly titled email conversations"})
    completed = [
        ("D01", "Audit current model, protocol and remaining requirements", "docs/CONFIRMATION_MEGACHECKLIST_20261129.md"),
        ("D02", "Search primary baseline literature and official implementations", "literature.json"),
        ("D03", "Verify raw and retained prefix sources", "../baseline_challenge_cache_20261201/receipt.json"),
        ("D04", "Deduplicate GigaDB repeated evaluations into 47 unique forecast cases", "../baseline_challenge_cache_20261201/cases.json"),
        ("D05", "Keep whole acquisitions together and SKOV-3 out of training", "challenge_audit.json"),
        ("D06", "Evaluate simple numerical curves, persistence and closure controls", "../baseline_challenge_20261201/summary.json"),
        ("D07", "Evaluate motion, front-speed and erosion forecasts", "../baseline_challenge_20261201/summary.json"),
        ("D08", "Evaluate prefix-calibrated KPP occupancy surrogate", "../baseline_challenge_20261201/kpp_prefix_parameters.json"),
        ("D09", "Fit numerical and image ridge/RBF with grouped inner selection", "../baseline_challenge_20261201/fits.json"),
        ("D10", "Run 54 neural fits across three seeds and grouped source folds", "../neural_shape_challenge_20261201/training.json"),
        ("D11", "Preserve all models, failures, seeds and per-unit results", "challenge_audit.json"),
        ("D12", "Recompute metrics and verify 78 fitted checkpoint records", "challenge_audit.json"),
        ("D13", "Identify strongest observed baseline separately in each domain", "challenge_audit.json"),
        ("D14", "Report uncertainty and leave-one-unit-out sensitivity", "challenge_audit.json"),
        ("D15", "Evaluate all six raw-image forecast cases with frozen QC", "../raw_image_bridge_20261201/summary.json"),
        ("D16", "Separate accepted-only scores from completeness and error bounds", "../raw_image_bridge_20261201/summary.json"),
        ("D17", "Distinguish supplied-area from fully automatic-area performance", "../raw_image_bridge_20261201/summary.json"),
        ("D18", "Add margin-aware power calculation and document planning mismatch", "margin_power_planning.json"),
        ("D19", "Recheck existing data-access inquiries", "access_recheck.json"),
        ("D20", "Prepare independent-custodian input and review requirements", "CUSTODIAN_REQUIREMENTS.md"),
        ("D21", "Prepare risk-of-bias and applicability assessment", "RISK_AND_REPORTING.md"),
        ("D22", "Freeze development baseline/candidate specifications without promoting", "MODEL_STATUS.json"),
    ]
    blocked = [
        ("B01", "Obtain untouched cohort and permitted access/DTA", "Data-owner authorization; three inquiries still lack replies"),
        ("B02", "Obtain authoritative biological-parent mapping and physical clocks", "Data-owner metadata"),
        ("B03", "Measure independent-parent pilot SD and finalize new power plan", "Admitted pilot; current gain below practical margin"),
        ("B04", "Validate automatic masks on independently annotated new prefixes", "Untouched admitted images and independent annotations"),
        ("B05", "Freeze human review policy and resolve rejected prefixes", "Named independent reviewer and cohort-specific annotation access"),
        ("B06", "Establish independent custody, append-only registry, signing keys and timestamp", "Actual independent custodian infrastructure and attestation"),
        ("B07", "Issue complete predictions, freeze protocol and run confirmation once", "B01-B06; raw-image pipeline currently fails completeness"),
        ("B08", "Complete author-reviewed manuscript/release/submission", "Confirmation result, human declarations, explicit publication authorization"),
    ]
    open_work = [
        ("O01", "Improve automatic area calibration and independent mask validity", "v4 resolves six-case completeness, but automatic-area hybrid error remains unfavorable; independent mask validation is missing"),
        ("O02", "Full-scale official SimVPv2/PredFormer/other video-model reproduction", "Not run; compact adaptations do not close a global SOTA comparison"),
        ("O03", "Independent environment/hosted-CI reproduction", "All current experiments and tests run locally on the same host"),
    ]
    ledger = [{"id": key, "task": task, "status": "completed", "evidence": evidence} for key, task, evidence in completed]
    ledger += [{"id": key, "task": task, "status": "external_blocked", "reason": reason} for key, task, reason in blocked]
    ledger += [{"id": key, "task": task, "status": "open", "reason": reason} for key, task, reason in open_work]
    write(out / "WORK_LEDGER.json", {"research_complete": False, "items": ledger})
    status = {
        "date": "2026-12-01", "default": "frozen_numerical_comparator_v1",
        "candidate": "equal_weight_numerical_erosion_linear", "candidate_kind": "fitted_hybrid",
        "candidate_status": "experimental_not_promoted",
        "best_source_selected": "erosion_linear",
        "best_observed_skov3_nonhybrid": {"method": "shape_damped", "damping": 0.8,
                                         "selection_status": "retrospective_descriptive_not_independent"},
        "best_observed_huvec_nonhybrid": "constant_front_speed", "best_observed_gigadb_nonhybrid": "erosion_linear",
        "reference_mask_skov3_improvement_confirmed": False,
        "historical_v3_raw_image_completeness_pass": False,
        "current_v4_six_case_raw_image_completeness_pass": True,
        "segmentation_development_checkpoint": "results/scratch_segmenter_v4_resolution_20261201/checkpoint.pt",
        "fully_automatic_forecast_superiority_established": False,
        "practical_margin_cleared": False, "research_complete": False,
        "implementation": "src/ca_jepa/shape_baselines.py",
        "implementation_sha256": digest(Path("src/ca_jepa/shape_baselines.py")),
    }
    write(out / "MODEL_STATUS.json", status)
    lines = ["# Research completion ledger — 1 December 2026", "", "Research is not complete. Evidence and ownership for every remaining gate are explicit.", "",
             "| ID | Task | Status | Evidence / blocker |", "|---|---|---|---|"]
    lines += [f"| {r['id']} | {r['task']} | {r['status']} | {r.get('evidence', r.get('reason'))} |" for r in ledger]
    (out / "WORK_LEDGER.md").write_text("\n".join(lines) + "\n")
    fig, axes = plt.subplots(1, 3, figsize=(15, 5), layout="constrained")
    for ax, domain in zip(axes, ("GigaDB", "HUVEC", "SKOV3")):
        ranking = audit["domains"][domain]["ranking"][:8]
        names = [r[0].replace("_", " ") for r in ranking]
        values = [r[1] for r in ranking]
        colors = ["#dc6840" if r[0] == "fixed_boundary_hybrid" else "#356a96" for r in ranking]
        ax.barh(names, values, color=colors)
        ax.invert_yaxis()
        ax.set_title(domain + " — best 8 of 29")
        ax.set_xlabel("Shape MAE (lower is better)")
        ax.grid(axis="x", alpha=0.2)
    fig.suptitle("Exposed development results; rankings do not establish independent superiority", fontsize=13)
    fig.savefig(out / "baseline_comparison.png", dpi=170)
    plt.close(fig)
    print(json.dumps({"completed": len(completed), "external_blocked": len(blocked), "open": len(open_work)}))


if __name__ == "__main__":
    main()
