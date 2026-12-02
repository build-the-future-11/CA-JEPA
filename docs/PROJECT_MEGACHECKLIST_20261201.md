# CA-JEPA project mega-checklist

Updated: 1 December 2026. **Research completion: not achieved.**

This is the canonical current checklist. It supplements the older frozen-protocol checklist without rewriting historical studies.

**152 items:** 103 done; 28 external; 21 open.

## Status and priority

- **DONE**: the stated criterion has evidence; this does not imply biological efficacy.
- **RUNNING**: an actual local job is still executing; completion is not yet claimed.
- **OPEN**: research, implementation, review or verification remains to be done.
- **EXTERNAL**: completion requires a data owner, independent custodian, reviewer, author or authorized destination.
- **P0**: blocks a defensible next-study or promotion decision. **P1**: strengthens comparison, reproducibility or release readiness.

## Current evidence

- 29 methods compared on 68 unique forecasts from 45 acquisition groups; 54 new neural fits completed.
- Strongest observed non-hybrid: GigaDB linear erosion (0.040482 MAE); HUVEC constant front speed (0.044203); SKOV-3 damped last-shape projection (0.067044).
- Hybrid SKOV-3 reference-mask MAE: 0.063733. It beats the strongest baseline in only 2/6 units; uncertainty includes no benefit and leave-one-unit-out can reverse the gain.
- The hybrid is worse than the strongest tested baseline on GigaDB and HUVEC. Global strongest-model status is not established.
- v3 fails 2/6 raw-input cases. v4 resolves completeness (6/6), but fully automatic hybrid MAE is 0.089638 versus 0.068849 numerical using reference areas; area calibration remains open.
- Current follow-through: 262 tests pass with 83.73% aggregate statement-plus-branch coverage (71.55% branches). The earlier challenge passed 231 tests. No independent confirmation, public release or submission occurred.

The completion pass adds exact isolated-environment refits, imaging/timing stress, source-support diagnostics, model cards, a revised manuscript and a restored local research package. See [completion report](COMPLETION_PASS_20261201.md). The clean environment is on the same host; 83% coverage remains the preceding measured receipt.

The subsequent [execution follow-through](EXECUTION_FOLLOWTHROUGH_20261201.md) adds bound batch inference, six-case replay, validated ledger generation, official-model input preparation and an external-readiness packet. These additions do not close the 49 original unfinished scientific/external tasks or imply full official-model training.

## Execution order

1. Resolve intended input/deployment contract, full-pipeline reliability and the strong comparator (A, C, D, E).
2. Obtain admitted untouched data, authoritative parents and independent custody; finalize the margin-aware power plan (B, F, H).
3. Freeze complete predictions and the exact analysis before opening outcomes; execute once (H).
4. Interpret the actual result, reproduce, review and release the approved version (G, I, J).
5. Keep all failed/negative outcomes and update this ledger with evidence (K).

The current gain is below the 0.01 practical margin. More samples alone do not make that assumed effect exceed the margin; the historical 67/79 count is not automatically a valid plan for the new hybrid.

## A. Scope, decisions, and success criteria

| ID | Status | Priority | Work | Completion criterion | Evidence / dependency |
|---|---|---|---|---|---|
| A01 | DONE | P0 | Define the forecast endpoint | Future 8x8 wound-gap occupancy; acquisition-balanced MAE for development. | [Evidence](../results/research_closeout_20261201/REPORT.md) |
| A02 | DONE | P0 | Separate area, shape, and segmentation claims | Metrics and conclusions identify the task and cannot substitute for each other. | [Evidence](../results/research_closeout_20261201/REPORT.md) |
| A03 | DONE | P0 | Separate reference-mask and raw-image results | Each result names its actual input contract. | [Evidence](../results/raw_image_bridge_20261201/summary.json) |
| A04 | DONE | P0 | Record the conservative default | Numerical stays default; experimental candidates are not silently promoted. | [Evidence](../results/research_closeout_20261201/MODEL_STATUS.json) |
| A05 | DONE | P0 | Define 'strongest baseline' precisely | Observed winner among tested methods is distinguished from global superiority. | [Evidence](../results/research_closeout_20261201/REPORT.md) |
| A06 | DONE | P0 | Retain negative and inconclusive evidence | Original transfer failures, new failed comparisons, rejected cases and seeds remain accessible. | [Evidence](../results/research_closeout_20261201/challenge_audit.json) |
| A07 | OPEN | P0 | Choose the exact intended deployment setting | Specify cell type, treatments, laboratory, horizons, mask availability and permitted human review. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md) |
| A08 | OPEN | P0 | Fix a primary research claim for the next study | Choose reference-mask forecasting or complete automatic forecasting before new outcomes. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md); Requires A07; E16 |
| A09 | DONE | P0 | Keep the existing practical margin explicit | Current 0.01 margin is reported; observed SKOV-3 gain does not clear it. | [Evidence](../results/research_closeout_20261201/margin_power_planning.json) |
| A10 | OPEN | P0 | Finalize a new candidate/comparator decision | Freeze a justified pair using development evidence, including stronger alternatives and failure policy. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md); Requires A07; C16; E16 |
| A11 | DONE | P1 | Separate software completion from research completion | Passing tests and artifact audits do not mark independent confirmation complete. | [Evidence](../results/research_closeout_20261201/REPORT.md) |

## B. Data, provenance, and eligibility

| ID | Status | Priority | Work | Completion criterion | Evidence / dependency |
|---|---|---|---|---|---|
| B01 | DONE | P0 | Verify the HUVEC/SKOV-3 reference archive | Published and retained digests agree. | [Evidence](../results/baseline_challenge_cache_20261201/receipt.json) |
| B02 | DONE | P0 | Verify the 3.68 GB raw-image archive | Archive and accessed frame digests match the retained source receipt. | [Evidence](../results/raw_image_bridge_20261201/summary.json) |
| B03 | DONE | P0 | Verify GigaDB prefix-mask sources | Raw ROI archives and trajectory files match retained hashes. | [Evidence](../results/baseline_challenge_cache_20261201/receipt.json) |
| B04 | DONE | P0 | Deduplicate repeated GigaDB forecast rows | Five repeated predictions map to 47 unique cases from 28 acquisitions. | [Evidence](../results/baseline_challenge_cache_20261201/cases.json) |
| B05 | DONE | P0 | Fix the current comparison population | 68 cases: GigaDB 47/28 groups, HUVEC 15/11, SKOV-3 6/6. | [Evidence](../results/baseline_challenge_cache_20261201/receipt.json) |
| B06 | DONE | P0 | Retain case ordering and target identity | All compared arrays and model families refer to the same cases and targets. | [Evidence](../results/research_closeout_20261201/challenge_audit.json) |
| B07 | DONE | P0 | Keep all acquisition-group members together | No fit/test acquisition overlap in new fitted model records. | [Evidence](../results/research_closeout_20261201/challenge_audit.json) |
| B08 | DONE | P0 | Exclude SKOV-3 from new model fitting | No SKOV-3 group appears in source fitting or source-based selection. | [Evidence](../results/research_closeout_20261201/challenge_audit.json) |
| B09 | DONE | P0 | Expose physical-time limitations | GigaDB acquisition indices are not relabeled as verified hours. | [Evidence](../results/baseline_challenge_cache_20261201/receipt.json) |
| B10 | DONE | P0 | Expose biological-parent uncertainty | Acquisitions and fields are not called independent biological parents. | [Evidence](../results/research_closeout_20261201/REPORT.md) |
| B11 | EXTERNAL | P0 | Obtain an untouched admitted cohort | Independent owner supplies eligible data whose outcomes have not been inspected. | Requires H01 |
| B12 | EXTERNAL | P0 | Obtain authoritative parent/well/field mappings | Owner attests which observations share a biological preparation. | Requires H01 |
| B13 | EXTERNAL | P0 | Confirm clocks and endpoint annotations | Physical times, missing frames, reference annotations and technical exclusions are documented. | Requires B11 |
| B14 | EXTERNAL | P0 | Confirm permitted computational use | Dataset-specific license, DTA and any required governance documentation are resolved. | Requires H01 |
| B15 | EXTERNAL | P0 | Audit new-cohort overlap | No biological parent, acquisition, image duplicate or near-duplicate overlaps development. | Requires B11; B12 |
| B16 | EXTERNAL | P0 | Build complete screening and exclusion ledger | Every screened, eligible, rejected, missing and failed new-cohort unit has a disposition. | Requires B11 |
| B17 | DONE | P1 | Preserve version-specific source caveats | Version-1 frame-split scores are not imported into the version-2 comparison. | [Evidence](../results/research_closeout_20261201/literature.json) |

## C. Baseline search and comparison

| ID | Status | Priority | Work | Completion criterion | Evidence / dependency |
|---|---|---|---|---|---|
| C01 | DONE | P0 | Search primary literature and official implementations | Mechanistic, optical-flow, recurrent, CNN and transformer families are catalogued. | [Evidence](../results/research_closeout_20261201/literature.json) |
| C02 | DONE | P0 | Run empty and persistence controls | Both are scored on exactly the same future occupancy endpoint. | [Evidence](../results/baseline_challenge_20261201/summary.json) |
| C03 | DONE | P0 | Run numerical closure curves | Linear, exponential, logistic, damped and persistence projections are evaluated. | [Evidence](../results/baseline_challenge_20261201/summary.json) |
| C04 | DONE | P0 | Run spatial geometry baselines | Uniform scaling, boundary erosion, front speed and local velocity rules are evaluated. | [Evidence](../results/baseline_challenge_20261201/summary.json) |
| C05 | DONE | P1 | Run optical-flow extrapolation | TV-L1 advection is scored; translation-direction test passes. | [Evidence](../results/baseline_challenge_20261201/summary.json) |
| C06 | DONE | P1 | Run a prefix-calibrated mechanistic surrogate | KPP occupancy approximation uses only previous-to-last observations for calibration. | [Evidence](../results/baseline_challenge_20261201/kpp_prefix_parameters.json) |
| C07 | DONE | P0 | Run training mean/median controls | Templates are fitted within source folds, not from held-out targets. | [Evidence](../results/baseline_challenge_20261201/summary.json) |
| C08 | DONE | P0 | Run fitted numerical ridge and RBF baselines | Inner whole-group tuning and checkpoint replay are complete. | [Evidence](../results/baseline_challenge_20261201/fits.json) |
| C09 | DONE | P0 | Run fitted image ridge and RBF baselines | Identical group and source-selection rules are used. | [Evidence](../results/baseline_challenge_20261201/fits.json) |
| C10 | DONE | P1 | Run compact neural baselines | ConvLSTM, temporal CNN and numerical MLP complete all 54 declared fits. | [Evidence](../results/neural_shape_challenge_20261201/summary.json) |
| C11 | DONE | P0 | Report all 29 tested methods | No failed or unfavorable comparator is removed from the ranking. | [Evidence](../results/research_closeout_20261201/challenge_audit.json) |
| C12 | DONE | P0 | Identify winners separately by domain | GigaDB erosion, HUVEC front speed, SKOV-3 damped shape are identified as observed non-hybrid winners. | [Evidence](../results/research_closeout_20261201/challenge_audit.json) |
| C13 | DONE | P0 | Preserve source-selected and retrospective rankings | Source-selected erosion is not replaced after seeing SKOV-3 scores. | [Evidence](../results/baseline_challenge_20261201/selection.json) |
| C14 | OPEN | P1 | Run official full-scale SimVPv2 and PredFormer comparisons | Original implementations, matched admissible inputs, equal tuning budgets, multiple seeds and retained failures; do not call compact CNN a reproduction. | [Evidence](../docs/OFFICIAL_VIDEO_BENCHMARK_PLAN_20261201.md) |
| C15 | DONE | P1 | Assess an actual density-based mechanistic benchmark | Obtain required cell-density/calibration inputs or explicitly justify its exclusion; do not call the occupancy surrogate biological parameter recovery. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md) |
| C16 | OPEN | P0 | Select the confirmation baseline for the intended domain | Document why the chosen primary comparator is stronger or more relevant than alternatives before new outcomes. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md); Requires A07; C14; C15 |
| C17 | DONE | P1 | Audit equal information and tuning budgets | Publish differences in prefix length, manual labels, numerical features, parameters and compute; design a strictly matched follow-up if needed. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md) |

## D. Forecast-model development and training

| ID | Status | Priority | Work | Completion criterion | Evidence / dependency |
|---|---|---|---|---|---|
| D01 | DONE | P0 | Implement causal boundary forecasting | Only prefix masks, areas and observation times enter the prediction API. | [Evidence](../src/ca_jepa/boundary_forecast.py) |
| D02 | DONE | P0 | Test boundary invariants | Closure, mass preservation, rotation symmetry, horizon validity and coarse aggregation pass. | [Evidence](../tests/test_boundary_forecast.py) |
| D03 | DONE | P0 | Retain the failed standalone SKOV-3 boundary result | 0.069655 MAE is retained against 0.068849 numerical. | [Evidence](../results/boundary_forecast_20261201/summary.json) |
| D04 | DONE | P0 | Implement the fixed equal-weight hybrid | No SKOV-3 blend-weight search is hidden; follow-up protocol records the post-failure origin. | [Evidence](../results/boundary_hybrid_20261201/protocol.json) |
| D05 | DONE | P1 | Run mass-preserving geometry controls | Uniform-mass and shifted-shape controls are retained with their limitations. | [Evidence](../results/boundary_hybrid_20261201/summary.json) |
| D06 | DONE | P0 | Use training-only feature normalization | Regressor center/scale and target mean are fitted only on training groups. | [Evidence](../src/ca_jepa/shape_baselines.py) |
| D07 | DONE | P0 | Use grouped nested regression selection | Three inner folds and five source outer folds are recorded. | [Evidence](../results/baseline_challenge_20261201/fits.json) |
| D08 | DONE | P1 | Retain neural seeds and optimization diagnostics | Three seeds, fixed epochs, nonzero initial gradients and loss histories are saved. | [Evidence](../results/neural_shape_challenge_20261201/training.json) |
| D09 | DONE | P0 | Replay all new fitted checkpoints | All 24 final regressor and 54 neural records have zero reload error. | [Evidence](../results/research_closeout_20261201/challenge_audit.json) |
| D10 | OPEN | P0 | Develop a candidate robust across intended settings | Show improvement against strong baselines without relying on a single exposed unit or selecting a domain winner after outcomes. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md); Requires A07; C16 |
| D11 | DONE | P1 | Diagnose learned-model negative transfer | Explain source/target failure modes using source-only features and retain any prespecified repair attempt. | [Evidence](../docs/DEVELOPMENT_DIAGNOSTICS_20261201.md) |
| D12 | DONE | P1 | Assess sensitivity to prefix timing and missing observations | A declared stress study reports all horizons, missing-prefix failures and compatible baselines. | [Evidence](../results/completion_pass_20261201/horizon_and_missing_audit.json) |

## E. Segmentation and the complete raw-image pipeline

| ID | Status | Priority | Work | Completion criterion | Evidence / dependency |
|---|---|---|---|---|---|
| E01 | DONE | P0 | Implement compact automatic segmentation | CPU-capable U-Net has group splits, provenance checks and explicit negative masks. | [Evidence](../src/ca_jepa/segmentation.py) |
| E02 | DONE | P0 | Calibrate threshold and QC on HUVEC only | SKOV-3 labels do not determine checkpoint, threshold, uncertainty or disagreement limits. | [Evidence](../results/scratch_segmenter_v4_resolution_20261201/receipt.json) |
| E03 | DONE | P0 | Keep rejected and failed masks explicit | Rejected predictions do not enter the admitted-mask directory. | [Evidence](../scripts/segment_scratch_images.py) |
| E04 | DONE | P0 | Run v3 on all six raw SKOV-3 forecast cases | All 12 required prefix frames are processed and every case has a disposition. | [Evidence](../results/raw_image_bridge_20261201/summary.json) |
| E05 | DONE | P0 | Record v3 completeness failure | Two of six cases remain rejected; no accepted-only claim is promoted. | [Evidence](../results/raw_image_bridge_20261201/summary.json) |
| E06 | DONE | P0 | Isolate mask versus area-estimation errors | Supplied-area and fully automatic-area arms are separately evaluated. | [Evidence](../results/raw_image_bridge_20261201/summary.json) |
| E07 | DONE | P0 | Report accepted-only scores with matched baselines | Four-case conditional scores are compared only with the same four-case reference. | [Evidence](../results/raw_image_bridge_20261201/summary.json) |
| E08 | DONE | P0 | Report missing-case error bounds without imputation | All-case bounds are explicitly labeled identification bounds, not actual scores. | [Evidence](../results/raw_image_bridge_20261201/summary.json) |
| E09 | DONE | P1 | Train the declared higher-resolution v4 repair | 16 epochs at 128 pixels finish with HUVEC-based selection and retained history. | [Evidence](../results/scratch_segmenter_v4_resolution_20261201/receipt.json) |
| E10 | DONE | P1 | Measure v4 segmentation transfer | Report Dice, closed-negative specificity, coverage and all rejected images. | [Evidence](../results/scratch_segmenter_v4_resolution_20261201/receipt.json) |
| E11 | DONE | P0 | Rerun the six-case raw forecast audit with v4 | Preserve every case and compare the automatic and reference-area arms. | [Evidence](../results/raw_image_bridge_v4_20261201/summary.json) |
| E12 | OPEN | P0 | Resolve automatic area calibration errors | An admissible evaluation establishes acceptable area error and downstream forecast behavior across intended settings. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md); Requires E11; A07 |
| E13 | DONE | P0 | Resolve completeness on the current six-case pipeline | All six development cases issue predictions under frozen v4 QC; independent future-cohort completeness remains H12. | [Evidence](../results/raw_image_bridge_v4_20261201/summary.json); Requires E11 |
| E14 | EXTERNAL | P0 | Validate masks against independent prefix annotations | New-cohort prefix masks are assessed by an independent reviewer before future outcomes are opened. | Requires B11; B14 |
| E15 | EXTERNAL | P0 | Freeze human-review and rejection policy | Named reviewer, review criteria, time budget and failure handling are fixed before outcome access. | Requires E14 |
| E16 | OPEN | P0 | Freeze the actual complete input contract | Specify automatic/manual masks, area measurements, QC, abstention, and whether the claim requires full automation. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md); Requires E12; E13; E14; E15 |
| E17 | DONE | P1 | Assess imaging-domain stress | Evaluate illumination, resolution, crop/padding, orientation and time-gap shifts without retuning on protected outcomes. | [Evidence](../results/completion_diagnostics_20261201/receipt.json) |

## F. Evaluation, statistics, and practical significance

| ID | Status | Priority | Work | Completion criterion | Evidence / dependency |
|---|---|---|---|---|---|
| F01 | DONE | P0 | Use acquisition-balanced development metrics | Average within acquisition before averaging across acquisitions. | [Evidence](../results/research_closeout_20261201/challenge_audit.json) |
| F02 | DONE | P0 | Use equal-domain source selection | GigaDB's larger group count does not dominate the selection metric. | [Evidence](../results/baseline_challenge_20261201/selection.json) |
| F03 | DONE | P0 | Recompute all method scores from saved predictions | Independent scoring reproduces the reported MAEs. | [Evidence](../results/research_closeout_20261201/challenge_audit.json) |
| F04 | DONE | P0 | Report per-unit wins and harms | Hybrid versus strongest SKOV-3 baseline: two improved, four harmed. | [Evidence](../results/research_closeout_20261201/challenge_audit.json) |
| F05 | DONE | P0 | Report uncertainty with its correct scope | Acquisition bootstrap and sign-flip values are descriptive, not biological confirmation. | [Evidence](../results/research_closeout_20261201/challenge_audit.json) |
| F06 | DONE | P0 | Run leave-one-unit-out sensitivity | Removing one SKOV-3 unit can reverse the average advantage; range is retained. | [Evidence](../results/research_closeout_20261201/challenge_audit.json) |
| F07 | DONE | P0 | Report secondary IoU and area errors | Secondary scores cannot rescue a failed primary or completeness gate. | [Evidence](../results/baseline_challenge_20261201/summary.json) |
| F08 | DONE | P0 | Avoid unsupported multiple-comparison claims | No retrospective winner is called a corrected significant discovery. | [Evidence](../results/research_closeout_20261201/REPORT.md) |
| F09 | DONE | P0 | Correct power planning for a superiority margin | Expected advantage beyond the margin drives planning; invalid assumptions are rejected. | [Evidence](../src/ca_jepa/study_design.py) |
| F10 | DONE | P0 | Flag historical sample-size reuse | 67 complete/79 recruited is not treated as validated for the new hybrid. | [Evidence](../results/research_closeout_20261201/margin_power_planning.json) |
| F11 | EXTERNAL | P0 | Estimate independent-parent paired variation | A separate admitted pilot provides parent-level SD; confirmation outcomes remain untouched and frame/seed variability is not substituted. | Requires B11; B12 |
| F12 | OPEN | P0 | Finalize effect, margin and power assumptions | Expected gain exceeds the justified margin and the sample plan matches the frozen decision rule. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md); Requires A07; F11 |
| F13 | OPEN | P1 | Check bootstrap-rule operating characteristics | Simulate the exact planned decision rule under realistic parent distributions and failures; report false-positive rate and power. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md); Requires F11; F12 |
| F14 | EXTERNAL | P0 | Recruit the actual required independent units | Recruitment and complete-case counts meet the newly justified plan without hidden exclusions. | Requires F12; F13 |
| F15 | OPEN | P0 | Freeze multiplicity and secondary-analysis policy | Specify primary comparator, any additional arms, adjustment and non-promotional diagnostics before confirmation. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md); Requires A10 |

## G. Bias, leakage, and scientific interpretation

| ID | Status | Priority | Work | Completion criterion | Evidence / dependency |
|---|---|---|---|---|---|
| G01 | DONE | P0 | Record historical outcome exposure | All current cohorts and post-failure choices are labeled development-only. | [Evidence](../results/research_closeout_20261201/REPORT.md) |
| G02 | DONE | P0 | Record known grouping uncertainty | No acquisition filename is substituted for authoritative biological identity. | [Evidence](../results/research_closeout_20261201/RISK_AND_REPORTING.md) |
| G03 | DONE | P0 | Audit source/test fitting separation | Saved train/test groups are disjoint for every new fit. | [Evidence](../results/research_closeout_20261201/challenge_audit.json) |
| G04 | DONE | P0 | Keep target arrays out of inference APIs | Prefix-only inference rejects outcome-bearing input keys. | [Evidence](../results/boundary_hybrid_20261201/inference_verification.json) |
| G05 | DONE | P0 | Retain failed and interrupted historical work | Invalid and negative results are not overwritten by repairs. | [Evidence](../research_state/HANDOFF.md) |
| G06 | DONE | P1 | Write an adapted risk-of-bias assessment | High selection/analysis bias and uncertain applicability are explicit. | [Evidence](../results/research_closeout_20261201/RISK_AND_REPORTING.md) |
| G07 | OPEN | P1 | Complete formal reporting assessment for final study | Map applicable final-study reporting items to evidence and explicitly mark nonclinical/nonapplicable items. | [Evidence](../docs/NEXT_STUDY_REVIEW_PACKET_20261201.md); Requires H17 |
| G08 | OPEN | P0 | Review novelty and incremental image benefit | Compare image contribution against geometry, scalar dynamics and strong controls; avoid equating architecture novelty with efficacy. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md); Requires C16; E16 |
| G09 | EXTERNAL | P0 | Obtain independent scientific review | A reviewer assesses protocol, units, controls and analysis before outcome access. | Requires F12; H06 |

## H. Independent confirmation and custody

| ID | Status | Priority | Work | Completion criterion | Evidence / dependency |
|---|---|---|---|---|---|
| H01 | EXTERNAL | P0 | Receive a data-owner access response | Eligibility and permitted access are actually granted, not inferred from an inquiry. | [Evidence](../results/remaining_work_execution_20261201/data_owner_reply_search.json) |
| H02 | DONE | P0 | Recheck the three existing inquiry threads | December 1 check finds only sent inquiries; no replies or new messages sent. | [Evidence](../results/research_closeout_20261201/access_recheck.json) |
| H03 | DONE | P0 | Prepare the custodian handoff checklist | Input, review, custody, signing, freeze and one-shot requirements are documented. | [Evidence](../results/research_closeout_20261201/CUSTODIAN_REQUIREMENTS.md) |
| H04 | EXTERNAL | P0 | Appoint an independent outcome custodian | Named party and real access separation are documented. | Requires H01 |
| H05 | EXTERNAL | P0 | Provide append-only custody storage | Custodian-operated registry retains immutable claims and failures. | Requires H04 |
| H06 | EXTERNAL | P0 | Provide signed attestations and independent timestamp | Custodian keys and timestamp service bind the protocol and sealed digest. | Requires H04; H05 |
| H07 | DONE | P0 | Maintain local confirmation schemas and fail-closed runner | Manifest, predictions, outcomes, artifact binding and one-shot consumption checks exist. | [Evidence](../docs/CONFIRMATION_MEGACHECKLIST_20261129.md) |
| H08 | DONE | P0 | Verify the unready template refuses preflight | Placeholder outcome digest is rejected without freezing or consuming outcomes. | [Evidence](../results/research_closeout_20261201/confirmation_preflight_expected_failure.json) |
| H09 | EXTERNAL | P0 | Receive a sealed outcome digest | Custodian issues the exact digest while future outcome bytes remain unavailable to the model team. | Requires H04 |
| H10 | EXTERNAL | P0 | Materialize the outcome-free public manifest | Authoritative case/parent mappings, source hashes and eligibility pass admission. | Requires B11; B12; B13; B14; B15; B16 |
| H11 | OPEN | P0 | Prepare the new candidate-specific protocol | New study identity, fitted hybrid artifact requirements, strong baseline, power plan and analysis are coherent; historical protocol remains unchanged. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md); Requires A10; E16; F12; F15 |
| H12 | EXTERNAL | P0 | Issue all candidate and comparator predictions | Every admitted case has both required forecasts or an explicit failure before outcome access. | Requires H10; H11; E16 |
| H13 | EXTERNAL | P0 | Pass real read-only preflight | No placeholders, missing artifacts, incomplete predictions, overlap or unresolved grouping remain. | Requires H06; H09; H12; G09 |
| H14 | EXTERNAL | P0 | Freeze source, configuration, models and predictions | Immutable protocol digest is sent to the independent custodian before opening outcomes. | Requires H13 |
| H15 | EXTERNAL | P0 | Evaluate the sealed cohort once | Exact frozen digest and one-shot consumption policy are enforced, including on failure. | Requires H14 |
| H16 | EXTERNAL | P0 | Retain every outcome and failure disposition | No retry with revised thresholds, exclusions, candidate or endpoint after consumption. | Requires H15 |
| H17 | EXTERNAL | P0 | Classify the confirmation honestly | Supported, negative, inconclusive or failed-completeness follows the frozen rule. | Requires H15; H16 |

## I. Engineering, tests, and reproducibility

| ID | Status | Priority | Work | Completion criterion | Evidence / dependency |
|---|---|---|---|---|---|
| I01 | DONE | P0 | Run the complete current unit/regression suite | 231 tests pass locally. | [Evidence](../docs/CODE_QUALITY_STATUS.md) |
| I02 | DONE | P0 | Meet the branch-coverage gate | 83% aggregate branch-aware coverage exceeds the repository's 80% requirement. | [Evidence](../docs/CODE_QUALITY_STATUS.md) |
| I03 | DONE | P0 | Run scoped static checks | Source, tests and new experiment scripts pass Ruff. | [Evidence](../docs/CODE_QUALITY_STATUS.md) |
| I04 | DONE | P1 | Fix CI dependency coverage | CI installs research extras required by optical-flow tests. | [Evidence](../.github/workflows/tests.yml) |
| I05 | DONE | P0 | Bind experiment artifacts and metrics | Challenge audit verifies hashes, grouping, checkpoint replay and recomputed scores. | [Evidence](../results/research_closeout_20261201/challenge_audit.json) |
| I06 | DONE | P0 | Refresh the full repository integrity audit | Current historical evidence audit passes and its prior report is preserved. | [Evidence](../results/completion_pass_20261201/repository_audit_completed.json) |
| I07 | DONE | P1 | Run an independent clean-environment reproduction | Fresh environment reproduces new source runs and inference; same-host and independent-host evidence are distinguished. | [Evidence](../results/completion_pass_20261201/reproduction.json) |
| I08 | EXTERNAL | P1 | Observe hosted CI on an authorized repository | Real remote run and exact commit are recorded; configuration alone does not count. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md) |
| I09 | DONE | P0 | Preserve trusted checkpoint loading and input validation | NPZ loading disallows pickle; new checkpoint replay uses weights-only loading. | [Evidence](../scripts/run_neural_shape_challenge.py) |
| I10 | DONE | P1 | Keep fresh output paths and prior evidence | New experiments use new directories; historical studies and numerical default remain intact. | [Evidence](../results/research_closeout_20261201/REPORT.md) |
| I11 | DONE | P1 | Package an independently runnable research release | Document dependencies, source versions, dataset acquisition and all reproduction commands; verify in the target environment. | [Evidence](../output/completion_20261201/release_receipt.json); Requires I07 |
| I12 | OPEN | P1 | Verify a durable second copy of new artifacts | Backup destination, hashes and restore test are recorded without assuming local duplication is independent backup. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md) |
| I13 | OPEN | P1 | Measure deployment resource behavior | Record latency, memory, throughput and explicit failure behavior on the intended target system. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md); Requires A07; E16 |

## J. Manuscript, model card, and release

| ID | Status | Priority | Work | Completion criterion | Evidence / dependency |
|---|---|---|---|---|---|
| J01 | DONE | P1 | Write the current evidence report | All domain winners, negative transfers, raw-input failures and statistical limitations are described. | [Evidence](../results/research_closeout_20261201/REPORT.md) |
| J02 | DONE | P1 | Create comparison figures | Figure is readable and labels the exposed-development scope. | [Evidence](../results/research_closeout_20261201/baseline_comparison.png) |
| J03 | DONE | P0 | Update current handoff and model status | The stronger-baseline and raw-input limitations supersede a simple 'beats numerical' summary. | [Evidence](../research_state/HANDOFF.md) |
| J04 | DONE | P1 | Finalize candidate and comparator model cards | Each card includes intended use, input contract, provenance, failures, exclusions, evaluation scope and version hashes. | [Evidence](../docs/MODEL_CARDS_20261201.md) |
| J05 | DONE | P1 | Integrate the new development evidence into a manuscript revision | Retain the old paper, include all new negative results, and keep development claims separate from confirmation. | [Evidence](../manuscript/development_20261201/main.tex); Requires J04 |
| J06 | EXTERNAL | P0 | Add the real confirmation result to the final paper | Only the immutable one-shot result determines confirmatory wording. | Requires H17 |
| J07 | OPEN | P1 | Verify final data/code availability and attribution | Actual accessible artifacts, licenses, restrictions and source citations match the release. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md); Requires B14; I11 |
| J08 | DONE | P1 | Render and inspect the revised PDF/source archive | Build, figures, fonts, equations, links and reproducibility archive are checked for the actual revision. | [Evidence](../output/completion_20261201/release_receipt.json); Requires J05 |
| J09 | EXTERNAL | P0 | Obtain author review and factual declarations | Author verifies claims, contributions, affiliations, funding, conflicts and permissions. | Requires J08 |
| J10 | EXTERNAL | P0 | Obtain explicit publication/submission authorization | User approves a concrete final package and destination. | Requires J09 |
| J11 | EXTERNAL | P1 | Publish or submit the approved version | Actual remote destination/submission receipt is retained; no upload is inferred from a local build. | Requires J10 |
| J12 | OPEN | P1 | Archive the exact released version | Tag/commit, model artifacts, paper, hashes and release receipt agree. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md); Requires J11 |

## K. Operating the remaining work

| ID | Status | Priority | Work | Completion criterion | Evidence / dependency |
|---|---|---|---|---|---|
| K01 | DONE | P0 | Create this canonical mega-checklist | Human-readable and machine-readable versions have stable IDs, status, priority, evidence and completion criteria. | [Evidence](../docs/PROJECT_MEGACHECKLIST_20261201.json) |
| K02 | OPEN | P0 | Assign owners and realistic dates to external gates | Data owner, custodian, reviewer, author and execution responsibilities are named. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md); Requires H01; H04 |
| K03 | OPEN | P1 | Arrange further data-owner follow-up if needed | Any outgoing message has explicit authorization and its send/reply receipt is recorded; no automatic emailing is implied. | [Evidence](../docs/NEXT_STUDY_REVIEW_PACKET_20261201.md); Requires H02 |
| K04 | DONE | P0 | Keep the ledger synchronized with evidence | A task is marked complete only after its criterion is satisfied and its evidence is linked. | [Evidence](../docs/PROJECT_MEGACHECKLIST_20261201_updates.json) |
| K05 | OPEN | P0 | Close the research decision | Report what the study establishes, what it does not, and whether to retain, revise or reject the candidate; a negative result is a valid completion. | [Evidence](../docs/COMPLETION_DECISIONS_20261201.md); Requires H17; J09 |

## L. Executed engineering follow-through

| ID | Status | Priority | Work | Completion criterion | Evidence / dependency |
|---|---|---|---|---|---|
| L01 | DONE | P1 | Implement receipt-bound hybrid batch issuance | Frozen numerical model and anchor hashes enforced; exact historical clock, prefix-only schema, all cases and explicit failures retained. | [Evidence](../docs/BOUND_HYBRID_INFERENCE.md) |
| L02 | DONE | P1 | Replay every historical SKOV-3 case through the bound command | All six numerical and hybrid forecasts reproduce within declared 1e-12 tolerance; no new efficacy claim. | [Evidence](../results/remaining_work_execution_20261201/bound_replay_final/verification.json) |
| L03 | DONE | P1 | Validate checklist identities, dependencies and evidence files | Generator rejects duplicate IDs, unknown/cyclic dependencies, missing completion evidence and count inconsistencies; evidence hashes are retained. | [Evidence](../results/remaining_work_execution_20261201/ledger_before.json) |
| L04 | DONE | P1 | Prepare the official-model input adapter and group folds | Pinned official sources inspected; all 68 cases encoded without future inputs; six folds pass group separation. This task does not require or claim official-model training. | [Evidence](../results/remaining_work_execution_20261201/official_benchmark_preparation/preparation.json) |
| L05 | DONE | P1 | Qualify storage admission for the full official-model matrix | Document observed capacity and a source-derived lower bound; reject an infeasible matrix without fabricating training results. | [Evidence](../results/remaining_work_execution_20261201/official_resource_admission.json) |
| L06 | DONE | P1 | Prepare the next-study review and owner-input packet | Map remaining scientific/external requirements to IDs, preserve null evidence, and prepare local unsent follow-ups with a scoped reply-search receipt. | [Evidence](../docs/NEXT_STUDY_REVIEW_PACKET_20261201.md) |
| L07 | DONE | P1 | Verify the follow-through source and regression coverage | Full suite and scoped lint pass; actual coverage and same-host limits recorded. | [Evidence](../results/remaining_work_execution_20261201/verification.json) |

## Interpretation rules

- A favorable exposed-data ranking is not independent confirmation.
- Do not count frames, fields, repeated horizons or seeds as independent biological parents.
- Do not discard rejected cases or change frozen rules after outcome access.
- Do not claim full SimVPv2/PredFormer reproduction from compact local adaptations.
- Do not claim remote CI, access, a signature, submission or publication without an actual receipt.
- Negative, inconclusive and failed-completeness outcomes must remain visible.

Machine-readable counterpart: [PROJECT_MEGACHECKLIST_20261201.json](PROJECT_MEGACHECKLIST_20261201.json).

## Current progress and next actions

Completion refers to each stated task. Current development cards and PDF are complete; future confirmation choices and the final publication remain open. Owner roles below are responsibilities, not invented appointments or promised dates.

### A07 — Choose the exact intended deployment setting

Working research-only scope with reviewed masks documented; exact cell line, treatment, lab, clocks and named reviewer remain unspecified.

Owner: Ryan Gomez and study lead. Dependency: See completion decisions; prerequisite not yet supplied. Next: Specify cell type, treatments, laboratory, horizons, mask availability and permitted human review.

### A08 — Fix a primary research claim for the next study

Draft distinguishes reviewed-mask research from full automation; primary next-study claim is not frozen.

Owner: Ryan Gomez and study lead. Dependency: A07; E16. Next: Choose reference-mask forecasting or complete automatic forecasting before new outcomes.

### A10 — Finalize a new candidate/comparator decision

No promotion justified; current hybrid fails margin/robustness evidence. Comparator pair remains unselected for a new assay.

Owner: Ryan Gomez and study lead. Dependency: A07; C16; E16. Next: Freeze a justified pair using development evidence, including stronger alternatives and failure policy.

### B11 — Obtain an untouched admitted cohort

Open; no new evidence satisfies this full criterion.

Owner: Data owner and admission analyst. Dependency: H01. Next: Independent owner supplies eligible data whose outcomes have not been inspected.

### B12 — Obtain authoritative parent/well/field mappings

Open; no new evidence satisfies this full criterion.

Owner: Data owner and admission analyst. Dependency: H01. Next: Owner attests which observations share a biological preparation.

### B13 — Confirm clocks and endpoint annotations

Open; no new evidence satisfies this full criterion.

Owner: Data owner and admission analyst. Dependency: B11. Next: Physical times, missing frames, reference annotations and technical exclusions are documented.

### B14 — Confirm permitted computational use

Open; no new evidence satisfies this full criterion.

Owner: Data owner and admission analyst. Dependency: H01. Next: Dataset-specific license, DTA and any required governance documentation are resolved.

### B15 — Audit new-cohort overlap

Open; no new evidence satisfies this full criterion.

Owner: Data owner and admission analyst. Dependency: B11; B12. Next: No biological parent, acquisition, image duplicate or near-duplicate overlaps development.

### B16 — Build complete screening and exclusion ledger

Open; no new evidence satisfies this full criterion.

Owner: Data owner and admission analyst. Dependency: B11. Next: Every screened, eligible, rejected, missing and failed new-cohort unit has a disposition.

### C14 — Run official full-scale SimVPv2 and PredFormer comparisons

Official revisions and 12 source files pinned and Git-blob verified; shared adapter executed for 68 cases and six source/transfer folds checked. Zero official fits. SimVP MLP-only retained checkpoint bound already exceeds current project free space; dependencies and single-fit memory/runtime qualification remain pending.

Owner: Research implementation lead. Dependency: Retained-checkpoint storage exceeds available volume capacity; official runtime dependencies and single-fit qualification absent. Next: Provide a sufficiently sized artifact destination, install pinned official dependencies in isolation, qualify one full-width fit and implement/run the 36-fit declared matrix without discarding failures.

### C15 — Assess an actual density-based mechanistic benchmark

Actual density-based reproduction excluded with a measurement-specific justification; the occupancy surrogate is not biological parameter estimation.

### C16 — Select the confirmation baseline for the intended domain

Domain-specific strong controls documented; selecting a confirmation comparator still needs the real intended assay.

Owner: Research implementation lead. Dependency: A07; C14; C15. Next: Document why the chosen primary comparator is stronger or more relevant than alternatives before new outcomes.

### C17 — Audit equal information and tuning budgets

Published input, annotation, feature, parameter, tuning and retained compute differences; specified a matched follow-up.

### D10 — Develop a candidate robust across intended settings

No robust cross-domain candidate demonstrated; original negative comparisons preserved. Repeated exposed-cohort tuning cannot substitute for evidence.

Owner: Research implementation lead. Dependency: A07; C16. Next: Show improvement against strong baselines without relying on a single exposed unit or selecting a domain winner after outcomes.

### D11 — Diagnose learned-model negative transfer

Source-only support diagnostics identify relative-horizon extrapolation in all six SKOV-3 cases; gradient/loss evidence and causal limits retained. No target-tuned repair attempted.

### D12 — Assess sensitivity to prefix timing and missing observations

Declared clock-error study completed for every cached case; observed horizon strata and missing-input dispositions retained. No unobserved-horizon efficacy claimed.

### E12 — Resolve automatic area calibration errors

Measured automatic prefix-area MAE 7.936 percentage points on 12 frames; no target-based calibration fitted and no acceptable-error gate passed.

Owner: Imaging lead and independent reviewer. Dependency: E11; A07. Next: An admissible evaluation establishes acceptable area error and downstream forecast behavior across intended settings.

### E14 — Validate masks against independent prefix annotations

Open; no new evidence satisfies this full criterion.

Owner: Imaging lead and independent reviewer. Dependency: B11; B14. Next: New-cohort prefix masks are assessed by an independent reviewer before future outcomes are opened.

### E15 — Freeze human-review and rejection policy

Open; no new evidence satisfies this full criterion.

Owner: Imaging lead and independent reviewer. Dependency: E14. Next: Named reviewer, review criteria, time budget and failure handling are fixed before outcome access.

### E16 — Freeze the actual complete input contract

Current cards record executed contracts; future cohort contract cannot be frozen without independent prefix review and failure policy.

Owner: Imaging lead and independent reviewer. Dependency: E12; E13; E14; E15. Next: Specify automatic/manual masks, area measurements, QC, abstention, and whether the claim requires full automation.

### E17 — Assess imaging-domain stress

Seven imaging variants on all six SKOV-3 cases plus timing stress; all QC failures retained. This completes a development stress assessment, not deployment validation.

### F11 — Estimate independent-parent paired variation

Open; no new evidence satisfies this full criterion.

Owner: Statistician and study lead. Dependency: B11; B12. Next: A separate admitted pilot provides parent-level SD; confirmation outcomes remain untouched and frame/seed variability is not substituted.

### F12 — Finalize effect, margin and power assumptions

The 0.01 margin and insufficient observed gain are explicit. Empirical parent SD and effect above margin remain missing.

Owner: Statistician and study lead. Dependency: A07; F11. Next: Expected gain exceeds the justified margin and the sample plan matches the frozen decision rule.

### F13 — Check bootstrap-rule operating characteristics

36 hypothetical scenarios executed with exact 20,000-resample rule, 400 studies per scenario. Realistic cohort-specific operating characteristics remain blocked on pilot distribution/failures.

Owner: Statistician and study lead. Dependency: F11; F12. Next: Simulate the exact planned decision rule under realistic parent distributions and failures; report false-positive rate and power.

### F14 — Recruit the actual required independent units

Open; no new evidence satisfies this full criterion.

Owner: Statistician and study lead. Dependency: F12; F13. Next: Recruitment and complete-case counts meet the newly justified plan without hidden exclusions.

### F15 — Freeze multiplicity and secondary-analysis policy

Single-primary-contrast/secondary-descriptive draft written; cannot freeze before actual candidate/comparator decision.

Owner: Statistician and study lead. Dependency: A10. Next: Specify primary comparator, any additional arms, adjustment and non-promotional diagnostics before confirmation.

### G07 — Complete formal reporting assessment for final study

Internal reporting crosswalk now maps endpoint, units, inputs, selection, failure handling, uncertainty and nonclinical scope. Final-study assessment remains open because no independent confirmation exists.

Owner: Independent scientific reviewer. Dependency: H17. Next: Map applicable final-study reporting items to evidence and explicitly mark nonclinical/nonapplicable items.

### G08 — Review novelty and incremental image benefit

Current architecture/image benefit assessed in cards and manuscript; final-study novelty review waits for an admitted setting and complete input contract.

Owner: Independent scientific reviewer. Dependency: C16; E16. Next: Compare image contribution against geometry, scalar dynamics and strong controls; avoid equating architecture novelty with efficacy.

### G09 — Obtain independent scientific review

Open; no new evidence satisfies this full criterion.

Owner: Independent scientific reviewer. Dependency: F12; H06. Next: A reviewer assesses protocol, units, controls and analysis before outcome access.

### H01 — Receive a data-owner access response

A fresh search since November 25 across the three known sender addresses returned no emails, including new threads. Other sender addresses are outside this search; no access grant inferred.

Owner: Data owner and independent custodian. Dependency: See completion decisions; prerequisite not yet supplied. Next: Eligibility and permitted access are actually granted, not inferred from an inquiry.

### H04 — Appoint an independent outcome custodian

Open; no new evidence satisfies this full criterion.

Owner: Data owner and independent custodian. Dependency: H01. Next: Named party and real access separation are documented.

### H05 — Provide append-only custody storage

Open; no new evidence satisfies this full criterion.

Owner: Data owner and independent custodian. Dependency: H04. Next: Custodian-operated registry retains immutable claims and failures.

### H06 — Provide signed attestations and independent timestamp

Open; no new evidence satisfies this full criterion.

Owner: Data owner and independent custodian. Dependency: H04; H05. Next: Custodian keys and timestamp service bind the protocol and sealed digest.

### H09 — Receive a sealed outcome digest

Open; no new evidence satisfies this full criterion.

Owner: Data owner and independent custodian. Dependency: H04. Next: Custodian issues the exact digest while future outcome bytes remain unavailable to the model team.

### H10 — Materialize the outcome-free public manifest

Open; no new evidence satisfies this full criterion.

Owner: Data owner and independent custodian. Dependency: B11; B12; B13; B14; B15; B16. Next: Authoritative case/parent mappings, source hashes and eligibility pass admission.

### H11 — Prepare the new candidate-specific protocol

Candidate-specific design memo prepared, including partly fitted hybrid artifact requirements. No new protocol identity or parameter values falsely frozen.

Owner: Data owner and independent custodian. Dependency: A10; E16; F12; F15. Next: New study identity, fitted hybrid artifact requirements, strong baseline, power plan and analysis are coherent; historical protocol remains unchanged.

### H12 — Issue all candidate and comparator predictions

Open; no new evidence satisfies this full criterion.

Owner: Data owner and independent custodian. Dependency: H10; H11; E16. Next: Every admitted case has both required forecasts or an explicit failure before outcome access.

### H13 — Pass real read-only preflight

Open; no new evidence satisfies this full criterion.

Owner: Data owner and independent custodian. Dependency: H06; H09; H12; G09. Next: No placeholders, missing artifacts, incomplete predictions, overlap or unresolved grouping remain.

### H14 — Freeze source, configuration, models and predictions

Open; no new evidence satisfies this full criterion.

Owner: Data owner and independent custodian. Dependency: H13. Next: Immutable protocol digest is sent to the independent custodian before opening outcomes.

### H15 — Evaluate the sealed cohort once

Open; no new evidence satisfies this full criterion.

Owner: Data owner and independent custodian. Dependency: H14. Next: Exact frozen digest and one-shot consumption policy are enforced, including on failure.

### H16 — Retain every outcome and failure disposition

Open; no new evidence satisfies this full criterion.

Owner: Data owner and independent custodian. Dependency: H15. Next: No retry with revised thresholds, exclusions, candidate or endpoint after consumption.

### H17 — Classify the confirmation honestly

Open; no new evidence satisfies this full criterion.

Owner: Data owner and independent custodian. Dependency: H15; H16. Next: Supported, negative, inconclusive or failed-completeness follows the frozen rule.

### I06 — Refresh the full repository integrity audit

Completed audit passes with no problems, 485 historical forecast training receipts and four segmentation receipts. A duplicate audit was stopped; the earlier completed job supplies the final receipt.

### I07 — Run an independent clean-environment reproduction

Hash-locked fresh environment on the same host passes 231 tests; all 24 regressor/54 neural refits match arrays exactly. Separate-host and independent-scientist replication remain unperformed.

### I08 — Observe hosted CI on an authorized repository

No Git remote configured; no hosted CI run exists.

Owner: Engineering lead. Dependency: See completion decisions; prerequisite not yet supplied. Next: Real remote run and exact commit are recorded; configuration alone does not count.

### I11 — Package an independently runnable research release

Portable cache-refit research review package built, restored and checked in the isolated environment. Raw reacquisition and the entire historical campaign are outside this compact package, explicitly documented.

### I12 — Verify a durable second copy of new artifacts

Archive restore tested locally; no independent durable backup destination established.

Owner: Engineering lead. Dependency: See completion decisions; prerequisite not yet supplied. Next: Backup destination, hashes and restore test are recorded without assuming local duplication is independent backup.

### I13 — Measure deployment resource behavior

Current-host latency and combined-process peak RSS measured, plus explicit stress failures. Intended deployment hardware/load contract remains unspecified.

Owner: Engineering lead. Dependency: A07; E16. Next: Record latency, memory, throughput and explicit failure behavior on the intended target system.

### J04 — Finalize candidate and comparator model cards

Cards completed for the actual current development hybrid, numerical comparator, strong deterministic controls and v4 segmenter, with version hashes. Future confirmation cards still depend on A10/E16.

### J05 — Integrate the new development evidence into a manuscript revision

Development manuscript revision retains old evidence and adds expanded baselines, negative transfers, raw-pipeline stress and corrected power interpretation. Historical paper unchanged.

### J06 — Add the real confirmation result to the final paper

Open; no new evidence satisfies this full criterion.

Owner: Ryan Gomez (author). Dependency: H17. Next: Only the immutable one-shot result determines confirmatory wording.

### J07 — Verify final data/code availability and attribution

Local review-package contents/attribution documented; public source license, full redistribution permissions and final availability still unresolved.

Owner: Ryan Gomez (author). Dependency: B14; I11. Next: Actual accessible artifacts, licenses, restrictions and source citations match the release.

### J08 — Render and inspect the revised PDF/source archive

Current development PDF rendered and inspected; portable source archive rebuilt and hashed. Confirmation results are unavailable and not required to render a development revision.

### J09 — Obtain author review and factual declarations

Open; no new evidence satisfies this full criterion.

Owner: Ryan Gomez (author). Dependency: J08. Next: Author verifies claims, contributions, affiliations, funding, conflicts and permissions.

### J10 — Obtain explicit publication/submission authorization

Open; no new evidence satisfies this full criterion.

Owner: Ryan Gomez (author). Dependency: J09. Next: User approves a concrete final package and destination.

### J11 — Publish or submit the approved version

Open; no new evidence satisfies this full criterion.

Owner: Ryan Gomez (author). Dependency: J10. Next: Actual remote destination/submission receipt is retained; no upload is inferred from a local build.

### J12 — Archive the exact released version

Local development source/PDF/archive hashes retained; no released version exists to archive.

Owner: Ryan Gomez (author). Dependency: J11. Next: Tag/commit, model artifacts, paper, hashes and release receipt agree.

### K02 — Assign owners and realistic dates to external gates

Known contacts and responsible roles documented, but no custodian/reviewer appointment or external date fabricated.

Owner: Ryan Gomez and project coordinator. Dependency: H01; H04. Next: Data owner, custodian, reviewer, author and execution responsibilities are named.

### K03 — Arrange further data-owner follow-up if needed

Three concise local follow-up texts prepared. None sent; broad project execution does not constitute explicit instruction to contact these recipients.

Owner: Ryan Gomez and project coordinator. Dependency: H02. Next: Any outgoing message has explicit authorization and its send/reply receipt is recorded; no automatic emailing is implied.

### K04 — Keep the ledger synchronized with evidence

Checklist regenerated from stable original criteria and explicit completion updates; evidence paths verified and each unfinished task has a role, blocker and next action.

### K05 — Close the research decision

Current development decision closed as do-not-promote/retain numerical. Full research decision remains open pending real confirmation and author review.

Owner: Ryan Gomez and project coordinator. Dependency: H17; J09. Next: Report what the study establishes, what it does not, and whether to retain, revise or reject the candidate; a negative result is a valid completion.

### L01 — Implement receipt-bound hybrid batch issuance

Completed in this follow-through; original scientific and external gates remain separate.

### L02 — Replay every historical SKOV-3 case through the bound command

Completed in this follow-through; original scientific and external gates remain separate.

### L03 — Validate checklist identities, dependencies and evidence files

Completed in this follow-through; original scientific and external gates remain separate.

### L04 — Prepare the official-model input adapter and group folds

Completed in this follow-through; original scientific and external gates remain separate.

### L05 — Qualify storage admission for the full official-model matrix

Completed in this follow-through; original scientific and external gates remain separate.

### L06 — Prepare the next-study review and owner-input packet

Completed in this follow-through; original scientific and external gates remain separate.

### L07 — Verify the follow-through source and regression coverage

Completed in this follow-through; original scientific and external gates remain separate.
