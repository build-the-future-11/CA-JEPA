# CA-JEPA

Snapshot: 2026-12-02. **152 source records.**

Underlying source dates: 2026-12-01. These dates are distinct from the consolidation date.

Statuses retain the source wording and date. Checked boxes mean only the stated source-reported acceptance; this consolidation did not rerun tests or scientific studies. Historical/catalog rows are not distinct verified projects. Cross-register overlap is unresolved.

[Return to the master checklist](</Volumes/PRO-BLADE/Stanford-Ben/docs/ALL_PROJECTS_MEGACHECKLIST_20261202.md>)

Source status counts: DONE: 103; EXTERNAL: 28; OPEN: 21.

## CA-JEPA — A. Scope, decisions, and success criteria

- [x] **CA:A01 · DONE** — Define the forecast endpoint
  Priority: P0; owner: Unassigned.
  Done when: Future 8x8 wound-gap occupancy; acquisition-balanced MAE for development.
  Source/evidence: [REPORT.md](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/REPORT.md>).


- [x] **CA:A02 · DONE** — Separate area, shape, and segmentation claims
  Priority: P0; owner: Unassigned.
  Done when: Metrics and conclusions identify the task and cannot substitute for each other.
  Source/evidence: [REPORT.md](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/REPORT.md>).


- [x] **CA:A03 · DONE** — Separate reference-mask and raw-image results
  Priority: P0; owner: Unassigned.
  Done when: Each result names its actual input contract.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/raw_image_bridge_20261201/summary.json>).


- [x] **CA:A04 · DONE** — Record the conservative default
  Priority: P0; owner: Unassigned.
  Done when: Numerical stays default; experimental candidates are not silently promoted.
  Source/evidence: [MODEL_STATUS.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/MODEL_STATUS.json>).


- [x] **CA:A05 · DONE** — Define 'strongest baseline' precisely
  Priority: P0; owner: Unassigned.
  Done when: Observed winner among tested methods is distinguished from global superiority.
  Source/evidence: [REPORT.md](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/REPORT.md>).


- [x] **CA:A06 · DONE** — Retain negative and inconclusive evidence
  Priority: P0; owner: Unassigned.
  Done when: Original transfer failures, new failed comparisons, rejected cases and seeds remain accessible.
  Source/evidence: [challenge_audit.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/challenge_audit.json>).


- [ ] **CA:A07 · OPEN** — Choose the exact intended deployment setting
  Priority: P0; owner: Ryan Gomez and study lead.
  Done when: Specify cell type, treatments, laboratory, horizons, mask availability and permitted human review.
  Source note / next action: Specify cell type, treatments, laboratory, horizons, mask availability and permitted human review.
  Blocker: See completion decisions; prerequisite not yet supplied
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


- [ ] **CA:A08 · OPEN** — Fix a primary research claim for the next study
  Priority: P0; owner: Ryan Gomez and study lead.
  Done when: Choose reference-mask forecasting or complete automatic forecasting before new outcomes.
  Source note / next action: Choose reference-mask forecasting or complete automatic forecasting before new outcomes.
  Blocker: A07; E16
  Dependencies (source IDs): A07; E16.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


- [x] **CA:A09 · DONE** — Keep the existing practical margin explicit
  Priority: P0; owner: Unassigned.
  Done when: Current 0.01 margin is reported; observed SKOV-3 gain does not clear it.
  Source/evidence: [margin_power_planning.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/margin_power_planning.json>).


- [ ] **CA:A10 · OPEN** — Finalize a new candidate/comparator decision
  Priority: P0; owner: Ryan Gomez and study lead.
  Done when: Freeze a justified pair using development evidence, including stronger alternatives and failure policy.
  Source note / next action: Freeze a justified pair using development evidence, including stronger alternatives and failure policy.
  Blocker: A07; C16; E16
  Dependencies (source IDs): A07; C16; E16.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


- [x] **CA:A11 · DONE** — Separate software completion from research completion
  Priority: P1; owner: Unassigned.
  Done when: Passing tests and artifact audits do not mark independent confirmation complete.
  Source/evidence: [REPORT.md](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/REPORT.md>).


## CA-JEPA — B. Data, provenance, and eligibility

- [x] **CA:B01 · DONE** — Verify the HUVEC/SKOV-3 reference archive
  Priority: P0; owner: Unassigned.
  Done when: Published and retained digests agree.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_cache_20261201/receipt.json>).


- [x] **CA:B02 · DONE** — Verify the 3.68 GB raw-image archive
  Priority: P0; owner: Unassigned.
  Done when: Archive and accessed frame digests match the retained source receipt.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/raw_image_bridge_20261201/summary.json>).


- [x] **CA:B03 · DONE** — Verify GigaDB prefix-mask sources
  Priority: P0; owner: Unassigned.
  Done when: Raw ROI archives and trajectory files match retained hashes.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_cache_20261201/receipt.json>).


- [x] **CA:B04 · DONE** — Deduplicate repeated GigaDB forecast rows
  Priority: P0; owner: Unassigned.
  Done when: Five repeated predictions map to 47 unique cases from 28 acquisitions.
  Source/evidence: [cases.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_cache_20261201/cases.json>).


- [x] **CA:B05 · DONE** — Fix the current comparison population
  Priority: P0; owner: Unassigned.
  Done when: 68 cases: GigaDB 47/28 groups, HUVEC 15/11, SKOV-3 6/6.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_cache_20261201/receipt.json>).


- [x] **CA:B06 · DONE** — Retain case ordering and target identity
  Priority: P0; owner: Unassigned.
  Done when: All compared arrays and model families refer to the same cases and targets.
  Source/evidence: [challenge_audit.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/challenge_audit.json>).


- [x] **CA:B07 · DONE** — Keep all acquisition-group members together
  Priority: P0; owner: Unassigned.
  Done when: No fit/test acquisition overlap in new fitted model records.
  Source/evidence: [challenge_audit.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/challenge_audit.json>).


- [x] **CA:B08 · DONE** — Exclude SKOV-3 from new model fitting
  Priority: P0; owner: Unassigned.
  Done when: No SKOV-3 group appears in source fitting or source-based selection.
  Source/evidence: [challenge_audit.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/challenge_audit.json>).


- [x] **CA:B09 · DONE** — Expose physical-time limitations
  Priority: P0; owner: Unassigned.
  Done when: GigaDB acquisition indices are not relabeled as verified hours.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_cache_20261201/receipt.json>).


- [x] **CA:B10 · DONE** — Expose biological-parent uncertainty
  Priority: P0; owner: Unassigned.
  Done when: Acquisitions and fields are not called independent biological parents.
  Source/evidence: [REPORT.md](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/REPORT.md>).


- [ ] **CA:B11 · EXTERNAL** — Obtain an untouched admitted cohort
  Priority: P0; owner: Data owner and admission analyst.
  Done when: Independent owner supplies eligible data whose outcomes have not been inspected.
  Source note / next action: Independent owner supplies eligible data whose outcomes have not been inspected.
  Blocker: H01
  Dependencies (source IDs): H01.


- [ ] **CA:B12 · EXTERNAL** — Obtain authoritative parent/well/field mappings
  Priority: P0; owner: Data owner and admission analyst.
  Done when: Owner attests which observations share a biological preparation.
  Source note / next action: Owner attests which observations share a biological preparation.
  Blocker: H01
  Dependencies (source IDs): H01.


- [ ] **CA:B13 · EXTERNAL** — Confirm clocks and endpoint annotations
  Priority: P0; owner: Data owner and admission analyst.
  Done when: Physical times, missing frames, reference annotations and technical exclusions are documented.
  Source note / next action: Physical times, missing frames, reference annotations and technical exclusions are documented.
  Blocker: B11
  Dependencies (source IDs): B11.


- [ ] **CA:B14 · EXTERNAL** — Confirm permitted computational use
  Priority: P0; owner: Data owner and admission analyst.
  Done when: Dataset-specific license, DTA and any required governance documentation are resolved.
  Source note / next action: Dataset-specific license, DTA and any required governance documentation are resolved.
  Blocker: H01
  Dependencies (source IDs): H01.


- [ ] **CA:B15 · EXTERNAL** — Audit new-cohort overlap
  Priority: P0; owner: Data owner and admission analyst.
  Done when: No biological parent, acquisition, image duplicate or near-duplicate overlaps development.
  Source note / next action: No biological parent, acquisition, image duplicate or near-duplicate overlaps development.
  Blocker: B11; B12
  Dependencies (source IDs): B11; B12.


- [ ] **CA:B16 · EXTERNAL** — Build complete screening and exclusion ledger
  Priority: P0; owner: Data owner and admission analyst.
  Done when: Every screened, eligible, rejected, missing and failed new-cohort unit has a disposition.
  Source note / next action: Every screened, eligible, rejected, missing and failed new-cohort unit has a disposition.
  Blocker: B11
  Dependencies (source IDs): B11.


- [x] **CA:B17 · DONE** — Preserve version-specific source caveats
  Priority: P1; owner: Unassigned.
  Done when: Version-1 frame-split scores are not imported into the version-2 comparison.
  Source/evidence: [literature.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/literature.json>).


## CA-JEPA — C. Baseline search and comparison

- [x] **CA:C01 · DONE** — Search primary literature and official implementations
  Priority: P0; owner: Unassigned.
  Done when: Mechanistic, optical-flow, recurrent, CNN and transformer families are catalogued.
  Source/evidence: [literature.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/literature.json>).


- [x] **CA:C02 · DONE** — Run empty and persistence controls
  Priority: P0; owner: Unassigned.
  Done when: Both are scored on exactly the same future occupancy endpoint.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_20261201/summary.json>).


- [x] **CA:C03 · DONE** — Run numerical closure curves
  Priority: P0; owner: Unassigned.
  Done when: Linear, exponential, logistic, damped and persistence projections are evaluated.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_20261201/summary.json>).


- [x] **CA:C04 · DONE** — Run spatial geometry baselines
  Priority: P0; owner: Unassigned.
  Done when: Uniform scaling, boundary erosion, front speed and local velocity rules are evaluated.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_20261201/summary.json>).


- [x] **CA:C05 · DONE** — Run optical-flow extrapolation
  Priority: P1; owner: Unassigned.
  Done when: TV-L1 advection is scored; translation-direction test passes.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_20261201/summary.json>).


- [x] **CA:C06 · DONE** — Run a prefix-calibrated mechanistic surrogate
  Priority: P1; owner: Unassigned.
  Done when: KPP occupancy approximation uses only previous-to-last observations for calibration.
  Source/evidence: [kpp_prefix_parameters.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_20261201/kpp_prefix_parameters.json>).


- [x] **CA:C07 · DONE** — Run training mean/median controls
  Priority: P0; owner: Unassigned.
  Done when: Templates are fitted within source folds, not from held-out targets.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_20261201/summary.json>).


- [x] **CA:C08 · DONE** — Run fitted numerical ridge and RBF baselines
  Priority: P0; owner: Unassigned.
  Done when: Inner whole-group tuning and checkpoint replay are complete.
  Source/evidence: [fits.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_20261201/fits.json>).


- [x] **CA:C09 · DONE** — Run fitted image ridge and RBF baselines
  Priority: P0; owner: Unassigned.
  Done when: Identical group and source-selection rules are used.
  Source/evidence: [fits.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_20261201/fits.json>).


- [x] **CA:C10 · DONE** — Run compact neural baselines
  Priority: P1; owner: Unassigned.
  Done when: ConvLSTM, temporal CNN and numerical MLP complete all 54 declared fits.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/neural_shape_challenge_20261201/summary.json>).


- [x] **CA:C11 · DONE** — Report all 29 tested methods
  Priority: P0; owner: Unassigned.
  Done when: No failed or unfavorable comparator is removed from the ranking.
  Source/evidence: [challenge_audit.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/challenge_audit.json>).


- [x] **CA:C12 · DONE** — Identify winners separately by domain
  Priority: P0; owner: Unassigned.
  Done when: GigaDB erosion, HUVEC front speed, SKOV-3 damped shape are identified as observed non-hybrid winners.
  Source/evidence: [challenge_audit.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/challenge_audit.json>).


- [x] **CA:C13 · DONE** — Preserve source-selected and retrospective rankings
  Priority: P0; owner: Unassigned.
  Done when: Source-selected erosion is not replaced after seeing SKOV-3 scores.
  Source/evidence: [selection.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_20261201/selection.json>).


- [ ] **CA:C14 · OPEN** — Run official full-scale SimVPv2 and PredFormer comparisons
  Priority: P1; owner: Research implementation lead.
  Done when: Original implementations, matched admissible inputs, equal tuning budgets, multiple seeds and retained failures; do not call compact CNN a reproduction.
  Source note / next action: Provide a sufficiently sized artifact destination, install pinned official dependencies in isolation, qualify one full-width fit and implement/run the 36-fit declared matrix without discarding failures.
  Blocker: Retained-checkpoint storage exceeds available volume capacity; official runtime dependencies and single-fit qualification absent
  Source/evidence: [OFFICIAL_VIDEO_BENCHMARK_PLAN_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/OFFICIAL_VIDEO_BENCHMARK_PLAN_20261201.md>).


- [x] **CA:C15 · DONE** — Assess an actual density-based mechanistic benchmark
  Priority: P1; owner: Unassigned.
  Done when: Obtain required cell-density/calibration inputs or explicitly justify its exclusion; do not call the occupancy surrogate biological parameter recovery.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


- [ ] **CA:C16 · OPEN** — Select the confirmation baseline for the intended domain
  Priority: P0; owner: Research implementation lead.
  Done when: Document why the chosen primary comparator is stronger or more relevant than alternatives before new outcomes.
  Source note / next action: Document why the chosen primary comparator is stronger or more relevant than alternatives before new outcomes.
  Blocker: A07; C14; C15
  Dependencies (source IDs): A07; C14; C15.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


- [x] **CA:C17 · DONE** — Audit equal information and tuning budgets
  Priority: P1; owner: Unassigned.
  Done when: Publish differences in prefix length, manual labels, numerical features, parameters and compute; design a strictly matched follow-up if needed.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


## CA-JEPA — D. Forecast-model development and training

- [x] **CA:D01 · DONE** — Implement causal boundary forecasting
  Priority: P0; owner: Unassigned.
  Done when: Only prefix masks, areas and observation times enter the prediction API.
  Source/evidence: [boundary_forecast.py](</Volumes/PRO-BLADE/Stanford-Ben/src/ca_jepa/boundary_forecast.py>).


- [x] **CA:D02 · DONE** — Test boundary invariants
  Priority: P0; owner: Unassigned.
  Done when: Closure, mass preservation, rotation symmetry, horizon validity and coarse aggregation pass.
  Source/evidence: [test_boundary_forecast.py](</Volumes/PRO-BLADE/Stanford-Ben/tests/test_boundary_forecast.py>).


- [x] **CA:D03 · DONE** — Retain the failed standalone SKOV-3 boundary result
  Priority: P0; owner: Unassigned.
  Done when: 0.069655 MAE is retained against 0.068849 numerical.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/boundary_forecast_20261201/summary.json>).


- [x] **CA:D04 · DONE** — Implement the fixed equal-weight hybrid
  Priority: P0; owner: Unassigned.
  Done when: No SKOV-3 blend-weight search is hidden; follow-up protocol records the post-failure origin.
  Source/evidence: [protocol.json](</Volumes/PRO-BLADE/Stanford-Ben/results/boundary_hybrid_20261201/protocol.json>).


- [x] **CA:D05 · DONE** — Run mass-preserving geometry controls
  Priority: P1; owner: Unassigned.
  Done when: Uniform-mass and shifted-shape controls are retained with their limitations.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/boundary_hybrid_20261201/summary.json>).


- [x] **CA:D06 · DONE** — Use training-only feature normalization
  Priority: P0; owner: Unassigned.
  Done when: Regressor center/scale and target mean are fitted only on training groups.
  Source/evidence: [shape_baselines.py](</Volumes/PRO-BLADE/Stanford-Ben/src/ca_jepa/shape_baselines.py>).


- [x] **CA:D07 · DONE** — Use grouped nested regression selection
  Priority: P0; owner: Unassigned.
  Done when: Three inner folds and five source outer folds are recorded.
  Source/evidence: [fits.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_20261201/fits.json>).


- [x] **CA:D08 · DONE** — Retain neural seeds and optimization diagnostics
  Priority: P1; owner: Unassigned.
  Done when: Three seeds, fixed epochs, nonzero initial gradients and loss histories are saved.
  Source/evidence: [training.json](</Volumes/PRO-BLADE/Stanford-Ben/results/neural_shape_challenge_20261201/training.json>).


- [x] **CA:D09 · DONE** — Replay all new fitted checkpoints
  Priority: P0; owner: Unassigned.
  Done when: All 24 final regressor and 54 neural records have zero reload error.
  Source/evidence: [challenge_audit.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/challenge_audit.json>).


- [ ] **CA:D10 · OPEN** — Develop a candidate robust across intended settings
  Priority: P0; owner: Research implementation lead.
  Done when: Show improvement against strong baselines without relying on a single exposed unit or selecting a domain winner after outcomes.
  Source note / next action: Show improvement against strong baselines without relying on a single exposed unit or selecting a domain winner after outcomes.
  Blocker: A07; C16
  Dependencies (source IDs): A07; C16.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


- [x] **CA:D11 · DONE** — Diagnose learned-model negative transfer
  Priority: P1; owner: Unassigned.
  Done when: Explain source/target failure modes using source-only features and retain any prespecified repair attempt.
  Source/evidence: [DEVELOPMENT_DIAGNOSTICS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/DEVELOPMENT_DIAGNOSTICS_20261201.md>).


- [x] **CA:D12 · DONE** — Assess sensitivity to prefix timing and missing observations
  Priority: P1; owner: Unassigned.
  Done when: A declared stress study reports all horizons, missing-prefix failures and compatible baselines.
  Source/evidence: [horizon_and_missing_audit.json](</Volumes/PRO-BLADE/Stanford-Ben/results/completion_pass_20261201/horizon_and_missing_audit.json>).


## CA-JEPA — E. Segmentation and the complete raw-image pipeline

- [x] **CA:E01 · DONE** — Implement compact automatic segmentation
  Priority: P0; owner: Unassigned.
  Done when: CPU-capable U-Net has group splits, provenance checks and explicit negative masks.
  Source/evidence: [segmentation.py](</Volumes/PRO-BLADE/Stanford-Ben/src/ca_jepa/segmentation.py>).


- [x] **CA:E02 · DONE** — Calibrate threshold and QC on HUVEC only
  Priority: P0; owner: Unassigned.
  Done when: SKOV-3 labels do not determine checkpoint, threshold, uncertainty or disagreement limits.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Stanford-Ben/results/scratch_segmenter_v4_resolution_20261201/receipt.json>).


- [x] **CA:E03 · DONE** — Keep rejected and failed masks explicit
  Priority: P0; owner: Unassigned.
  Done when: Rejected predictions do not enter the admitted-mask directory.
  Source/evidence: [segment_scratch_images.py](</Volumes/PRO-BLADE/Stanford-Ben/scripts/segment_scratch_images.py>).


- [x] **CA:E04 · DONE** — Run v3 on all six raw SKOV-3 forecast cases
  Priority: P0; owner: Unassigned.
  Done when: All 12 required prefix frames are processed and every case has a disposition.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/raw_image_bridge_20261201/summary.json>).


- [x] **CA:E05 · DONE** — Record v3 completeness failure
  Priority: P0; owner: Unassigned.
  Done when: Two of six cases remain rejected; no accepted-only claim is promoted.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/raw_image_bridge_20261201/summary.json>).


- [x] **CA:E06 · DONE** — Isolate mask versus area-estimation errors
  Priority: P0; owner: Unassigned.
  Done when: Supplied-area and fully automatic-area arms are separately evaluated.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/raw_image_bridge_20261201/summary.json>).


- [x] **CA:E07 · DONE** — Report accepted-only scores with matched baselines
  Priority: P0; owner: Unassigned.
  Done when: Four-case conditional scores are compared only with the same four-case reference.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/raw_image_bridge_20261201/summary.json>).


- [x] **CA:E08 · DONE** — Report missing-case error bounds without imputation
  Priority: P0; owner: Unassigned.
  Done when: All-case bounds are explicitly labeled identification bounds, not actual scores.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/raw_image_bridge_20261201/summary.json>).


- [x] **CA:E09 · DONE** — Train the declared higher-resolution v4 repair
  Priority: P1; owner: Unassigned.
  Done when: 16 epochs at 128 pixels finish with HUVEC-based selection and retained history.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Stanford-Ben/results/scratch_segmenter_v4_resolution_20261201/receipt.json>).


- [x] **CA:E10 · DONE** — Measure v4 segmentation transfer
  Priority: P1; owner: Unassigned.
  Done when: Report Dice, closed-negative specificity, coverage and all rejected images.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Stanford-Ben/results/scratch_segmenter_v4_resolution_20261201/receipt.json>).


- [x] **CA:E11 · DONE** — Rerun the six-case raw forecast audit with v4
  Priority: P0; owner: Unassigned.
  Done when: Preserve every case and compare the automatic and reference-area arms.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/raw_image_bridge_v4_20261201/summary.json>).


- [ ] **CA:E12 · OPEN** — Resolve automatic area calibration errors
  Priority: P0; owner: Imaging lead and independent reviewer.
  Done when: An admissible evaluation establishes acceptable area error and downstream forecast behavior across intended settings.
  Source note / next action: An admissible evaluation establishes acceptable area error and downstream forecast behavior across intended settings.
  Blocker: E11; A07
  Dependencies (source IDs): E11; A07.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


- [x] **CA:E13 · DONE** — Resolve completeness on the current six-case pipeline
  Priority: P0; owner: Unassigned.
  Done when: All six development cases issue predictions under frozen v4 QC; independent future-cohort completeness remains H12.
  Dependencies (source IDs): E11.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/raw_image_bridge_v4_20261201/summary.json>).


- [ ] **CA:E14 · EXTERNAL** — Validate masks against independent prefix annotations
  Priority: P0; owner: Imaging lead and independent reviewer.
  Done when: New-cohort prefix masks are assessed by an independent reviewer before future outcomes are opened.
  Source note / next action: New-cohort prefix masks are assessed by an independent reviewer before future outcomes are opened.
  Blocker: B11; B14
  Dependencies (source IDs): B11; B14.


- [ ] **CA:E15 · EXTERNAL** — Freeze human-review and rejection policy
  Priority: P0; owner: Imaging lead and independent reviewer.
  Done when: Named reviewer, review criteria, time budget and failure handling are fixed before outcome access.
  Source note / next action: Named reviewer, review criteria, time budget and failure handling are fixed before outcome access.
  Blocker: E14
  Dependencies (source IDs): E14.


- [ ] **CA:E16 · OPEN** — Freeze the actual complete input contract
  Priority: P0; owner: Imaging lead and independent reviewer.
  Done when: Specify automatic/manual masks, area measurements, QC, abstention, and whether the claim requires full automation.
  Source note / next action: Specify automatic/manual masks, area measurements, QC, abstention, and whether the claim requires full automation.
  Blocker: E12; E13; E14; E15
  Dependencies (source IDs): E12; E13; E14; E15.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


- [x] **CA:E17 · DONE** — Assess imaging-domain stress
  Priority: P1; owner: Unassigned.
  Done when: Evaluate illumination, resolution, crop/padding, orientation and time-gap shifts without retuning on protected outcomes.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Stanford-Ben/results/completion_diagnostics_20261201/receipt.json>).


## CA-JEPA — F. Evaluation, statistics, and practical significance

- [x] **CA:F01 · DONE** — Use acquisition-balanced development metrics
  Priority: P0; owner: Unassigned.
  Done when: Average within acquisition before averaging across acquisitions.
  Source/evidence: [challenge_audit.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/challenge_audit.json>).


- [x] **CA:F02 · DONE** — Use equal-domain source selection
  Priority: P0; owner: Unassigned.
  Done when: GigaDB's larger group count does not dominate the selection metric.
  Source/evidence: [selection.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_20261201/selection.json>).


- [x] **CA:F03 · DONE** — Recompute all method scores from saved predictions
  Priority: P0; owner: Unassigned.
  Done when: Independent scoring reproduces the reported MAEs.
  Source/evidence: [challenge_audit.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/challenge_audit.json>).


- [x] **CA:F04 · DONE** — Report per-unit wins and harms
  Priority: P0; owner: Unassigned.
  Done when: Hybrid versus strongest SKOV-3 baseline: two improved, four harmed.
  Source/evidence: [challenge_audit.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/challenge_audit.json>).


- [x] **CA:F05 · DONE** — Report uncertainty with its correct scope
  Priority: P0; owner: Unassigned.
  Done when: Acquisition bootstrap and sign-flip values are descriptive, not biological confirmation.
  Source/evidence: [challenge_audit.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/challenge_audit.json>).


- [x] **CA:F06 · DONE** — Run leave-one-unit-out sensitivity
  Priority: P0; owner: Unassigned.
  Done when: Removing one SKOV-3 unit can reverse the average advantage; range is retained.
  Source/evidence: [challenge_audit.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/challenge_audit.json>).


- [x] **CA:F07 · DONE** — Report secondary IoU and area errors
  Priority: P0; owner: Unassigned.
  Done when: Secondary scores cannot rescue a failed primary or completeness gate.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Stanford-Ben/results/baseline_challenge_20261201/summary.json>).


- [x] **CA:F08 · DONE** — Avoid unsupported multiple-comparison claims
  Priority: P0; owner: Unassigned.
  Done when: No retrospective winner is called a corrected significant discovery.
  Source/evidence: [REPORT.md](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/REPORT.md>).


- [x] **CA:F09 · DONE** — Correct power planning for a superiority margin
  Priority: P0; owner: Unassigned.
  Done when: Expected advantage beyond the margin drives planning; invalid assumptions are rejected.
  Source/evidence: [study_design.py](</Volumes/PRO-BLADE/Stanford-Ben/src/ca_jepa/study_design.py>).


- [x] **CA:F10 · DONE** — Flag historical sample-size reuse
  Priority: P0; owner: Unassigned.
  Done when: 67 complete/79 recruited is not treated as validated for the new hybrid.
  Source/evidence: [margin_power_planning.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/margin_power_planning.json>).


- [ ] **CA:F11 · EXTERNAL** — Estimate independent-parent paired variation
  Priority: P0; owner: Statistician and study lead.
  Done when: A separate admitted pilot provides parent-level SD; confirmation outcomes remain untouched and frame/seed variability is not substituted.
  Source note / next action: A separate admitted pilot provides parent-level SD; confirmation outcomes remain untouched and frame/seed variability is not substituted.
  Blocker: B11; B12
  Dependencies (source IDs): B11; B12.


- [ ] **CA:F12 · OPEN** — Finalize effect, margin and power assumptions
  Priority: P0; owner: Statistician and study lead.
  Done when: Expected gain exceeds the justified margin and the sample plan matches the frozen decision rule.
  Source note / next action: Expected gain exceeds the justified margin and the sample plan matches the frozen decision rule.
  Blocker: A07; F11
  Dependencies (source IDs): A07; F11.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


- [ ] **CA:F13 · OPEN** — Check bootstrap-rule operating characteristics
  Priority: P1; owner: Statistician and study lead.
  Done when: Simulate the exact planned decision rule under realistic parent distributions and failures; report false-positive rate and power.
  Source note / next action: Simulate the exact planned decision rule under realistic parent distributions and failures; report false-positive rate and power.
  Blocker: F11; F12
  Dependencies (source IDs): F11; F12.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


- [ ] **CA:F14 · EXTERNAL** — Recruit the actual required independent units
  Priority: P0; owner: Statistician and study lead.
  Done when: Recruitment and complete-case counts meet the newly justified plan without hidden exclusions.
  Source note / next action: Recruitment and complete-case counts meet the newly justified plan without hidden exclusions.
  Blocker: F12; F13
  Dependencies (source IDs): F12; F13.


- [ ] **CA:F15 · OPEN** — Freeze multiplicity and secondary-analysis policy
  Priority: P0; owner: Statistician and study lead.
  Done when: Specify primary comparator, any additional arms, adjustment and non-promotional diagnostics before confirmation.
  Source note / next action: Specify primary comparator, any additional arms, adjustment and non-promotional diagnostics before confirmation.
  Blocker: A10
  Dependencies (source IDs): A10.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


## CA-JEPA — G. Bias, leakage, and scientific interpretation

- [x] **CA:G01 · DONE** — Record historical outcome exposure
  Priority: P0; owner: Unassigned.
  Done when: All current cohorts and post-failure choices are labeled development-only.
  Source/evidence: [REPORT.md](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/REPORT.md>).


- [x] **CA:G02 · DONE** — Record known grouping uncertainty
  Priority: P0; owner: Unassigned.
  Done when: No acquisition filename is substituted for authoritative biological identity.
  Source/evidence: [RISK_AND_REPORTING.md](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/RISK_AND_REPORTING.md>).


- [x] **CA:G03 · DONE** — Audit source/test fitting separation
  Priority: P0; owner: Unassigned.
  Done when: Saved train/test groups are disjoint for every new fit.
  Source/evidence: [challenge_audit.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/challenge_audit.json>).


- [x] **CA:G04 · DONE** — Keep target arrays out of inference APIs
  Priority: P0; owner: Unassigned.
  Done when: Prefix-only inference rejects outcome-bearing input keys.
  Source/evidence: [inference_verification.json](</Volumes/PRO-BLADE/Stanford-Ben/results/boundary_hybrid_20261201/inference_verification.json>).


- [x] **CA:G05 · DONE** — Retain failed and interrupted historical work
  Priority: P0; owner: Unassigned.
  Done when: Invalid and negative results are not overwritten by repairs.
  Source/evidence: [HANDOFF.md](</Volumes/PRO-BLADE/Stanford-Ben/research_state/HANDOFF.md>).


- [x] **CA:G06 · DONE** — Write an adapted risk-of-bias assessment
  Priority: P1; owner: Unassigned.
  Done when: High selection/analysis bias and uncertain applicability are explicit.
  Source/evidence: [RISK_AND_REPORTING.md](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/RISK_AND_REPORTING.md>).


- [ ] **CA:G07 · OPEN** — Complete formal reporting assessment for final study
  Priority: P1; owner: Independent scientific reviewer.
  Done when: Map applicable final-study reporting items to evidence and explicitly mark nonclinical/nonapplicable items.
  Source note / next action: Map applicable final-study reporting items to evidence and explicitly mark nonclinical/nonapplicable items.
  Blocker: H17
  Dependencies (source IDs): H17.
  Source/evidence: [NEXT_STUDY_REVIEW_PACKET_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/NEXT_STUDY_REVIEW_PACKET_20261201.md>).


- [ ] **CA:G08 · OPEN** — Review novelty and incremental image benefit
  Priority: P0; owner: Independent scientific reviewer.
  Done when: Compare image contribution against geometry, scalar dynamics and strong controls; avoid equating architecture novelty with efficacy.
  Source note / next action: Compare image contribution against geometry, scalar dynamics and strong controls; avoid equating architecture novelty with efficacy.
  Blocker: C16; E16
  Dependencies (source IDs): C16; E16.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


- [ ] **CA:G09 · EXTERNAL** — Obtain independent scientific review
  Priority: P0; owner: Independent scientific reviewer.
  Done when: A reviewer assesses protocol, units, controls and analysis before outcome access.
  Source note / next action: A reviewer assesses protocol, units, controls and analysis before outcome access.
  Blocker: F12; H06
  Dependencies (source IDs): F12; H06.


## CA-JEPA — H. Independent confirmation and custody

- [ ] **CA:H01 · EXTERNAL** — Receive a data-owner access response
  Priority: P0; owner: Data owner and independent custodian.
  Done when: Eligibility and permitted access are actually granted, not inferred from an inquiry.
  Source note / next action: Eligibility and permitted access are actually granted, not inferred from an inquiry.
  Blocker: See completion decisions; prerequisite not yet supplied
  Source/evidence: [data_owner_reply_search.json](</Volumes/PRO-BLADE/Stanford-Ben/results/remaining_work_execution_20261201/data_owner_reply_search.json>).


- [x] **CA:H02 · DONE** — Recheck the three existing inquiry threads
  Priority: P0; owner: Unassigned.
  Done when: December 1 check finds only sent inquiries; no replies or new messages sent.
  Source/evidence: [access_recheck.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/access_recheck.json>).


- [x] **CA:H03 · DONE** — Prepare the custodian handoff checklist
  Priority: P0; owner: Unassigned.
  Done when: Input, review, custody, signing, freeze and one-shot requirements are documented.
  Source/evidence: [CUSTODIAN_REQUIREMENTS.md](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/CUSTODIAN_REQUIREMENTS.md>).


- [ ] **CA:H04 · EXTERNAL** — Appoint an independent outcome custodian
  Priority: P0; owner: Data owner and independent custodian.
  Done when: Named party and real access separation are documented.
  Source note / next action: Named party and real access separation are documented.
  Blocker: H01
  Dependencies (source IDs): H01.


- [ ] **CA:H05 · EXTERNAL** — Provide append-only custody storage
  Priority: P0; owner: Data owner and independent custodian.
  Done when: Custodian-operated registry retains immutable claims and failures.
  Source note / next action: Custodian-operated registry retains immutable claims and failures.
  Blocker: H04
  Dependencies (source IDs): H04.


- [ ] **CA:H06 · EXTERNAL** — Provide signed attestations and independent timestamp
  Priority: P0; owner: Data owner and independent custodian.
  Done when: Custodian keys and timestamp service bind the protocol and sealed digest.
  Source note / next action: Custodian keys and timestamp service bind the protocol and sealed digest.
  Blocker: H04; H05
  Dependencies (source IDs): H04; H05.


- [x] **CA:H07 · DONE** — Maintain local confirmation schemas and fail-closed runner
  Priority: P0; owner: Unassigned.
  Done when: Manifest, predictions, outcomes, artifact binding and one-shot consumption checks exist.
  Source/evidence: [CONFIRMATION_MEGACHECKLIST_20261129.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/CONFIRMATION_MEGACHECKLIST_20261129.md>).


- [x] **CA:H08 · DONE** — Verify the unready template refuses preflight
  Priority: P0; owner: Unassigned.
  Done when: Placeholder outcome digest is rejected without freezing or consuming outcomes.
  Source/evidence: [confirmation_preflight_expected_failure.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/confirmation_preflight_expected_failure.json>).


- [ ] **CA:H09 · EXTERNAL** — Receive a sealed outcome digest
  Priority: P0; owner: Data owner and independent custodian.
  Done when: Custodian issues the exact digest while future outcome bytes remain unavailable to the model team.
  Source note / next action: Custodian issues the exact digest while future outcome bytes remain unavailable to the model team.
  Blocker: H04
  Dependencies (source IDs): H04.


- [ ] **CA:H10 · EXTERNAL** — Materialize the outcome-free public manifest
  Priority: P0; owner: Data owner and independent custodian.
  Done when: Authoritative case/parent mappings, source hashes and eligibility pass admission.
  Source note / next action: Authoritative case/parent mappings, source hashes and eligibility pass admission.
  Blocker: B11; B12; B13; B14; B15; B16
  Dependencies (source IDs): B11; B12; B13; B14; B15; B16.


- [ ] **CA:H11 · OPEN** — Prepare the new candidate-specific protocol
  Priority: P0; owner: Data owner and independent custodian.
  Done when: New study identity, fitted hybrid artifact requirements, strong baseline, power plan and analysis are coherent; historical protocol remains unchanged.
  Source note / next action: New study identity, fitted hybrid artifact requirements, strong baseline, power plan and analysis are coherent; historical protocol remains unchanged.
  Blocker: A10; E16; F12; F15
  Dependencies (source IDs): A10; E16; F12; F15.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


- [ ] **CA:H12 · EXTERNAL** — Issue all candidate and comparator predictions
  Priority: P0; owner: Data owner and independent custodian.
  Done when: Every admitted case has both required forecasts or an explicit failure before outcome access.
  Source note / next action: Every admitted case has both required forecasts or an explicit failure before outcome access.
  Blocker: H10; H11; E16
  Dependencies (source IDs): H10; H11; E16.


- [ ] **CA:H13 · EXTERNAL** — Pass real read-only preflight
  Priority: P0; owner: Data owner and independent custodian.
  Done when: No placeholders, missing artifacts, incomplete predictions, overlap or unresolved grouping remain.
  Source note / next action: No placeholders, missing artifacts, incomplete predictions, overlap or unresolved grouping remain.
  Blocker: H06; H09; H12; G09
  Dependencies (source IDs): H06; H09; H12; G09.


- [ ] **CA:H14 · EXTERNAL** — Freeze source, configuration, models and predictions
  Priority: P0; owner: Data owner and independent custodian.
  Done when: Immutable protocol digest is sent to the independent custodian before opening outcomes.
  Source note / next action: Immutable protocol digest is sent to the independent custodian before opening outcomes.
  Blocker: H13
  Dependencies (source IDs): H13.


- [ ] **CA:H15 · EXTERNAL** — Evaluate the sealed cohort once
  Priority: P0; owner: Data owner and independent custodian.
  Done when: Exact frozen digest and one-shot consumption policy are enforced, including on failure.
  Source note / next action: Exact frozen digest and one-shot consumption policy are enforced, including on failure.
  Blocker: H14
  Dependencies (source IDs): H14.


- [ ] **CA:H16 · EXTERNAL** — Retain every outcome and failure disposition
  Priority: P0; owner: Data owner and independent custodian.
  Done when: No retry with revised thresholds, exclusions, candidate or endpoint after consumption.
  Source note / next action: No retry with revised thresholds, exclusions, candidate or endpoint after consumption.
  Blocker: H15
  Dependencies (source IDs): H15.


- [ ] **CA:H17 · EXTERNAL** — Classify the confirmation honestly
  Priority: P0; owner: Data owner and independent custodian.
  Done when: Supported, negative, inconclusive or failed-completeness follows the frozen rule.
  Source note / next action: Supported, negative, inconclusive or failed-completeness follows the frozen rule.
  Blocker: H15; H16
  Dependencies (source IDs): H15; H16.


## CA-JEPA — I. Engineering, tests, and reproducibility

- [x] **CA:I01 · DONE** — Run the complete current unit/regression suite
  Priority: P0; owner: Unassigned.
  Done when: 231 tests pass locally.
  Source/evidence: [CODE_QUALITY_STATUS.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/CODE_QUALITY_STATUS.md>).


- [x] **CA:I02 · DONE** — Meet the branch-coverage gate
  Priority: P0; owner: Unassigned.
  Done when: 83% aggregate branch-aware coverage exceeds the repository's 80% requirement.
  Source/evidence: [CODE_QUALITY_STATUS.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/CODE_QUALITY_STATUS.md>).


- [x] **CA:I03 · DONE** — Run scoped static checks
  Priority: P0; owner: Unassigned.
  Done when: Source, tests and new experiment scripts pass Ruff.
  Source/evidence: [CODE_QUALITY_STATUS.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/CODE_QUALITY_STATUS.md>).


- [x] **CA:I04 · DONE** — Fix CI dependency coverage
  Priority: P1; owner: Unassigned.
  Done when: CI installs research extras required by optical-flow tests.
  Source/evidence: [tests.yml](</Volumes/PRO-BLADE/Stanford-Ben/.github/workflows/tests.yml>).


- [x] **CA:I05 · DONE** — Bind experiment artifacts and metrics
  Priority: P0; owner: Unassigned.
  Done when: Challenge audit verifies hashes, grouping, checkpoint replay and recomputed scores.
  Source/evidence: [challenge_audit.json](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/challenge_audit.json>).


- [x] **CA:I06 · DONE** — Refresh the full repository integrity audit
  Priority: P0; owner: Unassigned.
  Done when: Current historical evidence audit passes and its prior report is preserved.
  Source/evidence: [repository_audit_completed.json](</Volumes/PRO-BLADE/Stanford-Ben/results/completion_pass_20261201/repository_audit_completed.json>).


- [x] **CA:I07 · DONE** — Run an independent clean-environment reproduction
  Priority: P1; owner: Unassigned.
  Done when: Fresh environment reproduces new source runs and inference; same-host and independent-host evidence are distinguished.
  Source/evidence: [reproduction.json](</Volumes/PRO-BLADE/Stanford-Ben/results/completion_pass_20261201/reproduction.json>).


- [ ] **CA:I08 · EXTERNAL** — Observe hosted CI on an authorized repository
  Priority: P1; owner: Engineering lead.
  Done when: Real remote run and exact commit are recorded; configuration alone does not count.
  Source note / next action: Real remote run and exact commit are recorded; configuration alone does not count.
  Blocker: See completion decisions; prerequisite not yet supplied
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


- [x] **CA:I09 · DONE** — Preserve trusted checkpoint loading and input validation
  Priority: P0; owner: Unassigned.
  Done when: NPZ loading disallows pickle; new checkpoint replay uses weights-only loading.
  Source/evidence: [run_neural_shape_challenge.py](</Volumes/PRO-BLADE/Stanford-Ben/scripts/run_neural_shape_challenge.py>).


- [x] **CA:I10 · DONE** — Keep fresh output paths and prior evidence
  Priority: P1; owner: Unassigned.
  Done when: New experiments use new directories; historical studies and numerical default remain intact.
  Source/evidence: [REPORT.md](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/REPORT.md>).


- [x] **CA:I11 · DONE** — Package an independently runnable research release
  Priority: P1; owner: Unassigned.
  Done when: Document dependencies, source versions, dataset acquisition and all reproduction commands; verify in the target environment.
  Dependencies (source IDs): I07.
  Source/evidence: [release_receipt.json](</Volumes/PRO-BLADE/Stanford-Ben/output/completion_20261201/release_receipt.json>).


- [ ] **CA:I12 · OPEN** — Verify a durable second copy of new artifacts
  Priority: P1; owner: Engineering lead.
  Done when: Backup destination, hashes and restore test are recorded without assuming local duplication is independent backup.
  Source note / next action: Backup destination, hashes and restore test are recorded without assuming local duplication is independent backup.
  Blocker: See completion decisions; prerequisite not yet supplied
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


- [ ] **CA:I13 · OPEN** — Measure deployment resource behavior
  Priority: P1; owner: Engineering lead.
  Done when: Record latency, memory, throughput and explicit failure behavior on the intended target system.
  Source note / next action: Record latency, memory, throughput and explicit failure behavior on the intended target system.
  Blocker: A07; E16
  Dependencies (source IDs): A07; E16.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


## CA-JEPA — J. Manuscript, model card, and release

- [x] **CA:J01 · DONE** — Write the current evidence report
  Priority: P1; owner: Unassigned.
  Done when: All domain winners, negative transfers, raw-input failures and statistical limitations are described.
  Source/evidence: [REPORT.md](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/REPORT.md>).


- [x] **CA:J02 · DONE** — Create comparison figures
  Priority: P1; owner: Unassigned.
  Done when: Figure is readable and labels the exposed-development scope.
  Source/evidence: [baseline_comparison.png](</Volumes/PRO-BLADE/Stanford-Ben/results/research_closeout_20261201/baseline_comparison.png>).


- [x] **CA:J03 · DONE** — Update current handoff and model status
  Priority: P0; owner: Unassigned.
  Done when: The stronger-baseline and raw-input limitations supersede a simple 'beats numerical' summary.
  Source/evidence: [HANDOFF.md](</Volumes/PRO-BLADE/Stanford-Ben/research_state/HANDOFF.md>).


- [x] **CA:J04 · DONE** — Finalize candidate and comparator model cards
  Priority: P1; owner: Unassigned.
  Done when: Each card includes intended use, input contract, provenance, failures, exclusions, evaluation scope and version hashes.
  Source/evidence: [MODEL_CARDS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/MODEL_CARDS_20261201.md>).


- [x] **CA:J05 · DONE** — Integrate the new development evidence into a manuscript revision
  Priority: P1; owner: Unassigned.
  Done when: Retain the old paper, include all new negative results, and keep development claims separate from confirmation.
  Dependencies (source IDs): J04.
  Source/evidence: [main.tex](</Volumes/PRO-BLADE/Stanford-Ben/manuscript/development_20261201/main.tex>).


- [ ] **CA:J06 · EXTERNAL** — Add the real confirmation result to the final paper
  Priority: P0; owner: Ryan Gomez (author).
  Done when: Only the immutable one-shot result determines confirmatory wording.
  Source note / next action: Only the immutable one-shot result determines confirmatory wording.
  Blocker: H17
  Dependencies (source IDs): H17.


- [ ] **CA:J07 · OPEN** — Verify final data/code availability and attribution
  Priority: P1; owner: Ryan Gomez (author).
  Done when: Actual accessible artifacts, licenses, restrictions and source citations match the release.
  Source note / next action: Actual accessible artifacts, licenses, restrictions and source citations match the release.
  Blocker: B14; I11
  Dependencies (source IDs): B14; I11.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


- [x] **CA:J08 · DONE** — Render and inspect the revised PDF/source archive
  Priority: P1; owner: Unassigned.
  Done when: Build, figures, fonts, equations, links and reproducibility archive are checked for the actual revision.
  Dependencies (source IDs): J05.
  Source/evidence: [release_receipt.json](</Volumes/PRO-BLADE/Stanford-Ben/output/completion_20261201/release_receipt.json>).


- [ ] **CA:J09 · EXTERNAL** — Obtain author review and factual declarations
  Priority: P0; owner: Ryan Gomez (author).
  Done when: Author verifies claims, contributions, affiliations, funding, conflicts and permissions.
  Source note / next action: Author verifies claims, contributions, affiliations, funding, conflicts and permissions.
  Blocker: J08
  Dependencies (source IDs): J08.


- [ ] **CA:J10 · EXTERNAL** — Obtain explicit publication/submission authorization
  Priority: P0; owner: Ryan Gomez (author).
  Done when: User approves a concrete final package and destination.
  Source note / next action: User approves a concrete final package and destination.
  Blocker: J09
  Dependencies (source IDs): J09.


- [ ] **CA:J11 · EXTERNAL** — Publish or submit the approved version
  Priority: P1; owner: Ryan Gomez (author).
  Done when: Actual remote destination/submission receipt is retained; no upload is inferred from a local build.
  Source note / next action: Actual remote destination/submission receipt is retained; no upload is inferred from a local build.
  Blocker: J10
  Dependencies (source IDs): J10.


- [ ] **CA:J12 · OPEN** — Archive the exact released version
  Priority: P1; owner: Ryan Gomez (author).
  Done when: Tag/commit, model artifacts, paper, hashes and release receipt agree.
  Source note / next action: Tag/commit, model artifacts, paper, hashes and release receipt agree.
  Blocker: J11
  Dependencies (source IDs): J11.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


## CA-JEPA — K. Operating the remaining work

- [x] **CA:K01 · DONE** — Create this canonical mega-checklist
  Priority: P0; owner: Unassigned.
  Done when: Human-readable and machine-readable versions have stable IDs, status, priority, evidence and completion criteria.
  Source/evidence: [PROJECT_MEGACHECKLIST_20261201.json](</Volumes/PRO-BLADE/Stanford-Ben/docs/PROJECT_MEGACHECKLIST_20261201.json>).


- [ ] **CA:K02 · OPEN** — Assign owners and realistic dates to external gates
  Priority: P0; owner: Ryan Gomez and project coordinator.
  Done when: Data owner, custodian, reviewer, author and execution responsibilities are named.
  Source note / next action: Data owner, custodian, reviewer, author and execution responsibilities are named.
  Blocker: H01; H04
  Dependencies (source IDs): H01; H04.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


- [ ] **CA:K03 · OPEN** — Arrange further data-owner follow-up if needed
  Priority: P1; owner: Ryan Gomez and project coordinator.
  Done when: Any outgoing message has explicit authorization and its send/reply receipt is recorded; no automatic emailing is implied.
  Source note / next action: Any outgoing message has explicit authorization and its send/reply receipt is recorded; no automatic emailing is implied.
  Blocker: H02
  Dependencies (source IDs): H02.
  Source/evidence: [NEXT_STUDY_REVIEW_PACKET_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/NEXT_STUDY_REVIEW_PACKET_20261201.md>).


- [x] **CA:K04 · DONE** — Keep the ledger synchronized with evidence
  Priority: P0; owner: Unassigned.
  Done when: A task is marked complete only after its criterion is satisfied and its evidence is linked.
  Source/evidence: [PROJECT_MEGACHECKLIST_20261201_updates.json](</Volumes/PRO-BLADE/Stanford-Ben/docs/PROJECT_MEGACHECKLIST_20261201_updates.json>).


- [ ] **CA:K05 · OPEN** — Close the research decision
  Priority: P0; owner: Ryan Gomez and project coordinator.
  Done when: Report what the study establishes, what it does not, and whether to retain, revise or reject the candidate; a negative result is a valid completion.
  Source note / next action: Report what the study establishes, what it does not, and whether to retain, revise or reject the candidate; a negative result is a valid completion.
  Blocker: H17; J09
  Dependencies (source IDs): H17; J09.
  Source/evidence: [COMPLETION_DECISIONS_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/COMPLETION_DECISIONS_20261201.md>).


## CA-JEPA — L. Executed engineering follow-through

- [x] **CA:L01 · DONE** — Implement receipt-bound hybrid batch issuance
  Priority: P1; owner: Unassigned.
  Done when: Frozen numerical model and anchor hashes enforced; exact historical clock, prefix-only schema, all cases and explicit failures retained.
  Source/evidence: [BOUND_HYBRID_INFERENCE.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/BOUND_HYBRID_INFERENCE.md>).


- [x] **CA:L02 · DONE** — Replay every historical SKOV-3 case through the bound command
  Priority: P1; owner: Unassigned.
  Done when: All six numerical and hybrid forecasts reproduce within declared 1e-12 tolerance; no new efficacy claim.
  Source/evidence: [verification.json](</Volumes/PRO-BLADE/Stanford-Ben/results/remaining_work_execution_20261201/bound_replay_final/verification.json>).


- [x] **CA:L03 · DONE** — Validate checklist identities, dependencies and evidence files
  Priority: P1; owner: Unassigned.
  Done when: Generator rejects duplicate IDs, unknown/cyclic dependencies, missing completion evidence and count inconsistencies; evidence hashes are retained.
  Source/evidence: [ledger_before.json](</Volumes/PRO-BLADE/Stanford-Ben/results/remaining_work_execution_20261201/ledger_before.json>).


- [x] **CA:L04 · DONE** — Prepare the official-model input adapter and group folds
  Priority: P1; owner: Unassigned.
  Done when: Pinned official sources inspected; all 68 cases encoded without future inputs; six folds pass group separation. This task does not require or claim official-model training.
  Source/evidence: [preparation.json](</Volumes/PRO-BLADE/Stanford-Ben/results/remaining_work_execution_20261201/official_benchmark_preparation/preparation.json>).


- [x] **CA:L05 · DONE** — Qualify storage admission for the full official-model matrix
  Priority: P1; owner: Unassigned.
  Done when: Document observed capacity and a source-derived lower bound; reject an infeasible matrix without fabricating training results.
  Source/evidence: [official_resource_admission.json](</Volumes/PRO-BLADE/Stanford-Ben/results/remaining_work_execution_20261201/official_resource_admission.json>).


- [x] **CA:L06 · DONE** — Prepare the next-study review and owner-input packet
  Priority: P1; owner: Unassigned.
  Done when: Map remaining scientific/external requirements to IDs, preserve null evidence, and prepare local unsent follow-ups with a scoped reply-search receipt.
  Source/evidence: [NEXT_STUDY_REVIEW_PACKET_20261201.md](</Volumes/PRO-BLADE/Stanford-Ben/docs/NEXT_STUDY_REVIEW_PACKET_20261201.md>).


- [x] **CA:L07 · DONE** — Verify the follow-through source and regression coverage
  Priority: P1; owner: Unassigned.
  Done when: Full suite and scoped lint pass; actual coverage and same-host limits recorded.
  Source/evidence: [verification.json](</Volumes/PRO-BLADE/Stanford-Ben/results/remaining_work_execution_20261201/verification.json>).

