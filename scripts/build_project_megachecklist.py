#!/usr/bin/env python3
"""Generate the evidence-linked project checklist; never infer scientific completion."""
import json
from collections import Counter
from pathlib import Path

from ca_jepa.work_ledger import audit_ledger


def main():
    items = []
    section = ""

    def add(identifier, status, priority, task, criterion, evidence="", depends=""):
        items.append(dict(id=identifier, section=section, status=status, priority=priority,
                          task=task, completion_criterion=criterion, evidence=evidence, depends_on=depends))

    report = "results/research_closeout_20261201/REPORT.md"
    audit = "results/research_closeout_20261201/challenge_audit.json"
    cache = "results/baseline_challenge_cache_20261201/receipt.json"
    baseline = "results/baseline_challenge_20261201/summary.json"
    neural = "results/neural_shape_challenge_20261201/summary.json"
    raw = "results/raw_image_bridge_20261201/summary.json"
    v4 = "results/scratch_segmenter_v4_resolution_20261201/receipt.json"
    future = "docs/CONFIRMATION_MEGACHECKLIST_20261129.md"
    section = "A. Scope, decisions, and success criteria"
    add("A01", "DONE", "P0", "Define the forecast endpoint", "Future 8x8 wound-gap occupancy; acquisition-balanced MAE for development.", report)
    add("A02", "DONE", "P0", "Separate area, shape, and segmentation claims", "Metrics and conclusions identify the task and cannot substitute for each other.", report)
    add("A03", "DONE", "P0", "Separate reference-mask and raw-image results", "Each result names its actual input contract.", raw)
    add("A04", "DONE", "P0", "Record the conservative default", "Numerical stays default; experimental candidates are not silently promoted.", "results/research_closeout_20261201/MODEL_STATUS.json")
    add("A05", "DONE", "P0", "Define 'strongest baseline' precisely", "Observed winner among tested methods is distinguished from global superiority.", report)
    add("A06", "DONE", "P0", "Retain negative and inconclusive evidence", "Original transfer failures, new failed comparisons, rejected cases and seeds remain accessible.", audit)
    add("A07", "OPEN", "P0", "Choose the exact intended deployment setting", "Specify cell type, treatments, laboratory, horizons, mask availability and permitted human review.")
    add("A08", "OPEN", "P0", "Fix a primary research claim for the next study", "Choose reference-mask forecasting or complete automatic forecasting before new outcomes.", depends="A07; E16")
    add("A09", "DONE", "P0", "Keep the existing practical margin explicit", "Current 0.01 margin is reported; observed SKOV-3 gain does not clear it.", "results/research_closeout_20261201/margin_power_planning.json")
    add("A10", "OPEN", "P0", "Finalize a new candidate/comparator decision", "Freeze a justified pair using development evidence, including stronger alternatives and failure policy.", depends="A07; C16; E16")
    add("A11", "DONE", "P1", "Separate software completion from research completion", "Passing tests and artifact audits do not mark independent confirmation complete.", report)

    section = "B. Data, provenance, and eligibility"
    add("B01", "DONE", "P0", "Verify the HUVEC/SKOV-3 reference archive", "Published and retained digests agree.", cache)
    add("B02", "DONE", "P0", "Verify the 3.68 GB raw-image archive", "Archive and accessed frame digests match the retained source receipt.", raw)
    add("B03", "DONE", "P0", "Verify GigaDB prefix-mask sources", "Raw ROI archives and trajectory files match retained hashes.", cache)
    add("B04", "DONE", "P0", "Deduplicate repeated GigaDB forecast rows", "Five repeated predictions map to 47 unique cases from 28 acquisitions.", "results/baseline_challenge_cache_20261201/cases.json")
    add("B05", "DONE", "P0", "Fix the current comparison population", "68 cases: GigaDB 47/28 groups, HUVEC 15/11, SKOV-3 6/6.", cache)
    add("B06", "DONE", "P0", "Retain case ordering and target identity", "All compared arrays and model families refer to the same cases and targets.", audit)
    add("B07", "DONE", "P0", "Keep all acquisition-group members together", "No fit/test acquisition overlap in new fitted model records.", audit)
    add("B08", "DONE", "P0", "Exclude SKOV-3 from new model fitting", "No SKOV-3 group appears in source fitting or source-based selection.", audit)
    add("B09", "DONE", "P0", "Expose physical-time limitations", "GigaDB acquisition indices are not relabeled as verified hours.", cache)
    add("B10", "DONE", "P0", "Expose biological-parent uncertainty", "Acquisitions and fields are not called independent biological parents.", report)
    add("B11", "EXTERNAL", "P0", "Obtain an untouched admitted cohort", "Independent owner supplies eligible data whose outcomes have not been inspected.", depends="H01")
    add("B12", "EXTERNAL", "P0", "Obtain authoritative parent/well/field mappings", "Owner attests which observations share a biological preparation.", depends="H01")
    add("B13", "EXTERNAL", "P0", "Confirm clocks and endpoint annotations", "Physical times, missing frames, reference annotations and technical exclusions are documented.", depends="B11")
    add("B14", "EXTERNAL", "P0", "Confirm permitted computational use", "Dataset-specific license, DTA and any required governance documentation are resolved.", depends="H01")
    add("B15", "EXTERNAL", "P0", "Audit new-cohort overlap", "No biological parent, acquisition, image duplicate or near-duplicate overlaps development.", depends="B11; B12")
    add("B16", "EXTERNAL", "P0", "Build complete screening and exclusion ledger", "Every screened, eligible, rejected, missing and failed new-cohort unit has a disposition.", depends="B11")
    add("B17", "DONE", "P1", "Preserve version-specific source caveats", "Version-1 frame-split scores are not imported into the version-2 comparison.", "results/research_closeout_20261201/literature.json")

    section = "C. Baseline search and comparison"
    add("C01", "DONE", "P0", "Search primary literature and official implementations", "Mechanistic, optical-flow, recurrent, CNN and transformer families are catalogued.", "results/research_closeout_20261201/literature.json")
    add("C02", "DONE", "P0", "Run empty and persistence controls", "Both are scored on exactly the same future occupancy endpoint.", baseline)
    add("C03", "DONE", "P0", "Run numerical closure curves", "Linear, exponential, logistic, damped and persistence projections are evaluated.", baseline)
    add("C04", "DONE", "P0", "Run spatial geometry baselines", "Uniform scaling, boundary erosion, front speed and local velocity rules are evaluated.", baseline)
    add("C05", "DONE", "P1", "Run optical-flow extrapolation", "TV-L1 advection is scored; translation-direction test passes.", baseline)
    add("C06", "DONE", "P1", "Run a prefix-calibrated mechanistic surrogate", "KPP occupancy approximation uses only previous-to-last observations for calibration.", "results/baseline_challenge_20261201/kpp_prefix_parameters.json")
    add("C07", "DONE", "P0", "Run training mean/median controls", "Templates are fitted within source folds, not from held-out targets.", baseline)
    add("C08", "DONE", "P0", "Run fitted numerical ridge and RBF baselines", "Inner whole-group tuning and checkpoint replay are complete.", "results/baseline_challenge_20261201/fits.json")
    add("C09", "DONE", "P0", "Run fitted image ridge and RBF baselines", "Identical group and source-selection rules are used.", "results/baseline_challenge_20261201/fits.json")
    add("C10", "DONE", "P1", "Run compact neural baselines", "ConvLSTM, temporal CNN and numerical MLP complete all 54 declared fits.", neural)
    add("C11", "DONE", "P0", "Report all 29 tested methods", "No failed or unfavorable comparator is removed from the ranking.", audit)
    add("C12", "DONE", "P0", "Identify winners separately by domain", "GigaDB erosion, HUVEC front speed, SKOV-3 damped shape are identified as observed non-hybrid winners.", audit)
    add("C13", "DONE", "P0", "Preserve source-selected and retrospective rankings", "Source-selected erosion is not replaced after seeing SKOV-3 scores.", "results/baseline_challenge_20261201/selection.json")
    add("C14", "OPEN", "P1", "Run official full-scale SimVPv2 and PredFormer comparisons", "Original implementations, matched admissible inputs, equal tuning budgets, multiple seeds and retained failures; do not call compact CNN a reproduction.", "results/research_closeout_20261201/literature.json")
    add("C15", "OPEN", "P1", "Assess an actual density-based mechanistic benchmark", "Obtain required cell-density/calibration inputs or explicitly justify its exclusion; do not call the occupancy surrogate biological parameter recovery.")
    add("C16", "OPEN", "P0", "Select the confirmation baseline for the intended domain", "Document why the chosen primary comparator is stronger or more relevant than alternatives before new outcomes.", depends="A07; C14; C15")
    add("C17", "OPEN", "P1", "Audit equal information and tuning budgets", "Publish differences in prefix length, manual labels, numerical features, parameters and compute; design a strictly matched follow-up if needed.", report)

    section = "D. Forecast-model development and training"
    add("D01", "DONE", "P0", "Implement causal boundary forecasting", "Only prefix masks, areas and observation times enter the prediction API.", "src/ca_jepa/boundary_forecast.py")
    add("D02", "DONE", "P0", "Test boundary invariants", "Closure, mass preservation, rotation symmetry, horizon validity and coarse aggregation pass.", "tests/test_boundary_forecast.py")
    add("D03", "DONE", "P0", "Retain the failed standalone SKOV-3 boundary result", "0.069655 MAE is retained against 0.068849 numerical.", "results/boundary_forecast_20261201/summary.json")
    add("D04", "DONE", "P0", "Implement the fixed equal-weight hybrid", "No SKOV-3 blend-weight search is hidden; follow-up protocol records the post-failure origin.", "results/boundary_hybrid_20261201/protocol.json")
    add("D05", "DONE", "P1", "Run mass-preserving geometry controls", "Uniform-mass and shifted-shape controls are retained with their limitations.", "results/boundary_hybrid_20261201/summary.json")
    add("D06", "DONE", "P0", "Use training-only feature normalization", "Regressor center/scale and target mean are fitted only on training groups.", "src/ca_jepa/shape_baselines.py")
    add("D07", "DONE", "P0", "Use grouped nested regression selection", "Three inner folds and five source outer folds are recorded.", "results/baseline_challenge_20261201/fits.json")
    add("D08", "DONE", "P1", "Retain neural seeds and optimization diagnostics", "Three seeds, fixed epochs, nonzero initial gradients and loss histories are saved.", "results/neural_shape_challenge_20261201/training.json")
    add("D09", "DONE", "P0", "Replay all new fitted checkpoints", "All 24 final regressor and 54 neural records have zero reload error.", audit)
    add("D10", "OPEN", "P0", "Develop a candidate robust across intended settings", "Show improvement against strong baselines without relying on a single exposed unit or selecting a domain winner after outcomes.", depends="A07; C16")
    add("D11", "OPEN", "P1", "Diagnose learned-model negative transfer", "Explain source/target failure modes using source-only features and retain any prespecified repair attempt.", neural)
    add("D12", "OPEN", "P1", "Assess sensitivity to prefix timing and missing observations", "A declared stress study reports all horizons, missing-prefix failures and compatible baselines.")

    section = "E. Segmentation and the complete raw-image pipeline"
    add("E01", "DONE", "P0", "Implement compact automatic segmentation", "CPU-capable U-Net has group splits, provenance checks and explicit negative masks.", "src/ca_jepa/segmentation.py")
    add("E02", "DONE", "P0", "Calibrate threshold and QC on HUVEC only", "SKOV-3 labels do not determine checkpoint, threshold, uncertainty or disagreement limits.", v4)
    add("E03", "DONE", "P0", "Keep rejected and failed masks explicit", "Rejected predictions do not enter the admitted-mask directory.", "scripts/segment_scratch_images.py")
    add("E04", "DONE", "P0", "Run v3 on all six raw SKOV-3 forecast cases", "All 12 required prefix frames are processed and every case has a disposition.", raw)
    add("E05", "DONE", "P0", "Record v3 completeness failure", "Two of six cases remain rejected; no accepted-only claim is promoted.", raw)
    add("E06", "DONE", "P0", "Isolate mask versus area-estimation errors", "Supplied-area and fully automatic-area arms are separately evaluated.", raw)
    add("E07", "DONE", "P0", "Report accepted-only scores with matched baselines", "Four-case conditional scores are compared only with the same four-case reference.", raw)
    add("E08", "DONE", "P0", "Report missing-case error bounds without imputation", "All-case bounds are explicitly labeled identification bounds, not actual scores.", raw)
    add("E09", "DONE", "P1", "Train the declared higher-resolution v4 repair", "16 epochs at 128 pixels finish with HUVEC-based selection and retained history.", v4)
    add("E10", "DONE", "P1", "Measure v4 segmentation transfer", "Report Dice, closed-negative specificity, coverage and all rejected images.", v4)
    v4raw = Path("results/raw_image_bridge_v4_20261201/summary.json")
    add("E11", "DONE" if v4raw.exists() else "RUNNING", "P0", "Rerun the six-case raw forecast audit with v4", "Preserve every case and compare the automatic and reference-area arms.", str(v4raw))
    add("E12", "OPEN", "P0", "Resolve automatic area calibration errors", "An admissible evaluation establishes acceptable area error and downstream forecast behavior across intended settings.", depends="E11; A07")
    raw_complete = v4raw.exists() and json.loads(v4raw.read_text())["arms"]["fully_automatic_hybrid"]["completeness_pass"]
    add("E13", "DONE" if raw_complete else "OPEN", "P0", "Resolve completeness on the current six-case pipeline", "All six development cases issue predictions under frozen v4 QC; independent future-cohort completeness remains H12.", str(v4raw), depends="E11")
    add("E14", "EXTERNAL", "P0", "Validate masks against independent prefix annotations", "New-cohort prefix masks are assessed by an independent reviewer before future outcomes are opened.", depends="B11; B14")
    add("E15", "EXTERNAL", "P0", "Freeze human-review and rejection policy", "Named reviewer, review criteria, time budget and failure handling are fixed before outcome access.", depends="E14")
    add("E16", "OPEN", "P0", "Freeze the actual complete input contract", "Specify automatic/manual masks, area measurements, QC, abstention, and whether the claim requires full automation.", depends="E12; E13; E14; E15")
    add("E17", "OPEN", "P1", "Assess imaging-domain stress", "Evaluate illumination, resolution, crop/padding, orientation and time-gap shifts without retuning on protected outcomes.")

    section = "F. Evaluation, statistics, and practical significance"
    add("F01", "DONE", "P0", "Use acquisition-balanced development metrics", "Average within acquisition before averaging across acquisitions.", audit)
    add("F02", "DONE", "P0", "Use equal-domain source selection", "GigaDB's larger group count does not dominate the selection metric.", "results/baseline_challenge_20261201/selection.json")
    add("F03", "DONE", "P0", "Recompute all method scores from saved predictions", "Independent scoring reproduces the reported MAEs.", audit)
    add("F04", "DONE", "P0", "Report per-unit wins and harms", "Hybrid versus strongest SKOV-3 baseline: two improved, four harmed.", audit)
    add("F05", "DONE", "P0", "Report uncertainty with its correct scope", "Acquisition bootstrap and sign-flip values are descriptive, not biological confirmation.", audit)
    add("F06", "DONE", "P0", "Run leave-one-unit-out sensitivity", "Removing one SKOV-3 unit can reverse the average advantage; range is retained.", audit)
    add("F07", "DONE", "P0", "Report secondary IoU and area errors", "Secondary scores cannot rescue a failed primary or completeness gate.", baseline)
    add("F08", "DONE", "P0", "Avoid unsupported multiple-comparison claims", "No retrospective winner is called a corrected significant discovery.", report)
    add("F09", "DONE", "P0", "Correct power planning for a superiority margin", "Expected advantage beyond the margin drives planning; invalid assumptions are rejected.", "src/ca_jepa/study_design.py")
    add("F10", "DONE", "P0", "Flag historical sample-size reuse", "67 complete/79 recruited is not treated as validated for the new hybrid.", "results/research_closeout_20261201/margin_power_planning.json")
    add("F11", "EXTERNAL", "P0", "Estimate independent-parent paired variation", "A separate admitted pilot provides parent-level SD; confirmation outcomes remain untouched and frame/seed variability is not substituted.", depends="B11; B12")
    add("F12", "OPEN", "P0", "Finalize effect, margin and power assumptions", "Expected gain exceeds the justified margin and the sample plan matches the frozen decision rule.", depends="A07; F11")
    add("F13", "OPEN", "P1", "Check bootstrap-rule operating characteristics", "Simulate the exact planned decision rule under realistic parent distributions and failures; report false-positive rate and power.", depends="F11; F12")
    add("F14", "EXTERNAL", "P0", "Recruit the actual required independent units", "Recruitment and complete-case counts meet the newly justified plan without hidden exclusions.", depends="F12; F13")
    add("F15", "OPEN", "P0", "Freeze multiplicity and secondary-analysis policy", "Specify primary comparator, any additional arms, adjustment and non-promotional diagnostics before confirmation.", depends="A10")

    section = "G. Bias, leakage, and scientific interpretation"
    add("G01", "DONE", "P0", "Record historical outcome exposure", "All current cohorts and post-failure choices are labeled development-only.", report)
    add("G02", "DONE", "P0", "Record known grouping uncertainty", "No acquisition filename is substituted for authoritative biological identity.", "results/research_closeout_20261201/RISK_AND_REPORTING.md")
    add("G03", "DONE", "P0", "Audit source/test fitting separation", "Saved train/test groups are disjoint for every new fit.", audit)
    add("G04", "DONE", "P0", "Keep target arrays out of inference APIs", "Prefix-only inference rejects outcome-bearing input keys.", "results/boundary_hybrid_20261201/inference_verification.json")
    add("G05", "DONE", "P0", "Retain failed and interrupted historical work", "Invalid and negative results are not overwritten by repairs.", "research_state/HANDOFF.md")
    add("G06", "DONE", "P1", "Write an adapted risk-of-bias assessment", "High selection/analysis bias and uncertain applicability are explicit.", "results/research_closeout_20261201/RISK_AND_REPORTING.md")
    add("G07", "OPEN", "P1", "Complete formal reporting assessment for final study", "Map applicable final-study reporting items to evidence and explicitly mark nonclinical/nonapplicable items.", depends="H17")
    add("G08", "OPEN", "P0", "Review novelty and incremental image benefit", "Compare image contribution against geometry, scalar dynamics and strong controls; avoid equating architecture novelty with efficacy.", depends="C16; E16")
    add("G09", "EXTERNAL", "P0", "Obtain independent scientific review", "A reviewer assesses protocol, units, controls and analysis before outcome access.", depends="F12; H06")

    section = "H. Independent confirmation and custody"
    add("H01", "EXTERNAL", "P0", "Receive a data-owner access response", "Eligibility and permitted access are actually granted, not inferred from an inquiry.", "results/research_closeout_20261201/access_recheck.json")
    add("H02", "DONE", "P0", "Recheck the three existing inquiry threads", "December 1 check finds only sent inquiries; no replies or new messages sent.", "results/research_closeout_20261201/access_recheck.json")
    add("H03", "DONE", "P0", "Prepare the custodian handoff checklist", "Input, review, custody, signing, freeze and one-shot requirements are documented.", "results/research_closeout_20261201/CUSTODIAN_REQUIREMENTS.md")
    add("H04", "EXTERNAL", "P0", "Appoint an independent outcome custodian", "Named party and real access separation are documented.", depends="H01")
    add("H05", "EXTERNAL", "P0", "Provide append-only custody storage", "Custodian-operated registry retains immutable claims and failures.", depends="H04")
    add("H06", "EXTERNAL", "P0", "Provide signed attestations and independent timestamp", "Custodian keys and timestamp service bind the protocol and sealed digest.", depends="H04; H05")
    add("H07", "DONE", "P0", "Maintain local confirmation schemas and fail-closed runner", "Manifest, predictions, outcomes, artifact binding and one-shot consumption checks exist.", future)
    add("H08", "DONE", "P0", "Verify the unready template refuses preflight", "Placeholder outcome digest is rejected without freezing or consuming outcomes.", "results/research_closeout_20261201/confirmation_preflight_expected_failure.json")
    add("H09", "EXTERNAL", "P0", "Receive a sealed outcome digest", "Custodian issues the exact digest while future outcome bytes remain unavailable to the model team.", depends="H04")
    add("H10", "EXTERNAL", "P0", "Materialize the outcome-free public manifest", "Authoritative case/parent mappings, source hashes and eligibility pass admission.", depends="B11; B12; B13; B14; B15; B16")
    add("H11", "OPEN", "P0", "Prepare the new candidate-specific protocol", "New study identity, fitted hybrid artifact requirements, strong baseline, power plan and analysis are coherent; historical protocol remains unchanged.", depends="A10; E16; F12; F15")
    add("H12", "EXTERNAL", "P0", "Issue all candidate and comparator predictions", "Every admitted case has both required forecasts or an explicit failure before outcome access.", depends="H10; H11; E16")
    add("H13", "EXTERNAL", "P0", "Pass real read-only preflight", "No placeholders, missing artifacts, incomplete predictions, overlap or unresolved grouping remain.", depends="H06; H09; H12; G09")
    add("H14", "EXTERNAL", "P0", "Freeze source, configuration, models and predictions", "Immutable protocol digest is sent to the independent custodian before opening outcomes.", depends="H13")
    add("H15", "EXTERNAL", "P0", "Evaluate the sealed cohort once", "Exact frozen digest and one-shot consumption policy are enforced, including on failure.", depends="H14")
    add("H16", "EXTERNAL", "P0", "Retain every outcome and failure disposition", "No retry with revised thresholds, exclusions, candidate or endpoint after consumption.", depends="H15")
    add("H17", "EXTERNAL", "P0", "Classify the confirmation honestly", "Supported, negative, inconclusive or failed-completeness follows the frozen rule.", depends="H15; H16")

    section = "I. Engineering, tests, and reproducibility"
    add("I01", "DONE", "P0", "Run the complete current unit/regression suite", "231 tests pass locally.", "docs/CODE_QUALITY_STATUS.md")
    add("I02", "DONE", "P0", "Meet the branch-coverage gate", "83% aggregate branch-aware coverage exceeds the repository's 80% requirement.", "docs/CODE_QUALITY_STATUS.md")
    add("I03", "DONE", "P0", "Run scoped static checks", "Source, tests and new experiment scripts pass Ruff.", "docs/CODE_QUALITY_STATUS.md")
    add("I04", "DONE", "P1", "Fix CI dependency coverage", "CI installs research extras required by optical-flow tests.", ".github/workflows/tests.yml")
    add("I05", "DONE", "P0", "Bind experiment artifacts and metrics", "Challenge audit verifies hashes, grouping, checkpoint replay and recomputed scores.", audit)
    legacy = Path("results/research_closeout_20261201/repository_audit.json")
    legacy_ok = legacy.exists() and json.loads(legacy.read_text()).get("status") == "passed"
    add("I06", "DONE" if legacy_ok else "OPEN", "P0", "Refresh the full repository integrity audit", "Current historical evidence audit passes and its prior report is preserved.", str(legacy))
    add("I07", "OPEN", "P1", "Run an independent clean-environment reproduction", "Fresh environment reproduces new source runs and inference; same-host and independent-host evidence are distinguished.")
    add("I08", "EXTERNAL", "P1", "Observe hosted CI on an authorized repository", "Real remote run and exact commit are recorded; configuration alone does not count.")
    add("I09", "DONE", "P0", "Preserve trusted checkpoint loading and input validation", "NPZ loading disallows pickle; new checkpoint replay uses weights-only loading.", "scripts/run_neural_shape_challenge.py")
    add("I10", "DONE", "P1", "Keep fresh output paths and prior evidence", "New experiments use new directories; historical studies and numerical default remain intact.", report)
    add("I11", "OPEN", "P1", "Package an independently runnable research release", "Document dependencies, source versions, dataset acquisition and all reproduction commands; verify in the target environment.", depends="I07")
    add("I12", "OPEN", "P1", "Verify a durable second copy of new artifacts", "Backup destination, hashes and restore test are recorded without assuming local duplication is independent backup.")
    add("I13", "OPEN", "P1", "Measure deployment resource behavior", "Record latency, memory, throughput and explicit failure behavior on the intended target system.", depends="A07; E16")

    section = "J. Manuscript, model card, and release"
    add("J01", "DONE", "P1", "Write the current evidence report", "All domain winners, negative transfers, raw-input failures and statistical limitations are described.", report)
    add("J02", "DONE", "P1", "Create comparison figures", "Figure is readable and labels the exposed-development scope.", "results/research_closeout_20261201/baseline_comparison.png")
    add("J03", "DONE", "P0", "Update current handoff and model status", "The stronger-baseline and raw-input limitations supersede a simple 'beats numerical' summary.", "research_state/HANDOFF.md")
    add("J04", "OPEN", "P1", "Finalize candidate and comparator model cards", "Each card includes intended use, input contract, provenance, failures, exclusions, evaluation scope and version hashes.", depends="A10; E16")
    add("J05", "OPEN", "P1", "Integrate the new development evidence into a manuscript revision", "Retain the old paper, include all new negative results, and keep development claims separate from confirmation.", depends="J04")
    add("J06", "EXTERNAL", "P0", "Add the real confirmation result to the final paper", "Only the immutable one-shot result determines confirmatory wording.", depends="H17")
    add("J07", "OPEN", "P1", "Verify final data/code availability and attribution", "Actual accessible artifacts, licenses, restrictions and source citations match the release.", depends="B14; I11")
    add("J08", "OPEN", "P1", "Render and inspect the revised PDF/source archive", "Build, figures, fonts, equations, links and reproducibility archive are checked for the actual revision.", depends="J05; J06")
    add("J09", "EXTERNAL", "P0", "Obtain author review and factual declarations", "Author verifies claims, contributions, affiliations, funding, conflicts and permissions.", depends="J08")
    add("J10", "EXTERNAL", "P0", "Obtain explicit publication/submission authorization", "User approves a concrete final package and destination.", depends="J09")
    add("J11", "EXTERNAL", "P1", "Publish or submit the approved version", "Actual remote destination/submission receipt is retained; no upload is inferred from a local build.", depends="J10")
    add("J12", "OPEN", "P1", "Archive the exact released version", "Tag/commit, model artifacts, paper, hashes and release receipt agree.", depends="J11")

    section = "K. Operating the remaining work"
    add("K01", "DONE", "P0", "Create this canonical mega-checklist", "Human-readable and machine-readable versions have stable IDs, status, priority, evidence and completion criteria.", "docs/PROJECT_MEGACHECKLIST_20261201.json")
    add("K02", "OPEN", "P0", "Assign owners and realistic dates to external gates", "Data owner, custodian, reviewer, author and execution responsibilities are named.", depends="H01; H04")
    add("K03", "OPEN", "P1", "Arrange further data-owner follow-up if needed", "Any outgoing message has explicit authorization and its send/reply receipt is recorded; no automatic emailing is implied.", depends="H02")
    add("K04", "OPEN", "P0", "Keep the ledger synchronized with evidence", "A task is marked complete only after its criterion is satisfied and its evidence is linked.")
    add("K05", "OPEN", "P0", "Close the research decision", "Report what the study establishes, what it does not, and whether to retain, revise or reject the candidate; a negative result is a valid completion.", depends="H17; J09")

    # Completion passes may add evidence without erasing the original criteria.
    # Never accept a DONE override backed only by a nonexistent path.
    override_path = Path("docs/PROJECT_MEGACHECKLIST_20261201_updates.json")
    if override_path.exists():
        updates = json.loads(override_path.read_text())
        known = {row["id"] for row in items}
        if set(updates) - known:
            raise ValueError("Unknown checklist IDs in completion updates")
        for row in items:
            update = updates.get(row["id"], {})
            if set(update) - {"status", "evidence", "progress", "owner_role", "next_action", "blocked_by", "depends_on"}:
                raise ValueError("Completion update cannot rewrite the task or criterion")
            row.update(update)
            if row["status"] == "DONE" and row["evidence"] and not Path(row["evidence"]).is_file():
                raise ValueError(f"Missing completion evidence for {row['id']}")
    additions_path = Path("docs/PROJECT_MEGACHECKLIST_20261201_additions.json")
    if additions_path.exists():
        additions = json.loads(additions_path.read_text())
        known = {row["id"] for row in items}
        for row in additions:
            if row["id"] in known:
                raise ValueError("Follow-through tasks cannot replace original checklist IDs")
            known.add(row["id"])
            items.append(row)
    counts = Counter(r["status"] for r in items)
    payload = {"date": "2026-12-01", "project": "CA-JEPA", "research_complete": False,
               "scope": "Full research-to-release checklist; completed work retained for context; outcomes not guaranteed",
               "counts": dict(counts), "items": items}
    validation = audit_ledger(payload, Path("."))
    if validation["errors"]:
        raise ValueError("Invalid checklist: " + "; ".join(validation["errors"]))
    path = Path("docs/PROJECT_MEGACHECKLIST_20261201.json")
    path.write_text(json.dumps(payload, indent=2) + "\n")
    lines = ["# CA-JEPA project mega-checklist", "", "Updated: 1 December 2026. **Research completion: not achieved.**", "",
             "This is the canonical current checklist. It supplements the older frozen-protocol checklist without rewriting historical studies.", "",
             f"**{len(items)} items:** " + "; ".join(f"{count} {status.lower()}" for status, count in sorted(counts.items())) + ".", "",
             "## Status and priority", "",
             "- **DONE**: the stated criterion has evidence; this does not imply biological efficacy.",
             "- **RUNNING**: an actual local job is still executing; completion is not yet claimed.",
             "- **OPEN**: research, implementation, review or verification remains to be done.",
             "- **EXTERNAL**: completion requires a data owner, independent custodian, reviewer, author or authorized destination.",
             "- **P0**: blocks a defensible next-study or promotion decision. **P1**: strengthens comparison, reproducibility or release readiness.", "",
             "## Current evidence", "",
             "- 29 methods compared on 68 unique forecasts from 45 acquisition groups; 54 new neural fits completed.",
             "- Strongest observed non-hybrid: GigaDB linear erosion (0.040482 MAE); HUVEC constant front speed (0.044203); SKOV-3 damped last-shape projection (0.067044).",
             "- Hybrid SKOV-3 reference-mask MAE: 0.063733. It beats the strongest baseline in only 2/6 units; uncertainty includes no benefit and leave-one-unit-out can reverse the gain.",
             "- The hybrid is worse than the strongest tested baseline on GigaDB and HUVEC. Global strongest-model status is not established.",
             "- v3 fails 2/6 raw-input cases. v4 resolves completeness (6/6), but fully automatic hybrid MAE is 0.089638 versus 0.068849 numerical using reference areas; area calibration remains open.",
             "- Current follow-through: 262 tests pass with 83.73% aggregate statement-plus-branch coverage (71.55% branches). The earlier challenge passed 231 tests. No independent confirmation, public release or submission occurred.", "",
             "The completion pass adds exact isolated-environment refits, imaging/timing stress, source-support diagnostics, model cards, a revised manuscript and a restored local research package. See [completion report](COMPLETION_PASS_20261201.md). The clean environment is on the same host; 83% coverage remains the preceding measured receipt.", "",
             "The subsequent [execution follow-through](EXECUTION_FOLLOWTHROUGH_20261201.md) adds bound batch inference, six-case replay, validated ledger generation, official-model input preparation and an external-readiness packet. These additions do not close the 49 original unfinished scientific/external tasks or imply full official-model training.", "",
             "## Execution order", "",
             "1. Resolve intended input/deployment contract, full-pipeline reliability and the strong comparator (A, C, D, E).",
             "2. Obtain admitted untouched data, authoritative parents and independent custody; finalize the margin-aware power plan (B, F, H).",
             "3. Freeze complete predictions and the exact analysis before opening outcomes; execute once (H).",
             "4. Interpret the actual result, reproduce, review and release the approved version (G, I, J).",
             "5. Keep all failed/negative outcomes and update this ledger with evidence (K).", "",
             "The current gain is below the 0.01 practical margin. More samples alone do not make that assumed effect exceed the margin; the historical 67/79 count is not automatically a valid plan for the new hybrid.", ""]
    for group in dict.fromkeys(r["section"] for r in items):
        lines += ["## " + group, "", "| ID | Status | Priority | Work | Completion criterion | Evidence / dependency |", "|---|---|---|---|---|---|"]
        for row in [r for r in items if r["section"] == group]:
            evidence = f"[Evidence](../{row['evidence']})" if row["evidence"] else ""
            if row["depends_on"]:
                evidence += ("; " if evidence else "") + "Requires " + row["depends_on"]
            lines.append(f"| {row['id']} | {row['status']} | {row['priority']} | {row['task']} | {row['completion_criterion']} | {evidence or 'No completion evidence yet'} |")
        lines.append("")
    lines += ["## Interpretation rules", "",
              "- A favorable exposed-data ranking is not independent confirmation.",
              "- Do not count frames, fields, repeated horizons or seeds as independent biological parents.",
              "- Do not discard rejected cases or change frozen rules after outcome access.",
              "- Do not claim full SimVPv2/PredFormer reproduction from compact local adaptations.",
              "- Do not claim remote CI, access, a signature, submission or publication without an actual receipt.",
              "- Negative, inconclusive and failed-completeness outcomes must remain visible.", "",
              "Machine-readable counterpart: [PROJECT_MEGACHECKLIST_20261201.json](PROJECT_MEGACHECKLIST_20261201.json).", ""]
    lines += ["## Current progress and next actions", "",
              "Completion refers to each stated task. Current development cards and PDF are complete; future confirmation choices and the final publication remain open. Owner roles below are responsibilities, not invented appointments or promised dates.", ""]
    for row in items:
        if row.get("progress") or row["status"] != "DONE":
            lines += [f"### {row['id']} — {row['task']}", "",
                      row.get("progress", "No new completion evidence in this pass."), ""]
            if row["status"] != "DONE":
                lines += [f"Owner: {row.get('owner_role', 'Unassigned')}. "
                          f"Dependency: {row.get('blocked_by', row['depends_on'] or 'Unresolved')}. "
                          f"Next: {row.get('next_action', row['completion_criterion'])}", ""]
    Path("docs/PROJECT_MEGACHECKLIST_20261201.md").write_text("\n".join(lines))
    print(json.dumps({"items": len(items), "counts": dict(counts)}, indent=2))


if __name__ == "__main__":
    main()
