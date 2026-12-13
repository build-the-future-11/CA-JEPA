# CA-JEPA model execution checklist

**Checklist date:** 8 December 2026  
**Canonical plan:** [docs/CONFERENCE_READY_PROJECT_PLANS_20261207.md](CONFERENCE_READY_PROJECT_PLANS_20261207.md)  
**Truth rule:** a checked box means the ledger has evidence-backed `passed` status. `ready`, `planned`, `externally_queued`, and `externally_blocked` tasks remain unchecked.

## Status summary

- Total tasks: **85**
- Passed: **24**
- Ready: **0**
- Planned: **49**
- Externally queued: **1**
- Externally blocked: **11**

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
  - Evidence: `results/conference_ready_20261207/P1/protocol_v8/p1_protocol.json`, `results/conference_ready_20261207/P1/protocol_v8/receipt.json`
  - Note: The source-bound v8 protocol preserves the 125 final slots, 375 synchronized inner shadow fits, selection/refit rules, endpoints, and two pilot slots while adding the explicit FP32 safe-gate BCE boundary already required by the BF16 precision rule. The pre-outcome correction followed Kaggle version 5's autocast failure with 0/2 completed slots and no outer-test outcome opened. v7 and earlier revisions remain immutable superseded evidence.
- [x] **P1.04 · PASSED** — Run two-slot compute pilot (owner: `engineering`; gate: `C`; depends on: P1.03)
  - Evidence: `results/conference_ready_20261207/P1/compute_pilot_cpu_smoke_v3/p1_compute_pilot.json`, `results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/attempt_04_terminal_error.json`, `results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/attempt_05_diagnostic_superseded.json`, `results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/attempt_06_cpu_portability_terminal.json`, `results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/attempt_07_cpu_pinned_portability_terminal.json`, `results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/exact_frozen_cache_dataset_v1/receipt.json`, `results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/attempt_08_exact_cache_pilot_terminal_error.json`, `results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/attempt_09_exact_cache_pilot_terminal_pass.json`, `results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/version_06_exact_cache_pass/results/conference_ready_20261207/P1/compute_pilot_cuda_kaggle_v1/p1_compute_pilot.json`, `scripts/kaggle_p1_compute_pilot.py`, `configs/conference_ready/p1_kaggle_kernel_metadata.json`
  - Note: Kaggle versions 1-3 remain terminal non-scientific failures, version 4 was superseded by exact-cache diagnostics, and version 5 failed pre-outcome at the missing FP32 BCE boundary. Protocol v8 froze that numerical correction without changing data, arms, seeds, budgets, endpoints, or outer-test rules. Version 6 then completed and reconciled both declared arms on the exact private 31-record cache using dual Tesla T4 admission and BF16 model autocast with FP32 loss. Precision parity passed for both arms, peak memory was 1.50 GB, and the two-epoch qualification took 31.99 seconds total. This is compute qualification only: 2/2 pilot slots passed, 0 P1.05 scientific slots ran, and no outer-test outcome was opened.
- [ ] **P1.05 · EXTERNALLY_BLOCKED** — Execute 125-slot matrix (owner: `engineering`; gate: `D`; depends on: P1.04)
  - Evidence: `scripts/run_p1_matrix.py`, `tests/test_p1_matrix_runner.py`, `results/conference_ready_20261207/P1/matrix_dispatch_v1/readiness_receipt.json`, `results/conference_ready_20261207/P1/resource_admission_v1/receipt.json`, `scripts/freeze_p1_baselines.py`, `scripts/run_p1_baselines.py`, `tests/test_p1_baselines.py`, `results/conference_ready_20261207/P1/baseline_protocol_v1/p1_baselines.json`, `results/conference_ready_20261207/P1/baseline_protocol_v1/receipt.json`, `results/conference_ready_20261207/P1/baseline_dispatch_v1/readiness_receipt.json`
  - Note: The full v8 learned runner and reconciler verify all 125 immutable slots, advance 375 synchronized source shadows, enforce common-epoch selection and outcome-blind rotating refits, open each outer fold once, support all five registered learned arms, hash-revalidate cached artifacts, and refuse partial completion. The four registered deterministic/kernel comparators are now also fully specified before outcomes: constant and nonincreasing rates plus nested ridge and RBF use exact grids, three frozen source-only inner rotations, parent-balanced selection and five outer evaluations, which cannot open until all learned slots reconcile. Eighteen focused learned/baseline tests pass. P1.04 measured 0.239636 T4 GPU-hours per projected 120-epoch shadow; the 375 shadows project to 89.864 GPU-hours, or 112.329 with contingency, before 125 final refits. No provider-specific full-matrix budget or durable capacity is approved. P1.05 remains at 0/375 shadows, 0/125 learned final slots and 0/20 baseline outer evaluations; no outer-test outcome was opened.
- [ ] **P1.06 · PLANNED** — Run frozen image interventions (owner: `engineering`; gate: `D`; depends on: P1.05)
  - Evidence: `scripts/freeze_p1_interventions.py`, `scripts/run_p1_interventions.py`, `tests/test_p1_interventions.py`, `results/conference_ready_20261207/P1/intervention_protocol_v1/p1_interventions.json`, `results/conference_ready_20261207/P1/intervention_protocol_v1/receipt.json`, `results/conference_ready_20261207/P1/intervention_dispatch_v1/readiness_receipt.json`
  - Note: The exact six-condition inference-only protocol and runner are frozen before P1.05 outcomes exist. Across all 125 final checkpoints they declare 750 evaluations with deterministic parent-level image shuffle, temporal mean, fixed 3x3 blur, full image removal, repeated-first-frame and parent-seeded time permutation. The runner reuses each checkpoint and fitted standardizer byte-for-byte, requires clean-replay prediction parity, permits no refit or model selection, hash-revalidates cached artifacts, and separates P1.07 effect analysis. Ten focused tests plus Ruff, py_compile and live binding verification pass. This is readiness only: P1.05 is incomplete, P1.06 remains planned with 0/125 slots and 0/750 intervention evaluations, and no P1.06 outcome was opened.
- [ ] **P1.07 · PLANNED** — Analyze parent-level effects (owner: `engineering_and_statistician`; gate: `D`; depends on: P1.05, P1.06)
  - Evidence: `scripts/freeze_p1_effect_analysis.py`, `scripts/run_p1_effect_analysis.py`, `tests/test_p1_effect_analysis.py`, `results/conference_ready_20261207/P1/analysis_protocol_v1/p1_analysis.json`, `results/conference_ready_20261207/P1/analysis_protocol_v1/receipt.json`, `results/conference_ready_20261207/P1/analysis_readiness_v1/receipt.json`
  - Note: The parent-level analysis is frozen before any matrix/intervention outcome exists. It pairs bounded temporal against bounded numerical within parent, horizon and seed; treats seeds as within-parent optimization repeats; uses a 10,000-replicate parent bootstrap; fails closed on any eligible prediction failure; reports absolute learned/baseline performance, NLL, quantile-integrated CRPS, coverage, width, horizons, paired harm, all six intervention effects and cell-line/treatment strata; and states that the single-source cohort cannot supply a laboratory contrast. Missing-image and shuffled-image harm are required for an image-utility signal. No independent practical margin exists, so even favorable development evidence cannot authorize promotion. Twelve focused tests plus Ruff, py_compile and live binding verification pass. This is readiness only: P1.07 has not started and produced no estimate, interval, or decision.
- [ ] **P1.08 · PLANNED** — Independent refit and replay (owner: `independent_reviewer`; gate: `E`; depends on: P1.07)
- [ ] **P1.09 · PLANNED** — Freeze P1 decision (owner: `author`; gate: `E`; depends on: P1.08)

## P2

- [ ] **P2.01 · PLANNED** — Verify FFT and scale metadata (owner: `engineering`; gate: `B`; depends on: P0.12)
- [x] **P2.02 · PASSED** — Implement matched spatial filter control (owner: `engineering`; gate: `A`; depends on: P2.01)
  - Evidence: `results/conference_ready_20261207/P2/spatial_control_v1/receipt.json`
  - Note: Implemented and synthetically qualified out of dependency order; P2.01 still blocks scientific dispatch and physical-scale claims.
- [x] **P2.03 · PASSED** — Freeze 150-slot protocol (owner: `engineering_and_statistician`; gate: `B`; depends on: P1.03, P2.02)
  - Evidence: `results/conference_ready_20261207/P2/protocol_v2/p2_protocol.json`, `results/conference_ready_20261207/P2/protocol_v2/receipt.json`
  - Note: Protocol v2 rebinds the unchanged six-arm, five-fold, five-seed, 150-slot design to P1 v8's pre-outcome FP32-loss correction. No spectral slot or outer-test outcome was opened; contrasts, cycles-per-pixel claim limits, and 450-shadow budget are unchanged. Dispatch remains blocked by P0.12 and P1.04.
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
  - Evidence: `results/conference_ready_20261207/P3/transfer_stage1_v2/p3_transfer_stage1.json`, `results/conference_ready_20261207/P3/transfer_stage1_v2/receipt.json`
  - Note: Protocol v2 rebinds the unchanged 80-slot transfer matrix to P1 v8 and all five hash-verified P3 checkpoints. The 75 pretrained-policy slots, five scratch controls, 240 inner shadows, policies, seeds, budgets, and outer-test rules are unchanged; 0 transfer slots ran and no outer-test outcome opened.
- [ ] **P3.05 · EXTERNALLY_QUEUED** — Run stage one and select policy (owner: `engineering`; gate: `D`; depends on: P3.04)
  - Evidence: `scripts/run_p3_transfer_stage1.py`, `tests/test_p3_transfer_stage1_runner.py`, `scripts/kaggle_p3_transfer_stage1.py`, `configs/conference_ready/p3_transfer_stage1_kaggle_metadata.json`, `tests/test_kaggle_p3_transfer_stage1.py`, `scripts/validate_p3_transfer_slot_export.py`, `tests/test_validate_p3_transfer_slot_export.py`, `results/conference_ready_20261207/P3/transfer_stage1_v2/receipt.json`, `results/conference_ready_20261207/P3/transfer_stage1_dispatch_v2/local_launcher_readiness.json`, `results/conference_ready_20261207/P3/transfer_stage1_dispatch_v2/external_dispatch_blocker.json`, `results/conference_ready_20261207/P3/transfer_stage1_dispatch_v2/authorization_granted_20261213.json`, `results/conference_ready_20261207/P3/transfer_stage1_dispatch_v2/attempt_01_queued.json`, `results/conference_ready_20261207/P3/transfer_stage1_dispatch_v2/attempt_01_queue_observation_01.json`, `results/conference_ready_20261207/P3/transfer_stage1_dispatch_v2/attempt_01_queue_observation_02.json`, `results/conference_ready_20261207/P3/transfer_stage1_dispatch_v2/attempt_01_queue_observation_03.json`, `results/conference_ready_20261207/P3/transfer_stage1_dispatch_v2/attempt_01_queue_observation_04.json`, `results/conference_ready_20261207/P3/transfer_stage1_dispatch_v2/attempt_01_queue_observation_05.json`, `results/conference_ready_20261207/P3/transfer_stage1_dispatch_v2/attempt_01_queue_observation_06.json`, `results/conference_ready_20261207/P3/transfer_stage1_dispatch_v2/attempt_01_queue_observation_07.json`
  - Note: The historical protocol-disclosure blocker is resolved: the immutable scientific source was published with authorization, and private Kaggle version 1 was accepted for the first declared slot. Kaggle still reported QUEUED at the seven-hour observation, so no fit or scientific result is counted. The launcher binds the exact P1 cache, five hash-verified pretraining checkpoints, frozen P3 protocol/runner bytes, one declared slot and no policy-selection path. The retained-export verifier independently checks every shadow/final artifact hash and refuses partial policy selection. P3.05 remains 0/240 shadows and 0/80 final refits with no observed outer-test opening until terminal output passes admission.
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

The five-seed P3 pretraining matrix completed and independently reconciled 5/5 retained outputs. The selected validation-balanced self-supervised MSE is 0.015323 mean across seeds (sample standard deviation 0.000165). P3 transfer stage one is frozen and locally qualified. The first immutable private-Kaggle slot was accepted as version 1 and remains provider-queued; no transfer fit, outer-test opening, or policy result is counted before terminal artifacts pass admission. The pretraining result is not forecasting or segmentation efficacy. P0 second-host restore, P6 licensing/dependencies, and P7 data/governance/custody inputs remain external gates. The P1 parent folds are verified for exposed development only. No GPU-heavy matrix, confirmation run, release, or submission is complete merely because it appears here.

This file is generated from `docs/CONFERENCE_READY_EXECUTION_LEDGER_20261207.json`. Update the ledger only when the required evidence exists, then rerun this generator.
