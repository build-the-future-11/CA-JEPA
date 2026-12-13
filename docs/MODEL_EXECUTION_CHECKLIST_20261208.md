# CA-JEPA model execution checklist

**Checklist date:** 8 December 2026  
**Canonical plan:** [docs/CONFERENCE_READY_PROJECT_PLANS_20261207.md](CONFERENCE_READY_PROJECT_PLANS_20261207.md)  
**Truth rule:** a checked box means the ledger has evidence-backed `passed` status. `ready`, `planned`, and `externally_blocked` tasks remain unchecked.

## Status summary

- Total tasks: **85**
- Passed: **23**
- Ready: **2**
- Planned: **50**
- Externally blocked: **10**

## Execution order

P0 foundation → P1–P6 development studies → P7 protected confirmation → P8 paper/release. Dependency gates are binding: implementation checks may run out of order, but scientific tasks cannot be called complete before their prerequisites exist.

## P0

- [x] **P0.01 · PASSED** — Inventory current worktree (owner: `engineering`; gate: `A`; depends on: none)
- [x] **P0.02 · PASSED** — Freeze raw-automation source revision (owner: `engineering`; gate: `A`; depends on: P0.01)
- [x] **P0.03 · PASSED** — Build committed portable package (owner: `engineering`; gate: `A`; depends on: P0.02)
- [x] **P0.04 · PASSED** — Push branch and open draft PR (owner: `engineering`; gate: `A`; depends on: P0.02)
- [x] **P0.05 · PASSED** — Expand and pass hosted CI (owner: `engineering`; gate: `A`; depends on: P0.02)
- [x] **P0.06 · PASSED** — Implement immutable study launcher (owner: `engineering`; gate: `A`; depends on: P0.02)
- [x] **P0.07 · PASSED** — Implement matrix dispatcher and ledger (owner: `engineering`; gate: `A`; depends on: P0.06)
- [x] **P0.08 · PASSED** — Implement reconciliation and packaging (owner: `engineering`; gate: `A`; depends on: P0.07)
- [x] **P0.09 · PASSED** — Complete data and license cards (owner: `engineering_and_author`; gate: `B`; depends on: P0.01)
- [x] **P0.10 · PASSED** — Create public-minimal artifact filter (owner: `engineering`; gate: `A`; depends on: P0.09)
- [ ] **P0.11 · EXTERNALLY_BLOCKED** — Restore on second clean host (owner: `independent_reviewer`; gate: `A`; depends on: P0.03)
- [ ] **P0.12 · EXTERNALLY_BLOCKED** — Freeze P0 baseline (owner: `author`; gate: `A`; depends on: P0.04, P0.05, P0.06, P0.07, P0.08, P0.09, P0.10, P0.11)

## P1

- [x] **P1.01 · PASSED** — Materialize verified parent folds (owner: `engineering_and_data_owner`; gate: `B`; depends on: P0.09)
  - Evidence: `configs/conference_ready/gigadb_parent_registry.json`, `results/conference_ready_20261207/P1/parent_folds_v2/receipt.json`, `results/conference_ready_20261207/P1/parent_folds_v2/p1_splits.json`
  - Note: The source paper explicitly identifies the 31 named GigaDB movies as independent experiments and maps every name to a cell-line/treatment condition. All 31 trajectory hashes in the 256-pixel cache match; five outer and three nested inner folds were allocated without model outcomes or endpoint values, with zero parent overlap. Missing dates, plates and wells remain unavailable and are not inferred; this admission is development-only and does not make the cohort confirmatory. The v2 receipt supersedes the initial 64-pixel binding so P2 can reuse an exact P1 baseline.
- [x] **P1.02 · PASSED** — Verify candidate and comparator registry (owner: `engineering`; gate: `A`; depends on: P0.06)
  - Evidence: `configs/conference_ready/p1_model_registry.json`, `results/conference_ready_20261207/P1/model_registry_v3/receipt.json`
  - Note: The v3 receipt binds the actual three metadata features and one causal context feature and instantiates all five declared arms. Earlier receipts are retained as superseded pre-dispatch evidence after input-contract defects were found.
- [x] **P1.03 · PASSED** — Freeze 125-slot protocol (owner: `engineering_and_statistician`; gate: `B`; depends on: P1.01, P1.02)
  - Evidence: `results/conference_ready_20261207/P1/protocol_v7/p1_protocol.json`, `results/conference_ready_20261207/P1/protocol_v7/receipt.json`
  - Note: The source-bound v7 protocol freezes 125 final slots, 375 synchronized inner shadow fits, aggregate parent-balanced common-epoch selection, rotating fit/meta roles for final refits, one outer-test opening, failure retention, and two pilot slots. No outcome was opened. v1-v6 remain immutable superseded evidence of the 64-pixel binding and subsequently caught metadata, context, typing, and source-binding defects; none was dispatched.
- [ ] **P1.04 · READY** — Run two-slot compute pilot (owner: `engineering`; gate: `C`; depends on: P1.03)
  - Evidence: `results/conference_ready_20261207/P1/compute_pilot_cpu_smoke_v1/failure.json`, `results/conference_ready_20261207/P1/compute_pilot_cpu_smoke_v3/p1_compute_pilot.json`, `results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/attempt_01_superseded.json`, `results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/attempt_02_preexecution_invalid.json`, `results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/attempt_03_prepared.json`, `results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/attempt_04_submitted.json`, `results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/attempt_04_terminal_error.json`, `results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/attempt_04_p1_compute_pilot_stderr.log`, `results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/attempt_05_diagnostic_submitted.json`, `scripts/kaggle_p1_compute_pilot.py`, `configs/conference_ready/p1_kaggle_kernel_metadata.json`
  - Note: The sealed-fold runner completed both arms in a CPU/FP32 engineering smoke and retained the earlier harness failure. It opened no outer-test outcomes. Kaggle versions 1 and 2 reached terminal ERROR and are retained as superseded, pre-execution-invalid attempts. Version 3 admitted two Tesla T4 devices and BF16, then failed closed before training because the Kaggle-rebuilt processed-data manifest did not match the frozen byte digest; 0/2 slots completed and no outer outcome opened. Exact version 4 is queued as a portability diagnostic that records per-array semantic hashes before the same fail-closed check. The frozen local semantic dataset digest is e6083270877bb740c469b3a10ce14f63669397ba47672c1613d3f38d8e6b472a. Canonical P1.04 remains ready, not passed: it still requires two full CUDA/BF16 arms, peak VRAM, timing, checkpoint, and precision-parity receipts.
- [ ] **P1.05 · PLANNED** — Execute 125-slot matrix (owner: `engineering`; gate: `D`; depends on: P1.04)
- [ ] **P1.06 · PLANNED** — Run frozen image interventions (owner: `engineering`; gate: `D`; depends on: P1.05)
- [ ] **P1.07 · PLANNED** — Analyze parent-level effects (owner: `engineering_and_statistician`; gate: `D`; depends on: P1.05, P1.06)
- [ ] **P1.08 · PLANNED** — Independent refit and replay (owner: `independent_reviewer`; gate: `E`; depends on: P1.07)
- [ ] **P1.09 · PLANNED** — Freeze P1 decision (owner: `author`; gate: `E`; depends on: P1.08)

## P2

- [ ] **P2.01 · PLANNED** — Verify FFT and scale metadata (owner: `engineering`; gate: `B`; depends on: P0.12)
- [x] **P2.02 · PASSED** — Implement matched spatial filter control (owner: `engineering`; gate: `A`; depends on: P2.01)
  - Evidence: `results/conference_ready_20261207/P2/spatial_control_v1/receipt.json`
  - Note: Implemented and synthetically qualified out of dependency order; P2.01 still blocks scientific dispatch and physical-scale claims.
- [x] **P2.03 · PASSED** — Freeze 150-slot protocol (owner: `engineering_and_statistician`; gate: `B`; depends on: P1.03, P2.02)
  - Evidence: `results/conference_ready_20261207/P2/protocol_v1/p2_protocol.json`, `results/conference_ready_20261207/P2/protocol_v1/receipt.json`
  - Note: Frozen without opening outer-test outcomes: six arms across five source-parent folds and five seeds, 150 final slots, 450 inner shadows, exact P1 reuse rules, fixed primary/hierarchical contrasts, and cycles-per-pixel claim limits. Dispatch remains blocked by P0.12 and P1.04.
- [ ] **P2.04 · PLANNED** — Audit exact baseline reuse (owner: `engineering`; gate: `D`; depends on: P1.05, P2.03)
- [ ] **P2.05 · PLANNED** — Execute unique spectral fits (owner: `engineering`; gate: `D`; depends on: P2.04)
- [ ] **P2.06 · PLANNED** — Complete mechanism analysis (owner: `engineering_and_statistician`; gate: `D`; depends on: P2.05)
- [ ] **P2.07 · PLANNED** — Independent fixed-band replay (owner: `independent_reviewer`; gate: `E`; depends on: P2.06)
- [ ] **P2.08 · PLANNED** — Freeze P2 decision (owner: `author`; gate: `E`; depends on: P2.07)

## P3

- [x] **P3.01 · PASSED** — Audit QPI groups licenses and duplicates (owner: `engineering_and_data_owner`; gate: `B`; depends on: P0.09)
- [x] **P3.02 · PASSED** — Freeze five-seed pretraining protocol (owner: `engineering`; gate: `B`; depends on: P3.01)
- [x] **P3.03 · PASSED** — Run five pretraining seeds (owner: `engineering`; gate: `D`; depends on: P3.02)
  - Evidence: `results/conference_ready_20261207/P3/kaggle_gpu_admission_v1/p3_kaggle_admission_seed101/admission_receipt.json`, `results/conference_ready_20261207/P3/pretraining_five_seed_kaggle_v2/freeze_receipt.json`, `results/conference_ready_20261207/P3/kaggle_five_seed_matrix_v2/submission_receipt.json`, `results/conference_ready_20261207/P3/kaggle_five_seed_matrix_v2/attempt_01_failure.json`, `results/conference_ready_20261207/P3/kaggle_five_seed_matrix_v2/attempt_02_infrastructure_fix.patch`, `results/conference_ready_20261207/P3/kaggle_five_seed_matrix_v2/attempt_02_submission.json`, `results/conference_ready_20261207/P3/pretraining_five_seed_kaggle_v2/kaggle_execution_receipt.json`, `results/conference_ready_20261207/P3/pretraining_five_seed_kaggle_v2/reconciliation.json`, `results/conference_ready_20261207/P3/kaggle_five_seed_matrix_v2/attempt_02_terminal_success.json`
  - Note: Kaggle version 1 remains a failed infrastructure attempt with 0/5 slots. The infrastructure-only version-2 retry preserved the frozen commit/data/seeds/model/budgets/analysis and completed all five seeds on Tesla T4. The downloaded 322,475,363-byte archive and every retained history, receipt, transcript, and checkpoint digest independently reconciled 5/5. This is self-supervised representation-development evidence only, not forecasting, segmentation, or protected-confirmation efficacy.
- [x] **P3.04 · PASSED** — Freeze 80-fit transfer stage one (owner: `engineering_and_statistician`; gate: `B`; depends on: P1.03, P3.03)
  - Evidence: `results/conference_ready_20261207/P3/transfer_stage1_v1/p3_transfer_stage1.json`, `results/conference_ready_20261207/P3/transfer_stage1_v1/receipt.json`
  - Note: Frozen against P1 protocol v7 and all five hash-verified P3 checkpoints: 75 pretrained-policy slots plus five scratch controls, with 240 inner shadows and no outer-test outcome opened. The trainer now implements and tests frozen, full-finetune, and last-two-stage encoder policies.
- [ ] **P3.05 · READY** — Run stage one and select policy (owner: `engineering`; gate: `D`; depends on: P3.04)
  - Evidence: `scripts/run_p3_transfer_stage1.py`, `tests/test_p3_transfer_stage1_runner.py`, `results/conference_ready_20261207/P3/transfer_stage1_dispatch_v1/readiness_receipt.json`
  - Note: All protocol and checkpoint dependencies pass. The previously missing end-to-end dispatcher now enforces synchronized three-rotation source shadows, aggregate early stopping, outcome-blind rotating final refits, one outer opening per completed slot, failure retention, fail-closed source-only policy selection, and hash revalidation before resume or reconciliation. Ruff, mypy, seven focused tests and all frozen input/checkpoint hashes pass. Execution still requires admitted CUDA/BF16 capacity for 80 final slots plus 240 inner shadow fits; 0/320 fits ran and no stage-one outcome was opened.
- [ ] **P3.06 · PLANNED** — Freeze 120-fit transfer stage two (owner: `engineering_and_statistician`; gate: `B`; depends on: P3.05)
- [ ] **P3.07 · PLANNED** — Run remaining transfer folds (owner: `engineering`; gate: `D`; depends on: P3.06)
- [ ] **P3.08 · PLANNED** — Analyze representation and forecasting (owner: `engineering_and_statistician`; gate: `D`; depends on: P3.07)
- [ ] **P3.09 · PLANNED** — Independent replay and P3 decision (owner: `independent_reviewer_and_author`; gate: `E`; depends on: P3.08)

## P4

- [x] **P4.01 · PASSED** — Verify mass preservation and parity (owner: `engineering`; gate: `A`; depends on: P0.12)
  - Evidence: `results/conference_ready_20261207/P4/mass_parity_v1/receipt.json`
  - Note: Mathematical implementation audit completed out of dependency order; P0.12 still blocks protocol execution.
- [x] **P4.02 · PASSED** — Freeze geometry protocol (owner: `engineering_and_statistician`; gate: `B`; depends on: P4.01)
  - Evidence: `results/conference_ready_20261207/P4/protocol_v1/p4_protocol.json`, `results/conference_ready_20261207/P4/protocol_v1/receipt.json`
  - Note: Frozen without reading outcomes: 28 eligible source-verified GigaDB parents in five outer folds, 12 damping/geometry configurations, fixed comparators, parent-level analysis, and HUVEC/SKOV3 stress use without retuning. Dispatch is explicitly not admitted until P0.12 passes.
- [ ] **P4.03 · EXTERNALLY_BLOCKED** — Execute CPU folds and controls (owner: `engineering`; gate: `D`; depends on: P4.02)
  - Note: The protocol is frozen, but P0.12 remains blocked on an independent second-host restore and baseline signature. No P4.03 outcome was opened under the new protocol.
- [ ] **P4.04 · PLANNED** — Cross-host deterministic replay (owner: `independent_reviewer`; gate: `E`; depends on: P4.03)
- [ ] **P4.05 · PLANNED** — Build frozen geometry candidate (owner: `engineering`; gate: `E`; depends on: P4.04)
- [ ] **P4.06 · PLANNED** — Decide confirmation eligibility (owner: `author_and_statistician`; gate: `E`; depends on: P4.05)

## P5

- [ ] **P5.01 · PLANNED** — Freeze 20-fit convergence protocol (owner: `engineering_and_statistician`; gate: `B`; depends on: P0.12)
- [ ] **P5.02 · PLANNED** — Run Stage A convergence matrix (owner: `engineering`; gate: `D`; depends on: P5.01)
- [ ] **P5.03 · PLANNED** — Diagnose convergence and factors (owner: `engineering_and_statistician`; gate: `D`; depends on: P5.02)
- [x] **P5.04 · PASSED** — Implement larger segmentation baselines (owner: `engineering`; gate: `A`; depends on: P5.03)
  - Evidence: `results/conference_ready_20261207/P5/architecture_qualification_v1/receipt.json`
  - Note: UNet-GN16 and DeepLabV3+-R18 were synthetically qualified out of dependency order; no convergence or efficacy evidence exists.
- [x] **P5.05 · PASSED** — Freeze 75-fit architecture protocol (owner: `engineering_and_statistician`; gate: `B`; depends on: P5.04)
  - Evidence: `data_registry/huvec_skov3_v3_physical_units_20261212.json`, `results/conference_ready_20261207/P5/architecture_protocol_v1/p5_architecture_protocol.json`, `results/conference_ready_20261207/P5/architecture_protocol_v1/receipt.json`, `results/conference_ready_20261207/P5/deeplab_weight_admission_v1/receipt.json`
  - Note: Frozen against the pinned v3 mapping: five nonoverlapping folds over 128 HUVEC physical units, 75 final architecture slots, 24 locked SKOV-3 stress units, exact parameter counts, schedules, augmentations, and no stress outcomes opened. The TorchVision 0.29.2 ResNet18 DEFAULT/IMAGENET1K_V1 source and 46,830,571-byte official weight file are now SHA-256 bound without deserialization. Physical units are not claimed as biological preparations; dispatch remains blocked by P0.12 and P5.03.
- [ ] **P5.06 · PLANNED** — Run architecture matrix (owner: `engineering`; gate: `D`; depends on: P5.03, P5.05)
  - Note: The explicit P5.03 dependency preserves the frozen protocol's dispatch gate even though P5.04-P5.05 were completed as out-of-order engineering work. The DeepLab weight digest is bound; P0.12 remains transitively required through P5.01-P5.03.
- [ ] **P5.07 · PLANNED** — Freeze ensemble calibration and QC (owner: `engineering_and_statistician`; gate: `E`; depends on: P5.06)
- [ ] **P5.08 · PLANNED** — Run locked external stress evaluation (owner: `engineering`; gate: `D`; depends on: P5.07)
- [ ] **P5.09 · PLANNED** — Compare operational policies (owner: `engineering_and_statistician`; gate: `E`; depends on: P5.08, P4.05)
- [ ] **P5.10 · PLANNED** — Independent compact refits (owner: `independent_reviewer`; gate: `E`; depends on: P5.06)
- [ ] **P5.11 · PLANNED** — Freeze automatic candidate decision (owner: `author`; gate: `E`; depends on: P5.09, P5.10)

## P6

- [ ] **P6.01 · EXTERNALLY_BLOCKED** — Resolve official source licenses and dependencies (owner: `engineering_and_author`; gate: `B`; depends on: P0.10)
  - Evidence: `results/conference_ready_20261207/P6/license_dependency_admission_v1/receipt.json`, `results/conference_ready_20261207/P6/license_dependency_admission_v1/owner_inquiry_receipt.json`, `results/conference_ready_20261207/P6/license_dependency_admission_v1/owner_inquiry_followup_20261212.json`, `results/conference_ready_20261207/P6/license_dependency_admission_v1/owner_inquiry_followup_20261213.json`
  - Note: PredFormer still lacks an authoritative root license. Upstream issue #20 remained open in Backlog with no assignee, comment, or owner response on 13 December; setup.py metadata does not grant permission, so redistribution and scientific execution remain blocked.
- [ ] **P6.02 · PLANNED** — Freeze 36-fit official-model protocol (owner: `engineering_and_statistician`; gate: `B`; depends on: P5.11, P6.01)
- [ ] **P6.03 · PLANNED** — Qualify H100 and run pilots (owner: `engineering`; gate: `C`; depends on: P6.02)
- [ ] **P6.04 · PLANNED** — Approve measured resource budget (owner: `author`; gate: `C`; depends on: P6.03)
- [ ] **P6.05 · PLANNED** — Run 30 source-fold slots (owner: `engineering`; gate: `D`; depends on: P6.04)
- [ ] **P6.06 · PLANNED** — Run six locked transfer slots (owner: `engineering`; gate: `D`; depends on: P6.05)
- [ ] **P6.07 · PLANNED** — Analyze model and resource tradeoffs (owner: `engineering_and_statistician`; gate: `D`; depends on: P6.06)
- [ ] **P6.08 · PLANNED** — Second-host replay and P6 decision (owner: `independent_reviewer_and_author`; gate: `E`; depends on: P6.07)

## P7

- [ ] **P7.01 · PLANNED** — Select intended-use setting and frozen system (owner: `author_and_statistician`; gate: `E`; depends on: P1.09, P4.06, P5.11, P6.08)
- [ ] **P7.02 · EXTERNALLY_BLOCKED** — Obtain owner eligibility and parent mapping (owner: `data_owner_and_author`; gate: `F`; depends on: P7.01)
- [ ] **P7.03 · EXTERNALLY_BLOCKED** — Complete governance and DTA ethics review (owner: `authorized_signatories`; gate: `F`; depends on: P7.02)
- [ ] **P7.04 · EXTERNALLY_BLOCKED** — Name independent custodian and statistician (owner: `author`; gate: `F`; depends on: P7.01)
- [ ] **P7.05 · EXTERNALLY_BLOCKED** — Run independent pilot (owner: `custodian_and_statistician`; gate: `F`; depends on: P7.02, P7.03, P7.04)
- [ ] **P7.06 · PLANNED** — Freeze power margin and recruitment (owner: `statistician`; gate: `F`; depends on: P7.05)
- [ ] **P7.07 · EXTERNALLY_BLOCKED** — Collect and admit confirmation cohort (owner: `data_owner_and_custodian`; gate: `F`; depends on: P7.06)
- [ ] **P7.08 · EXTERNALLY_BLOCKED** — Complete blinded double annotation (owner: `custodian_and_annotators`; gate: `F`; depends on: P7.07)
- [ ] **P7.09 · PLANNED** — Issue complete frozen predictions (owner: `engineering`; gate: `F`; depends on: P7.08)
- [ ] **P7.10 · PLANNED** — Preflight timestamp and freeze protocol (owner: `custodian_and_engineering`; gate: `F`; depends on: P7.09)
- [ ] **P7.11 · PLANNED** — Execute one-shot confirmation (owner: `custodian`; gate: `G`; depends on: P7.10)
- [ ] **P7.12 · PLANNED** — Independent confirmation review (owner: `independent_reviewer_and_statistician`; gate: `G`; depends on: P7.11)

## P8

- [ ] **P8.01 · PLANNED** — Choose evidence route and venue class (owner: `author`; gate: `H`; depends on: P1.09, P2.08, P3.09, P4.06, P5.11, P6.08)
- [ ] **P8.02 · PLANNED** — Freeze claim-to-evidence map (owner: `engineering_and_author`; gate: `H`; depends on: P8.01)
- [ ] **P8.03 · PLANNED** — Generate tables and figures (owner: `engineering`; gate: `H`; depends on: P8.02)
- [ ] **P8.04 · PLANNED** — Draft and review manuscript (owner: `authors`; gate: `H`; depends on: P8.03)
- [ ] **P8.05 · PLANNED** — Complete reporting and bias checklists (owner: `authors_and_statistician`; gate: `H`; depends on: P8.04)
- [ ] **P8.06 · PLANNED** — Build render and inspect final PDF (owner: `engineering_and_authors`; gate: `H`; depends on: P8.05)
- [ ] **P8.07 · PLANNED** — Independently restore final artifact (owner: `independent_reviewer`; gate: `H`; depends on: P8.06)
- [ ] **P8.08 · PLANNED** — Complete author approval and declarations (owner: `authors`; gate: `H`; depends on: P8.07)
- [ ] **P8.09 · PLANNED** — Tag and publish approved release (owner: `author_and_engineering`; gate: `H`; depends on: P8.08)
- [ ] **P8.10 · PLANNED** — Submit and retain receipt (owner: `authors`; gate: `H`; depends on: P8.09)

## Global completion conditions

- [ ] Scope, primary question, falsifier, and intended use are frozen.
- [ ] Data rights, hashes, biological parents, duplicate screen, and splits are verified.
- [ ] Architectures, optimizers, seeds, budgets, stopping, and selection rules are frozen.
- [ ] Compute is admitted and actual runtime, memory, storage, and cost are recorded.
- [ ] Every declared attempt is resolved; failures and exclusions remain in the denominator.
- [ ] Parent-level primary analysis, calibration, robustness, harm, and efficiency are reported.
- [ ] Independent restore/replay and the required independent refits pass.
- [ ] Candidate, comparator, model card, failure policy, and claim map are frozen.
- [ ] Confirmation wording matches the actual evidence boundary.
- [ ] Tables and figures regenerate from receipts; final PDF receives visual QA.
- [ ] Licenses, ethics, reporting checklists, author declarations, release, and submission receipts exist.

## Current execution boundary

The five-seed P3 pretraining matrix completed and independently reconciled 5/5 retained outputs. The selected validation-balanced self-supervised MSE is 0.015323 mean across seeds (sample standard deviation 0.000165). P3 transfer stage one is frozen, while P3.05 remains ready but undispatched pending admitted CUDA capacity. The pretraining result is not forecasting or segmentation efficacy. P0 second-host restore, P6 licensing/dependencies, and P7 data/governance/custody inputs remain external gates. The P1 parent folds are verified for exposed development only. No GPU-heavy matrix, confirmation run, release, or submission is complete merely because it appears here.

This file is generated from `docs/CONFERENCE_READY_EXECUTION_LEDGER_20261207.json`. Update the ledger only when the required evidence exists, then rerun this generator.
