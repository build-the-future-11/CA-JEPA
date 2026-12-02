# WorldCastr current workstreams

Snapshot: 2026-12-02. **186 source records.**

Underlying source dates: 2026-12-01. These dates are distinct from the consolidation date.

Statuses retain the source wording and date. Checked boxes mean only the stated source-reported acceptance; this consolidation did not rerun tests or scientific studies. Historical/catalog rows are not distinct verified projects. Cross-register overlap is unresolved.

[Return to the master checklist](</Volumes/PRO-BLADE/Stanford-Ben/docs/ALL_PROJECTS_MEGACHECKLIST_20261202.md>)

Source status counts: BLOCKED: 15; CONDITIONAL: 5; DONE: 132; PARTIAL: 32; WAITING_FOR_OUTCOMES: 2.

## WorldCastr — 1. Scope, evidence and reproducibility

- [x] **WC:WC-001 · DONE** — Preserve existing Mega checkpoints, prior weather results and failed runs.
  Done when: Preserve existing Mega checkpoints, prior weather results and failed runs.
  Source note / next action: Original source/checklist preserved; all prior result directories retained.
  Source/evidence: [BEFORE.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/BEFORE.json>).


- [x] **WC:WC-002 · DONE** — Prepare the 45-run FX speed/capacity matrix; configuration syntax and hashes checked.
  Done when: Prepare the 45-run FX speed/capacity matrix; configuration syntax and hashes checked.
  Source note / next action: Prepared plans exist; preparation is distinct from execution.
  Source/evidence: [EXPERIMENT_MATRIX.json](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/plans/speed_quality_20261201/EXPERIMENT_MATRIX.json>), [PROGRAM.json](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/plans/regional_multidomain_20261201/PROGRAM.json>).


- [x] **WC:WC-003 · DONE** — Prepare regional multi-domain program and work plan.
  Done when: Prepare regional multi-domain program and work plan.
  Source note / next action: Prepared plans exist; preparation is distinct from execution.
  Source/evidence: [EXPERIMENT_MATRIX.json](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/plans/speed_quality_20261201/EXPERIMENT_MATRIX.json>), [PROGRAM.json](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/plans/regional_multidomain_20261201/PROGRAM.json>).


- [x] **WC:WC-004 · DONE** — Freeze exact model scope: implemented full Mega versus optional and unimplemented research branches.
  Done when: Freeze exact model scope: implemented full Mega versus optional and unimplemented research branches.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [x] **WC:WC-005 · DONE** — Bind every new run to source, configuration, data, environment and checkpoint hashes.
  Done when: Bind every new run to source, configuration, data, environment and checkpoint hashes.
  Source note / next action: Serial registered runs bind commands, source/config/data, versions, seed, outputs, timing and supervision; comparator fairness remains family-scoped.
  Source/evidence: [execute.py](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/execute.py>), [REGISTRATION.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/REGISTRATION.json>), [LEDGER.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/LEDGER.json>).


- [x] **WC:WC-006 · DONE** — Reverify current source before executing changed code; do not reuse stale qualification receipts.
  Done when: Reverify current source before executing changed code; do not reuse stale qualification receipts.
  Source note / next action: 287 tests passed on the changed source before registered fits.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/receipt.json>), [tests.xml](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/tests.xml>).


- [x] **WC:WC-007 · DONE** — Create one execution ledger with NOT_RUN, RUNNING, COMPLETE, FAILED, RESOURCE_REFUSED and INCONCLUSIVE statuses.
  Done when: Create one execution ledger with NOT_RUN, RUNNING, COMPLETE, FAILED, RESOURCE_REFUSED and INCONCLUSIVE statuses.
  Source note / next action: Serial registered runs bind commands, source/config/data, versions, seed, outputs, timing and supervision; comparator fairness remains family-scoped.
  Source/evidence: [execute.py](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/execute.py>), [REGISTRATION.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/REGISTRATION.json>), [LEDGER.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/LEDGER.json>).


- [x] **WC:WC-008 · DONE** — Record actual commands, seeds, durations, hardware, memory, failures and immutable outputs.
  Done when: Record actual commands, seeds, durations, hardware, memory, failures and immutable outputs.
  Source note / next action: Serial registered runs bind commands, source/config/data, versions, seed, outputs, timing and supervision; comparator fairness remains family-scoped.
  Source/evidence: [execute.py](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/execute.py>), [REGISTRATION.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/REGISTRATION.json>), [LEDGER.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/LEDGER.json>).


- [x] **WC:WC-009 · DONE** — Keep engineering correctness, forecasting skill, independent replication and deployment readiness separate.
  Done when: Keep engineering correctness, forecasting skill, independent replication and deployment readiness separate.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


## WorldCastr — 2. Resource admission and execution

- [x] **WC:WC-010 · DONE** — Resolve current local memory admission failure before training; the first new FX control did not train.
  Done when: Resolve current local memory admission failure before training; the first new FX control did not train.
  Source note / next action: Telemetry access restored; unchanged admission policy admitted this run. Future jobs still require fresh admission.
  Source/evidence: [admission.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/admission.json>), [supervision.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/supervision.json>).


- [x] **WC:WC-011 · DONE** — Inspect memory telemetry availability and host paging without weakening existing limits.
  Done when: Inspect memory telemetry availability and host paging without weakening existing limits.
  Source note / next action: Telemetry access restored; unchanged admission policy admitted this run. Future jobs still require fresh admission.
  Source/evidence: [admission.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/admission.json>), [supervision.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/supervision.json>).


- [ ] **WC:WC-012 · CONDITIONAL** — Use another execution environment only after resource availability, costs and authorization are established.
  Done when: Use another execution environment only after resource availability, costs and authorization are established.
  Source note / next action: Local execution is admitted. No paid or alternative execution environment has been launched.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>).


- [x] **WC:WC-013 · DONE** — Keep runs serial until concurrent memory capacity is measured.
  Done when: Keep runs serial until concurrent memory capacity is measured.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [x] **WC:WC-014 · DONE** — Retain worker memory limit, reserve, timeout and backpressure controls.
  Done when: Retain worker memory limit, reserve, timeout and backpressure controls.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [x] **WC:WC-015 · DONE** — Record resource refusals as unexecuted work, not scientific failures.
  Done when: Record resource refusals as unexecuted work, not scientific failures.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [x] **WC:WC-016 · DONE** — Measure cold-start and warm-start costs separately.
  Done when: Measure cold-start and warm-start costs separately.
  Source note / next action: Bounded split/label/manifest/payload/freeze-aware clone-on-read cache verified. Three paired 1,000-update runs match model, optimizer/trainer and all 22 draw tensors exactly. In-process first/warm loading and fresh-process timing measured; OS disk cache uncontrolled.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/cache_comparison/RESULTS.json>), [receipt.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/cache_verification/receipt.json>).


## WorldCastr — 3. Training speed and capacity

- [x] **WC:WC-017 · DONE** — Profile data preparation, encoder, JEPA, dynamics, posterior, flow, likelihood, auxiliary gradients, optimizer and checkpointing.
  Done when: Profile data preparation, encoder, JEPA, dynamics, posterior, flow, likelihood, auxiliary gradients, optimizer and checkpointing.
  Source note / next action: Instrumented workflow and full call statistics retained separately from uninstrumented timing.
  Source/evidence: [PROFILE.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/profile/PROFILE.json>), [profile.pstats](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/profile/profile.pstats>), [PROFILE_PHASES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/PROFILE_PHASES.json>).


- [x] **WC:WC-018 · DONE** — Profile expert fitting, retrieval, Canvas, forecasting and scoring separately.
  Done when: Profile expert fitting, retrieval, Canvas, forecasting and scoring separately.
  Source note / next action: Instrumented workflow and full call statistics retained separately from uninstrumented timing.
  Source/evidence: [PROFILE.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/profile/PROFILE.json>), [profile.pstats](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/profile/profile.pstats>), [PROFILE_PHASES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/PROFILE_PHASES.json>).


- [x] **WC:WC-019 · DONE** — Measure uninstrumented timing; do not use profiling overhead as benchmark runtime.
  Done when: Measure uninstrumented timing; do not use profiling overhead as benchmark runtime.
  Source note / next action: Serial registered runs bind commands, source/config/data, versions, seed, outputs, timing and supervision; comparator fairness remains family-scoped.
  Source/evidence: [execute.py](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/execute.py>), [REGISTRATION.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/REGISTRATION.json>), [LEDGER.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/LEDGER.json>).


- [x] **WC:WC-020 · DONE** — Audit redundant gradient computations and parameter copies, including every-update auxiliary diagnostics.
  Done when: Audit redundant gradient computations and parameter copies, including every-update auxiliary diagnostics.
  Source note / next action: Identified repeated path/hash work and parameter-copy diagnostics; parameter copies now follow the configured diagnostic interval. Required auxiliary gradients remain.
  Source/evidence: [mega_training.py](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/kronos/mega_training.py>), [PROFILE_PHASES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/PROFILE_PHASES.json>).


- [x] **WC:WC-021 · DONE** — Cache split-safe preprocessing and unchanged artifacts with identity checks.
  Done when: Cache split-safe preprocessing and unchanged artifacts with identity checks.
  Source note / next action: Bounded split/label/manifest/payload/freeze-aware clone-on-read cache verified. Three paired 1,000-update runs match model, optimizer/trainer and all 22 draw tensors exactly. In-process first/warm loading and fresh-process timing measured; OS disk cache uncontrolled.
  Dependencies (source IDs): WC-020; WC-022.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/cache_comparison/RESULTS.json>), [receipt.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/cache_verification/receipt.json>).


- [x] **WC:WC-022 · DONE** — Validate numerical equivalence for intended semantics-preserving optimizations.
  Done when: Validate numerical equivalence for intended semantics-preserving optimizations.
  Source note / next action: Bounded split/label/manifest/payload/freeze-aware clone-on-read cache verified. Three paired 1,000-update runs match model, optimizer/trainer and all 22 draw tensors exactly. In-process first/warm loading and fresh-process timing measured; OS disk cache uncontrolled.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/cache_comparison/RESULTS.json>), [receipt.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/cache_verification/receipt.json>).


- [x] **WC:WC-023 · DONE** — Implement monotonic time-budget control with atomic checkpointing and recorded overshoot.
  Done when: Implement monotonic time-budget control with atomic checkpointing and recorded overshoot.
  Source note / next action: Inclusive monotonic budget, atomic checkpoint publication, missed-budget refusal and exact resumed model/optimizer/RNG/episode-order checks implemented and tested.
  Source/evidence: [budget.py](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/kronos/budget.py>), [test_resume.py](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/tests/test_resume.py>), [tests.xml](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/tests.xml>).


- [x] **WC:WC-024 · DONE** — Verify exact continuation, optimizer state, RNG state and episode order.
  Done when: Verify exact continuation, optimizer state, RNG state and episode order.
  Source note / next action: Inclusive monotonic budget, atomic checkpoint publication, missed-budget refusal and exact resumed model/optimizer/RNG/episode-order checks implemented and tested.
  Source/evidence: [budget.py](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/kronos/budget.py>), [test_resume.py](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/tests/test_resume.py>), [tests.xml](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/tests.xml>).


- [x] **WC:WC-025 · DONE** — Run three screen variants across three paired seeds (9 fits).
  Done when: Run three screen variants across three paired seeds (9 fits).
  Source note / next action: All nine registered screen fits completed.
  Source/evidence: [LEDGER.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/LEDGER.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/RESULTS.json>).


- [x] **WC:WC-026 · DONE** — Run width/latent 16/8, 32/16 and 64/32 at 150, 300, 600 and 1000 updates across three seeds (up to 36 fits).
  Done when: Run width/latent 16/8, 32/16 and 64/32 at 150, 300, 600 and 1000 updates across three seeds (up to 36 fits).
  Source note / next action: {'COMPLETE': 36}
  Source/evidence: [LEDGER.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/capacity_curve/LEDGER.json>).


- [x] **WC:WC-027 · DONE** — Plot development score against elapsed time and updates; assess convergence.
  Done when: Plot development score against elapsed time and updates; assess convergence.
  Source note / next action: Complete score/time/update and seed-level coverage curves produced. More updates did not demonstrate consistent convergence to better held-out-development skill.
  Dependencies (source IDs): WC-026.
  Source/evidence: [capacity.png](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/figures/capacity.png>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/capacity_curve/RESULTS.json>).


- [x] **WC:WC-028 · DONE** — Compare reference and selected candidate at 60, 180 and 300 seconds across three seeds (18 conditional fits).
  Done when: Compare reference and selected candidate at 60, 180 and 300 seconds across three seeds (18 conditional fits).
  Source note / next action: 17 original cells completed; final cell separately registered on independently acquired, numerically identical Board data after the rights hold. Data provenance amendment retained; actual consumption can differ from equal allowed deadlines. Replacement: {'COMPLETE': 1}
  Dependencies (source IDs): WC-023; WC-026.
  Source/evidence: [LEDGER.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/equal_time/LEDGER.json>), [LEDGER.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/equal_time_direct/LEDGER.json>), [BOARD_EXECUTION_PLAN.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/BOARD_EXECUTION_PLAN.json>).


- [x] **WC:WC-029 · DONE** — Count checkpoint selection/evaluation within the training budget when performed during training.
  Done when: Count checkpoint selection/evaluation within the training budget when performed during training.
  Source note / next action: Serial registered runs bind commands, source/config/data, versions, seed, outputs, timing and supervision; comparator fairness remains family-scoped.
  Source/evidence: [execute.py](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/execute.py>), [REGISTRATION.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/REGISTRATION.json>), [LEDGER.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/LEDGER.json>).


- [x] **WC:WC-030 · DONE** — Report complete workflow time independently of the five-minute training target.
  Done when: Report complete workflow time independently of the five-minute training target.
  Source note / next action: Serial registered runs bind commands, source/config/data, versions, seed, outputs, timing and supervision; comparator fairness remains family-scoped.
  Source/evidence: [execute.py](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/execute.py>), [REGISTRATION.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/REGISTRATION.json>), [LEDGER.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/LEDGER.json>).


- [ ] **WC:WC-031 · CONDITIONAL** — Test accelerator, mixed precision or compilation only after profiling supports the choice; record startup cost and numerical differences.
  Done when: Test accelerator, mixed precision or compilation only after profiling supports the choice; record startup cost and numerical differences.
  Source note / next action: Profiling identifies software overhead; no accelerator or mixed-precision qualification claimed.
  Source/evidence: [PROFILE_PHASES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/PROFILE_PHASES.json>).


## WorldCastr — 4. Existing data custody and quality

- [x] **WC:WC-032 · DONE** — Rehash 18 local acquisition artifacts against historical receipts: 18/18 matched.
  Done when: Rehash 18 local acquisition artifacts against historical receipts: 18/18 matched.
  Source note / next action: All 18 retained acquisition artifacts rehashed against the previous inventory and matched.
  Source/evidence: [ACQUISITION_REHASH.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/ACQUISITION_REHASH.json>).


- [x] **WC:WC-033 · DONE** — Build local artifact inventory with existence, size and hash status.
  Done when: Build local artifact inventory with existence, size and hash status.
  Source note / next action: All 18 retained acquisition artifacts rehashed against the previous inventory and matched.
  Source/evidence: [ACQUISITION_REHASH.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/ACQUISITION_REHASH.json>).


- [x] **WC:WC-034 · DONE** — Extract latitude-band assignments for 1,000 frozen NOAA panel stations.
  Done when: Extract latitude-band assignments for 1,000 frozen NOAA panel stations.
  Source note / next action: 1,000 station latitude-band assignments retained; not climate zones.
  Source/evidence: [STATION_REGIONS.json](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/plans/regional_multidomain_20261201/STATION_REGIONS.json>).


- [ ] **WC:WC-035 · BLOCKED** — Recheck remote availability and checksums of the 32 recorded NOAA raw archive shards.
  Done when: Recheck remote availability and checksums of the 32 recorded NOAA raw archive shards.
  Source note / next action: 32 remote shards have historical receipts, but the current session has no Daytona connection to recheck durable objects.
  Source/evidence: [DATA_CARD.md](</Volumes/PRO-BLADE/Worldcaster/cloud_campaign_20261127/DATA_CARD.md>).


- [x] **WC:WC-036 · DONE** — Verify all eight local NOAA NPZ role files against their manifest.
  Done when: Verify all eight local NOAA NPZ role files against their manifest.
  Source note / next action: All eight local NOAA NPZ files match the frozen manifest.
  Source/evidence: [NOAA_HASH_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/NOAA_HASH_AUDIT.json>).


- [ ] **WC:WC-037 · PARTIAL** — Audit units, calendars, time zones, duplicates, missingness, outliers and quality flags.
  Done when: Audit units, calendars, time zones, duplicates, missingness, outliers and quality flags.
  Source note / next action: Units, calendars, duplicates, masks and quality filtering reconciled for all 1,000 retained weather stations, plus earlier FX checks. Historical external-driver clocks/revisions and broader source-specific audits remain incomplete.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/raw_noaa_resume_01/RESULTS.json>), [EXTERNAL_DATA_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/EXTERNAL_DATA_AUDIT.json>), [EXTERNAL_SOURCE_RECONCILIATION.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/EXTERNAL_SOURCE_RECONCILIATION.json>).


- [x] **WC:WC-038 · DONE** — Keep observed dates, release dates, revisions and retrieval dates distinct.
  Done when: Keep observed dates, release dates, revisions and retrieval dates distinct.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [ ] **WC:WC-039 · PARTIAL** — Document data rights, source versions and durable storage requirements.
  Done when: Document data rights, source versions and durable storage requirements.
  Source note / next action: Current FRED terms restrict ML use; original queues stopped and original files/results preserved. Remaining fits use independently downloaded Board H.10 data under its published public-domain default. All 199 base episodes match numerically. FRED-specific permission, other downstream rights and durable off-device custody remain unresolved.
  Source/evidence: [RIGHTS_HOLD.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/RIGHTS_HOLD.json>), [DATASETS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/federal_reserve_h10/DATASETS.json>), [BOARD_EXECUTION_PLAN.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/BOARD_EXECUTION_PLAN.json>).


- [x] **WC:WC-040 · DONE** — Do not equate an artifact count with a complete dataset count.
  Done when: Do not equate an artifact count with a complete dataset count.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [ ] **WC:WC-041 · PARTIAL** — Replace assumed availability delays with verified vintage evidence where obtainable.
  Done when: Replace assumed availability delays with verified vintage evidence where obtainable.
  Source note / next action: 597 original series/origin contexts audited: 435 matched, 159 unavailable, 3 discrepant. Separate cohort verifies 88 training contexts and fitting labels at role cutoffs. Original data and first-release uncertainty retained.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/vintage_audit_curl/RESULTS.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verified_fx/RESULTS.json>).


- [x] **WC:WC-042 · DONE** — Keep revised-history experiments explicitly labelled retrospective.
  Done when: Keep revised-history experiments explicitly labelled retrospective.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


## WorldCastr — 5. FX experiment data

- [x] **WC:WC-043 · DONE** — Revalidate DEXUSEU, DEXUSUK and DEXJPUS inputs, positive support and log/native transforms.
  Done when: Revalidate DEXUSEU, DEXUSUK and DEXJPUS inputs, positive support and log/native transforms.
  Source note / next action: All 199 payloads verified; 142 train, 23 selection, 12 calibration and 22 reused evaluation episodes; train-only native scales independently recomputed.
  Source/evidence: [FX_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/FX_AUDIT.json>).


- [x] **WC:WC-044 · DONE** — Audit the 32-observation contexts and 7/14/21/28-calendar-day targets.
  Done when: Audit the 32-observation contexts and 7/14/21/28-calendar-day targets.
  Source note / next action: All 199 payloads verified; 142 train, 23 selection, 12 calibration and 22 reused evaluation episodes; train-only native scales independently recomputed.
  Source/evidence: [FX_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/FX_AUDIT.json>).


- [x] **WC:WC-045 · DONE** — Verify train-only scaling and residual coordinates.
  Done when: Verify train-only scaling and residual coordinates.
  Source note / next action: All 199 payloads verified; 142 train, 23 selection, 12 calibration and 22 reused evaluation episodes; train-only native scales independently recomputed.
  Source/evidence: [FX_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/FX_AUDIT.json>).


- [x] **WC:WC-046 · DONE** — Preserve 142 training, 23 selection, 12 calibration and 22 reused evaluation examples as the current protocol roster.
  Done when: Preserve 142 training, 23 selection, 12 calibration and 22 reused evaluation examples as the current protocol roster.
  Source note / next action: All 199 payloads verified; 142 train, 23 selection, 12 calibration and 22 reused evaluation episodes; train-only native scales independently recomputed.
  Source/evidence: [FX_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/FX_AUDIT.json>).


- [x] **WC:WC-047 · DONE** — Treat the reused 22 evaluation origins as development evidence for new model selection.
  Done when: Treat the reused 22 evaluation origins as development evidence for new model selection.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [x] **WC:WC-048 · DONE** — Assess longer contexts and denser origins in a separate registered experiment.
  Done when: Assess longer contexts and denser origins in a separate registered experiment.
  Source note / next action: Amended direct-Board study: three seeds each for base/context64/denser-training cohorts, with chronological role purge. ALFRED-based as-of cohort is separately held for rights review and is not counted as executed. {'COMPLETE': 9}
  Dependencies (source IDs): WC-025.
  Source/evidence: [LEDGER.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/data_expansion_runs/LEDGER.json>), [DATA_EXPANSION_CONTRACTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/DATA_EXPANSION_CONTRACTS.json>), [BOARD_EXECUTION_PLAN.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/BOARD_EXECUTION_PLAN.json>).


- [x] **WC:WC-049 · DONE** — Purge overlapping labels and account for dependence when expanding origins.
  Done when: Purge overlapping labels and account for dependence when expanding origins.
  Source note / next action: Amended direct-Board study: three seeds each for base/context64/denser-training cohorts, with chronological role purge. ALFRED-based as-of cohort is separately held for rights review and is not counted as executed. {'COMPLETE': 9}
  Dependencies (source IDs): WC-048.
  Source/evidence: [LEDGER.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/data_expansion_runs/LEDGER.json>), [DATA_EXPANSION_CONTRACTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/DATA_EXPANSION_CONTRACTS.json>), [BOARD_EXECUTION_PLAN.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/BOARD_EXECUTION_PLAN.json>).


- [ ] **WC:WC-050 · BLOCKED** — Acquire untouched confirmation inputs and prospective outcomes before claiming new confirmation.
  Done when: Acquire untouched confirmation inputs and prospective outcomes before claiming new confirmation.
  Source note / next action: Need verified release/vintage evidence, a frozen untouched dataset and/or independent custodian; current revised-history artifacts do not satisfy this requirement.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>).


## WorldCastr — 6. NOAA and weather model integration

- [x] **WC:WC-051 · DONE** — Build a latest-Mega adapter for the frozen monthly NOAA panels.
  Done when: Build a latest-Mega adapter for the frozen monthly NOAA panels.
  Source note / next action: Latest-Mega NOAA adapter qualified on a metadata-selected eight-station subset, with 122 round-trip/mask/causal/target-isolation checks. Full 1,000-station training is not claimed.
  Source/evidence: [weather_adapter.py](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/weather_adapter.py>), [receipt.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/noaa_subset/receipt.json>).


- [x] **WC:WC-052 · DONE** — Preserve station identity, coordinates, masks, units and role boundaries in conversion.
  Done when: Preserve station identity, coordinates, masks, units and role boundaries in conversion.
  Source note / next action: Latest-Mega NOAA adapter qualified on a metadata-selected eight-station subset, with 122 round-trip/mask/causal/target-isolation checks. Full 1,000-station training is not claimed.
  Source/evidence: [weather_adapter.py](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/weather_adapter.py>), [receipt.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/noaa_subset/receipt.json>).


- [x] **WC:WC-053 · DONE** — Preserve the monthly mean of daily TMIN/TMAX midpoint definition; do not label it NOAA TAVG.
  Done when: Preserve the monthly mean of daily TMIN/TMAX midpoint definition; do not label it NOAA TAVG.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [x] **WC:WC-054 · DONE** — Validate blank quality flags and monthly completeness policy.
  Done when: Validate blank quality flags and monthly completeness policy.
  Source note / next action: Current raw reconstruction matches all 1,000 stations under blank TMIN/TMAX quality flags and monthly max(20 days,80% of calendar days) completeness. All masks and values agree at the frozen tolerances. Historical publication vintages are a separate open gate.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/raw_noaa_resume_01/RESULTS.json>).


- [x] **WC:WC-055 · DONE** — Test schema round-trip, causal availability and no-future-input contracts.
  Done when: Test schema round-trip, causal availability and no-future-input contracts.
  Source note / next action: Latest-Mega NOAA adapter qualified on a metadata-selected eight-station subset, with 122 round-trip/mask/causal/target-isolation checks. Full 1,000-station training is not claimed.
  Source/evidence: [weather_adapter.py](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/weather_adapter.py>), [receipt.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/noaa_subset/receipt.json>).


- [ ] **WC:WC-056 · PARTIAL** — Reproduce seasonal climatology, persistence and prior frozen weather ensemble on matching data.
  Done when: Reproduce seasonal climatology, persistence and prior frozen weather ensemble on matching data.
  Source note / next action: Amended missing-context baseline completed; original failure preserved. Exact old frozen ensemble replay remains open.
  Dependencies (source IDs): WC-051.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/weather_baselines_v2/RESULTS.json>), [worker.log](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/supervision/weather_baselines/worker.log>).


- [x] **WC:WC-057 · DONE** — Run latest Mega weather development training only after adapter qualification.
  Done when: Run latest Mega weather development training only after adapter qualification.
  Source note / next action: Latest Mega completed eight-station development workflow; not full-panel or independent weather validation.
  Dependencies (source IDs): WC-055.
  Source/evidence: [summary.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/weather_run/summary.json>).


- [ ] **WC:WC-058 · PARTIAL** — Evaluate station transfer with explicitly permitted training-history normalization.
  Done when: Evaluate station transfer with explicitly permitted training-history normalization.
  Source note / next action: Masked seasonal path now has full-panel and geographically disjoint development checks with explicit local training-history normalization; five latitude-band exclusions executed. Full Mega masked integration and independent regional confirmation remain open.
  Dependencies (source IDs): WC-057.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/weather_masked_02/RESULTS.json>).


- [x] **WC:WC-059 · DONE** — Treat previously exposed weather confirmation outcomes as development evidence for redesign.
  Done when: Treat previously exposed weather confirmation outcomes as development evidence for redesign.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [x] **WC:WC-060 · DONE** — Retain the earlier negative weather result: selected candidate lost to the frozen ensemble.
  Done when: Retain the earlier negative weather result: selected candidate lost to the frozen ensemble.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [x] **WC:WC-061 · DONE** — Create fresh weather confirmation and prospective protocols; do not infer price skill from weather scores.
  Done when: Create fresh weather confirmation and prospective protocols; do not infer price skill from weather scores.
  Source note / next action: Future FX/weather confirmation and prospective protocols specify minimum useful gain, paired block inference, coverage guards, support, custody, maturity and abstention. Candidate/data freeze and execution remain separate open gates.
  Dependencies (source IDs): WC-057; WC-050.
  Source/evidence: [CONFIRMATION_PROTOCOL.txt](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/CONFIRMATION_PROTOCOL.txt>).


## WorldCastr — 7. Geographic coverage and regional reporting

- [x] **WC:WC-062 · DONE** — Verify country assignments using authoritative station metadata/code mapping.
  Done when: Verify country assignments using authoritative station metadata/code mapping.
  Source note / next action: All 1,000 stations have explicit country/reporting-group assignments and coverage. Version-pinned climate grid assigns 973; 27 no-land cells remain unassigned. Roster is 850 northern/150 southern; South Asia has one station.
  Source/evidence: [COUNTRY_ASSIGNMENTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/COUNTRY_ASSIGNMENTS.json>), [CLIMATE_ASSIGNMENTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/CLIMATE_ASSIGNMENTS.json>), [REGIONAL_COVERAGE.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/REGIONAL_COVERAGE.json>).


- [x] **WC:WC-063 · DONE** — Assign climate zones using a versioned independent classification; latitude bands are not climate zones.
  Done when: Assign climate zones using a versioned independent classification; latitude bands are not climate zones.
  Source note / next action: All 1,000 stations have explicit country/reporting-group assignments and coverage. Version-pinned climate grid assigns 973; 27 no-land cells remain unassigned. Roster is 850 northern/150 southern; South Asia has one station.
  Source/evidence: [COUNTRY_ASSIGNMENTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/COUNTRY_ASSIGNMENTS.json>), [CLIMATE_ASSIGNMENTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/CLIMATE_ASSIGNMENTS.json>), [REGIONAL_COVERAGE.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/REGIONAL_COVERAGE.json>).


- [x] **WC:WC-064 · DONE** — Publish counts, years, missingness and variable coverage per region.
  Done when: Publish counts, years, missingness and variable coverage per region.
  Source note / next action: All 1,000 stations have explicit country/reporting-group assignments and coverage. Version-pinned climate grid assigns 973; 27 no-land cells remain unassigned. Roster is 850 northern/150 southern; South Asia has one station.
  Source/evidence: [COUNTRY_ASSIGNMENTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/COUNTRY_ASSIGNMENTS.json>), [CLIMATE_ASSIGNMENTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/CLIMATE_ASSIGNMENTS.json>), [REGIONAL_COVERAGE.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/REGIONAL_COVERAGE.json>).


- [x] **WC:WC-065 · DONE** — Audit northern concentration and sparse southern/polar strata.
  Done when: Audit northern concentration and sparse southern/polar strata.
  Source note / next action: All 1,000 stations have explicit country/reporting-group assignments and coverage. Version-pinned climate grid assigns 973; 27 no-land cells remain unassigned. Roster is 850 northern/150 southern; South Asia has one station.
  Source/evidence: [COUNTRY_ASSIGNMENTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/COUNTRY_ASSIGNMENTS.json>), [CLIMATE_ASSIGNMENTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/CLIMATE_ASSIGNMENTS.json>), [REGIONAL_COVERAGE.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/REGIONAL_COVERAGE.json>).


- [x] **WC:WC-066 · DONE** — Set minimum support and precision rules before regional comparisons.
  Done when: Set minimum support and precision rules before regional comparisons.
  Source note / next action: Minimum support and weighting rules recorded before new regional comparisons; exact geographic/climate map must be frozen before confirmation.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>).


- [x] **WC:WC-067 · DONE** — Report North America, Europe, East Asia, South Asia, South America, Africa and Oceania coverage honestly; listed regions are not automatically covered.
  Done when: Report North America, Europe, East Asia, South Asia, South America, Africa and Oceania coverage honestly; listed regions are not automatically covered.
  Source note / next action: All 1,000 stations have explicit country/reporting-group assignments and coverage. Version-pinned climate grid assigns 973; 27 no-land cells remain unassigned. Roster is 850 northern/150 southern; South Asia has one station.
  Source/evidence: [COUNTRY_ASSIGNMENTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/COUNTRY_ASSIGNMENTS.json>), [CLIMATE_ASSIGNMENTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/CLIMATE_ASSIGNMENTS.json>), [REGIONAL_COVERAGE.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/REGIONAL_COVERAGE.json>).


- [x] **WC:WC-068 · DONE** — Score by station/series, supported region, season, horizon and missingness stratum.
  Done when: Score by station/series, supported region, season, horizon and missingness stratum.
  Source note / next action: Station, reporting-region, climate, season, horizon and context-support diagnostics recorded. Supported-region macro/worst metrics explicitly unavailable because the subset fails minimum station support.
  Dependencies (source IDs): WC-057; WC-066.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/all_scores_final/RESULTS.json>), [RESULT_CUBE.jsonl](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/all_scores_final/RESULT_CUBE.jsonl>).


- [x] **WC:WC-069 · DONE** — Report pooled, equal-region macro and worst-supported-region results.
  Done when: Report pooled, equal-region macro and worst-supported-region results.
  Source note / next action: Station, reporting-region, climate, season, horizon and context-support diagnostics recorded. Supported-region macro/worst metrics explicitly unavailable because the subset fails minimum station support.
  Dependencies (source IDs): WC-068.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/all_scores_final/RESULTS.json>), [RESULT_CUBE.jsonl](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/all_scores_final/RESULT_CUBE.jsonl>).


- [x] **WC:WC-070 · DONE** — Freeze regional weights before confirmation.
  Done when: Freeze regional weights before confirmation.
  Source note / next action: Minimum support and weighting rules recorded before new regional comparisons; exact geographic/climate map must be frozen before confirmation.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>).


- [ ] **WC:WC-071 · PARTIAL** — Use geographic transfer tests and leave-region-out studies when sample support permits.
  Done when: Use geographic transfer tests and leave-region-out studies when sample support permits.
  Source note / next action: Masked seasonal path now has full-panel and geographically disjoint development checks with explicit local training-history normalization; five latitude-band exclusions executed. Full Mega masked integration and independent regional confirmation remain open.
  Dependencies (source IDs): WC-058; WC-063.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/weather_masked_02/RESULTS.json>).


- [x] **WC:WC-072 · DONE** — Avoid pseudo-replication from correlated neighboring stations.
  Done when: Avoid pseudo-replication from correlated neighboring stations.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


## WorldCastr — 8. Additional datasets and external drivers

- [ ] **WC:WC-073 · PARTIAL** — Audit NOAA Niño 3.4, AMO, AO, NAO and QBO releases and revision histories before use as inputs.
  Done when: Audit NOAA Niño 3.4, AMO, AO, NAO and QBO releases and revision histories before use as inputs.
  Source note / next action: Contents, periods, units/definitions, missingness and versions audited. Historical release/revision evidence and a usable paired market-driver history remain incomplete. Treasury is a short snapshot; CFTC ends in 2016.
  Source/evidence: [EXTERNAL_DATA_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/EXTERNAL_DATA_AUDIT.json>), [SOURCE_CONTENT_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SOURCE_CONTENT_AUDIT.json>), [SEAICE_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SEAICE_AUDIT.json>).


- [ ] **WC:WC-074 · PARTIAL** — Audit CO2, HadCRUT5, GISTEMP and NSIDC artifacts for intended target/driver roles.
  Done when: Audit CO2, HadCRUT5, GISTEMP and NSIDC artifacts for intended target/driver roles.
  Source note / next action: Contents, periods, units/definitions, missingness and versions audited. Historical release/revision evidence and a usable paired market-driver history remain incomplete. Treasury is a short snapshot; CFTC ends in 2016.
  Source/evidence: [EXTERNAL_DATA_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/EXTERNAL_DATA_AUDIT.json>), [SOURCE_CONTENT_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SOURCE_CONTENT_AUDIT.json>), [SEAICE_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SEAICE_AUDIT.json>).


- [ ] **WC:WC-075 · PARTIAL** — Audit CFTC positioning archive timing, instrument mappings and historical coverage.
  Done when: Audit CFTC positioning archive timing, instrument mappings and historical coverage.
  Source note / next action: Contents, periods, units/definitions, missingness and versions audited. Historical release/revision evidence and a usable paired market-driver history remain incomplete. Treasury is a short snapshot; CFTC ends in 2016.
  Source/evidence: [EXTERNAL_DATA_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/EXTERNAL_DATA_AUDIT.json>), [SOURCE_CONTENT_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SOURCE_CONTENT_AUDIT.json>), [SEAICE_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SEAICE_AUDIT.json>).


- [ ] **WC:WC-076 · PARTIAL** — Determine whether the Treasury snapshot supports the needed history; acquire proper historical/vintage records if not.
  Done when: Determine whether the Treasury snapshot supports the needed history; acquire proper historical/vintage records if not.
  Source note / next action: Contents, periods, units/definitions, missingness and versions audited. Historical release/revision evidence and a usable paired market-driver history remain incomplete. Treasury is a short snapshot; CFTC ends in 2016.
  Source/evidence: [EXTERNAL_DATA_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/EXTERNAL_DATA_AUDIT.json>), [SOURCE_CONTENT_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SOURCE_CONTENT_AUDIT.json>), [SEAICE_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SEAICE_AUDIT.json>).


- [x] **WC:WC-077 · DONE** — Prioritize regional price series and explicit market targets before collecting unrelated data.
  Done when: Prioritize regional price series and explicit market targets before collecting unrelated data.
  Source note / next action: ERCOT North Hub day-ahead price at 1/2/3/7 days selected as planning target; product, version, availability, bounded storage and priorities assessed. Bulk acquisition and price-weather evaluation are not claimed.
  Dependencies (source IDs): WC-083.
  Source/evidence: [DATA_EXPANSION_ASSESSMENT.txt](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/DATA_EXPANSION_ASSESSMENT.txt>).


- [x] **WC:WC-078 · DONE** — Assess ERA5/ERA5-Land, IMERG, ocean temperature and soil-moisture products with bounded regional subsets, storage and availability plans.
  Done when: Assess ERA5/ERA5-Land, IMERG, ocean temperature and soil-moisture products with bounded regional subsets, storage and availability plans.
  Source note / next action: ERCOT North Hub day-ahead price at 1/2/3/7 days selected as planning target; product, version, availability, bounded storage and priorities assessed. Bulk acquisition and price-weather evaluation are not claimed.
  Dependencies (source IDs): WC-039.
  Source/evidence: [DATA_EXPANSION_ASSESSMENT.txt](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/DATA_EXPANSION_ASSESSMENT.txt>).


- [x] **WC:WC-079 · DONE** — Assess seasonal hindcasts/reforecasts separately from realized observations and climate projections.
  Done when: Assess seasonal hindcasts/reforecasts separately from realized observations and climate projections.
  Source note / next action: ERCOT North Hub day-ahead price at 1/2/3/7 days selected as planning target; product, version, availability, bounded storage and priorities assessed. Bulk acquisition and price-weather evaluation are not claimed.
  Dependencies (source IDs): WC-041.
  Source/evidence: [DATA_EXPANSION_ASSESSMENT.txt](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/DATA_EXPANSION_ASSESSMENT.txt>).


- [x] **WC:WC-080 · DONE** — Do not represent CMIP/CORDEX scenarios as historical operational forecasts.
  Done when: Do not represent CMIP/CORDEX scenarios as historical operational forecasts.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [x] **WC:WC-081 · DONE** — Do not claim complete global archives were acquired.
  Done when: Do not claim complete global archives were acquired.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [ ] **WC:WC-082 · PARTIAL** — Register data-expansion ablations separately from architecture changes.
  Done when: Register data-expansion ablations separately from architecture changes.
  Source note / next action: Separate price-only, issued-weather and negative-control design recorded; data/candidate/source freeze requires admissible paired inputs.
  Dependencies (source IDs): WC-073; WC-074; WC-075; WC-076.
  Source/evidence: [DATA_EXPANSION_ASSESSMENT.txt](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/DATA_EXPANSION_ASSESSMENT.txt>).


## WorldCastr — 9. Weather-informed regional prices

- [x] **WC:WC-083 · DONE** — Select an explicit geographically matched market, price target and forecast horizon.
  Done when: Select an explicit geographically matched market, price target and forecast horizon.
  Source note / next action: ERCOT North Hub day-ahead price at 1/2/3/7 days selected as planning target; product, version, availability, bounded storage and priorities assessed. Bulk acquisition and price-weather evaluation are not claimed.
  Source/evidence: [DATA_EXPANSION_ASSESSMENT.txt](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/DATA_EXPANSION_ASSESSMENT.txt>).


- [x] **WC:WC-084 · DONE** — Distinguish energy load from electricity prices; retrospective ERCOT load is not price data.
  Done when: Distinguish energy load from electricity prices; retrospective ERCOT load is not price data.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [ ] **WC:WC-085 · BLOCKED** — Obtain admissible historical price, demand, supply and weather inputs with aligned calendars.
  Done when: Obtain admissible historical price, demand, supply and weather inputs with aligned calendars.
  Source note / next action: Need verified release/vintage evidence, a frozen untouched dataset and/or independent custodian; current revised-history artifacts do not satisfy this requirement.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>).


- [x] **WC:WC-086 · DONE** — Use future-weather forecasts available at issuance; realized future weather belongs only in an oracle diagnostic.
  Done when: Use future-weather forecasts available at issuance; realized future weather belongs only in an oracle diagnostic.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [ ] **WC:WC-087 · BLOCKED** — Compare price-only, price plus local weather, and a registered negative-control weather input.
  Done when: Compare price-only, price plus local weather, and a registered negative-control weather input.
  Source note / next action: Incremental weather/market experiments require the admissible paired issued-weather and price dataset in WC-085; source feasibility work is complete, the paired experimental inputs are not.
  Dependencies (source IDs): WC-085.
  Source/evidence: [DATA_EXPANSION_ASSESSMENT.txt](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/DATA_EXPANSION_ASSESSMENT.txt>).


- [ ] **WC:WC-088 · BLOCKED** — Prevent revised or late external inputs from leaking across issuance cutoffs.
  Done when: Prevent revised or late external inputs from leaking across issuance cutoffs.
  Source note / next action: Need verified release/vintage evidence, a frozen untouched dataset and/or independent custodian; current revised-history artifacts do not satisfy this requirement.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>).


- [ ] **WC:WC-089 · BLOCKED** — Measure incremental forecasting value per region and horizon.
  Done when: Measure incremental forecasting value per region and horizon.
  Source note / next action: Incremental weather/market experiments require the admissible paired issued-weather and price dataset in WC-085; source feasibility work is complete, the paired experimental inputs are not.
  Dependencies (source IDs): WC-087.
  Source/evidence: [DATA_EXPANSION_ASSESSMENT.txt](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/DATA_EXPANSION_ASSESSMENT.txt>).


- [x] **WC:WC-090 · DONE** — Keep business/economic utility evaluation separate from forecasting-score improvement.
  Done when: Keep business/economic utility evaluation separate from forecasting-score improvement.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


## WorldCastr — 10. Competitor roster and fairness

- [x] **WC:WC-091 · DONE** — Reproduce last-price, EWMA and current Mega with matched inputs and horizons.
  Done when: Reproduce last-price, EWMA and current Mega with matched inputs and horizons.
  Source note / next action: Component/EWMA/last-price scores and paired development precision planning computed from preserved actual forecast draws.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/component_scores/RESULTS.json>).


- [ ] **WC:WC-092 · PARTIAL** — Reconcile and reproduce the old finance model; report unavailable if reconstruction fails.
  Done when: Reconcile and reproduce the old finance model; report unavailable if reconstruction fails.
  Source note / next action: Recovered W0/W1 original artifacts, verified 152 hashes, and reconstructed 1,122 original-target forecast scores and ledgers. No matched FX comparison exists because targets/horizons differ. Fresh exact forward prediction replay from historical GPU checkpoints remains unperformed.
  Source/evidence: [OLD_FINANCE_CUSTODY.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/OLD_FINANCE_CUSTODY.json>), [verification.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/old_finance_numeric_01/verification.json>).


- [x] **WC:WC-093 · DONE** — Implement/version-pin ARIMA and Student-t GARCH baselines.
  Done when: Implement/version-pin ARIMA and Student-t GARCH baselines.
  Source note / next action: Conditioned ARIMA and Student-t GARCH complete all 66 cells each; original 42 ARIMA convergence failures retained. No outcome-based parameter search.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/competitors/arima_conditioned/RESULTS.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/competitors/arima/RESULTS.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/competitors/garch/RESULTS.json>).


- [x] **WC:WC-094 · DONE** — Implement quantile LightGBM with causal lag/rolling features.
  Done when: Implement quantile LightGBM with causal lag/rolling features.
  Source note / next action: lightgbm: 66/66 development cells complete; failures retained.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/competitors/lightgbm/RESULTS.json>).


- [x] **WC:WC-095 · DONE** — Add DLinear as a compact neural comparator.
  Done when: Add DLinear as a compact neural comparator.
  Source note / next action: dlinear: 66/66 development cells complete; failures retained.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/competitors/dlinear/RESULTS.json>).


- [x] **WC:WC-096 · DONE** — Add NHITS, PatchTST and DeepAR when runtime and memory permit.
  Done when: Add NHITS, PatchTST and DeepAR when runtime and memory permit.
  Source note / next action: Local compact NHITS, PatchTST and DeepAR each complete 66 cells. These are identified family adapters, not published-budget replications.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/competitors/nhits/RESULTS.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/competitors/patchtst/RESULTS.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/competitors/deepar/RESULTS.json>).


- [ ] **WC:WC-097 · PARTIAL** — Evaluate checkpoint-pinned Chronos and TimesFM in a separate pretrained-model track.
  Done when: Evaluate checkpoint-pinned Chronos and TimesFM in a separate pretrained-model track.
  Source note / next action: Pinned Chronos-Bolt-Tiny: 66/66 cells; license and loading cost recorded. Published TimesFM float32 weights alone exceed the 768 MiB worker cap. Lower precision and exact pretraining overlap/cost remain unqualified.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/competitors/chronos_bolt_tiny/RESULTS.json>), [TIMESFM_RESOURCE_ASSESSMENT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/TIMESFM_RESOURCE_ASSESSMENT.json>).


- [ ] **WC:WC-098 · PARTIAL** — Document external pretraining cost, potential dataset overlap, licenses and cold-loading cost.
  Done when: Document external pretraining cost, potential dataset overlap, licenses and cold-loading cost.
  Source note / next action: Pinned Chronos-Bolt-Tiny: 66/66 cells; license and loading cost recorded. Published TimesFM float32 weights alone exceed the 768 MiB worker cap. Lower precision and exact pretraining overlap/cost remain unqualified.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/competitors/chronos_bolt_tiny/RESULTS.json>), [TIMESFM_RESOURCE_ASSESSMENT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/TIMESFM_RESOURCE_ASSESSMENT.json>).


- [ ] **WC:WC-099 · PARTIAL** — Use common data, forecast horizons and tuning opportunities; report family-specific tuning costs.
  Done when: Use common data, forecast horizons and tuning opportunities; report family-specific tuning costs.
  Source note / next action: Inputs and horizons matched, but compact competitors use fixed configurations while Mega received a capacity screen. Equivalent tuning opportunities are not established.
  Source/evidence: [competitors.py](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/competitors.py>), [REGISTRATION.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/capacity_curve/REGISTRATION.json>).


- [ ] **WC:WC-100 · PARTIAL** — Specify probabilistic output adapters; point predictions alone are not comparable distribution forecasts.
  Done when: Specify probabilistic output adapters; point predictions alone are not comparable distribution forecasts.
  Source note / next action: Executed probabilistic adapters and joint/marginal distinctions recorded; the unexecuted TimesFM route still needs qualification.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/all_scores_final/RESULTS.json>), [EXTENDED_COMPARATORS_PLAN.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/EXTENDED_COMPARATORS_PLAN.json>).


- [x] **WC:WC-101 · DONE** — Require coherent joint samples for multivariate/path scoring.
  Done when: Require coherent joint samples for multivariate/path scoring.
  Source note / next action: Joint samples required; LightGBM marginal quantile track excluded from joint-score comparison. Pretrained and from-scratch evidence separated.
  Source/evidence: [competitors.py](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/competitors.py>), [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>).


- [x] **WC:WC-102 · DONE** — Separate zero-shot, fine-tuned and from-scratch results.
  Done when: Separate zero-shot, fine-tuned and from-scratch results.
  Source note / next action: Joint samples required; LightGBM marginal quantile track excluded from joint-score comparison. Pretrained and from-scratch evidence separated.
  Source/evidence: [competitors.py](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/competitors.py>), [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>).


- [ ] **WC:WC-103 · PARTIAL** — Freeze competitor versions and hyperparameter-selection budgets before confirmation.
  Done when: Freeze competitor versions and hyperparameter-selection budgets before confirmation.
  Source note / next action: Implemented comparator versions and fixed development hyperparameters recorded. Matched tuning budgets and exact confirmation roster are not frozen.
  Dependencies (source IDs): WC-093; WC-094; WC-095; WC-096; WC-097.
  Source/evidence: [EXTENDED_COMPARATORS_PLAN.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/EXTENDED_COMPARATORS_PLAN.json>), [CONFIRMATION_PROTOCOL.txt](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/CONFIRMATION_PROTOCOL.txt>).


## WorldCastr — 11. Ablations and architectural obligations

- [x] **WC:WC-104 · DONE** — Build FX ablation runner rather than assuming the synthetic campaign handles FX.
  Done when: Build FX ablation runner rather than assuming the synthetic campaign handles FX.
  Source note / next action: {'COMPLETE': 24}
  Dependencies (source IDs): WC-026.
  Source/evidence: [LEDGER.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/fx_ablations/LEDGER.json>).


- [x] **WC:WC-105 · DONE** — Run full versus no JEPA, no episodic/geometry, no symbolic, no Threader, no injector, no auxiliary control and fixed geometry (24 conditional fits).
  Done when: Run full versus no JEPA, no episodic/geometry, no symbolic, no Threader, no injector, no auxiliary control and fixed geometry (24 conditional fits).
  Source note / next action: {'COMPLETE': 24}
  Dependencies (source IDs): WC-104.
  Source/evidence: [LEDGER.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/fx_ablations/LEDGER.json>).


- [x] **WC:WC-106 · DONE** — Refit Canvas after every candidate-roster change.
  Done when: Refit Canvas after every candidate-roster change.
  Source note / next action: {'COMPLETE': 24}
  Dependencies (source IDs): WC-104.
  Source/evidence: [LEDGER.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/fx_ablations/LEDGER.json>).


- [x] **WC:WC-107 · DONE** — Execute the existing 12-arm/3-seed synthetic development study separately (36 planned fits).
  Done when: Execute the existing 12-arm/3-seed synthetic development study separately (36 planned fits).
  Source note / next action: 12/12 synthetic arms complete; 3 neural seeds per arm, distinct from FX evidence.
  Dependencies (source IDs): WC-006.
  Source/evidence: [execution.jsonl](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/synthetic_ablations/execution.jsonl>).


- [ ] **WC:WC-108 · CONDITIONAL** — Test key JEPA/injector and memory/Canvas interactions if screening supports them.
  Done when: Test key JEPA/injector and memory/Canvas interactions if screening supports them.
  Source note / next action: Current single-removal screen does not establish a useful injector benefit or overall EWMA gain. Conditional factorial follow-up is not triggered; no interaction, equivalence or causal claim is inferred from absent effects.
  Dependencies (source IDs): WC-105; WC-107.
  Source/evidence: [INTERACTION_SCREEN_DECISION.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/INTERACTION_SCREEN_DECISION.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/fx_ablations/RESULTS.json>).


- [x] **WC:WC-109 · DONE** — Qualify optional calibration with an identity/no-calibration control.
  Done when: Qualify optional calibration with an identity/no-calibration control.
  Source note / next action: Three matched calibration workflows scored against the full no-calibration reference; no calibration benefit assumed.
  Dependencies (source IDs): WC-105.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/all_scores_final/RESULTS.json>).


- [x] **WC:WC-110 · DONE** — Qualify Jumper/Afterburner routes against full-path accuracy, tails, latency and memory.
  Done when: Qualify Jumper/Afterburner routes against full-path accuracy, tails, latency and memory.
  Source note / next action: Jumper and fast1/2/4 route checks executed with matched three-seed refits, coverage/score/latency guards and measured RSS. Failed guards remain failures; this does not establish deployment qualification.
  Dependencies (source IDs): WC-026.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/all_scores_final/RESULTS.json>).


- [ ] **WC:WC-111 · BLOCKED** — Resolve residual-coordinate compatibility before enabling inherited learned latent retrieval.
  Done when: Resolve residual-coordinate compatibility before enabling inherited learned latent retrieval.
  Source note / next action: Inherited learned-latent retrieval is explicitly rejected with residual neural coordinates until a compatible fitting adapter is qualified.
  Source/evidence: [cli.py](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/kronos/cli.py>).


- [x] **WC:WC-112 · DONE** — Verify empirical Threader effects without treating them as causal guarantees.
  Done when: Verify empirical Threader effects without treating them as causal guarantees.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [x] **WC:WC-113 · DONE** — Maintain scope limits for proof rules, supplied causal models and bounded architecture search.
  Done when: Maintain scope limits for proof rules, supplied causal models and bounded architecture search.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [ ] **WC:WC-114 · BLOCKED** — Treat universal theorem proving, general causal discovery, arbitrary paper interpretation and distributed scale-out as separate unresolved research scope.
  Done when: Treat universal theorem proving, general causal discovery, arbitrary paper interpretation and distributed scale-out as separate unresolved research scope.
  Source note / next action: Universal theorem proving, general causal discovery, arbitrary paper interpretation and distributed scale-out are separate unresolved research programs, not supplied by this finite implementation.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>).


## WorldCastr — 12. Metrics and scoring implementation

- [x] **WC:WC-115 · DONE** — Implement and verify primary marginal scaled CRPS using train-only scales and an explicit zero-scale policy.
  Done when: Implement and verify primary marginal scaled CRPS using train-only scales and an explicit zero-scale policy.
  Source note / next action: Primary empirical CRPS and secondary proper-score/coverage/PIT/joint implementations checked against analytic reference cases; invalid outputs fail explicitly.
  Source/evidence: [scoring.py](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/kronos/scoring.py>), [tests.xml](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/tests.xml>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/RESULTS.json>).


- [x] **WC:WC-116 · DONE** — Report CRPS skill against both EWMA/current Mega or the appropriate weather baseline.
  Done when: Report CRPS skill against both EWMA/current Mega or the appropriate weather baseline.
  Source note / next action: Component/EWMA/last-price scores and paired development precision planning computed from preserved actual forecast draws.
  Dependencies (source IDs): WC-091.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/component_scores/RESULTS.json>).


- [x] **WC:WC-117 · DONE** — Add WIS and pinball loss on one frozen quantile grid.
  Done when: Add WIS and pinball loss on one frozen quantile grid.
  Source note / next action: Primary empirical CRPS and secondary proper-score/coverage/PIT/joint implementations checked against analytic reference cases; invalid outputs fail explicitly.
  Source/evidence: [scoring.py](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/kronos/scoring.py>), [tests.xml](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/tests.xml>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/RESULTS.json>).


- [x] **WC:WC-118 · DONE** — Add native-unit MAE, RMSE and MASE with documented denominator and point summary.
  Done when: Add native-unit MAE, RMSE and MASE with documented denominator and point summary.
  Source note / next action: Native mean/median errors, MASE with training-only successive-observation denominator, and Brier with training-only thresholds computed on actual FX draws; irregular observation intervals disclosed.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/component_scores/RESULTS.json>).


- [x] **WC:WC-119 · DONE** — Report 50/80/90/95 percent coverage and matching interval widths.
  Done when: Report 50/80/90/95 percent coverage and matching interval widths.
  Source note / next action: Primary empirical CRPS and secondary proper-score/coverage/PIT/joint implementations checked against analytic reference cases; invalid outputs fail explicitly.
  Source/evidence: [scoring.py](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/kronos/scoring.py>), [tests.xml](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/tests.xml>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/RESULTS.json>).


- [x] **WC:WC-120 · DONE** — Add PIT/rank calibration diagnostics with dependence-aware interpretation.
  Done when: Add PIT/rank calibration diagnostics with dependence-aware interpretation.
  Source note / next action: Primary empirical CRPS and secondary proper-score/coverage/PIT/joint implementations checked against analytic reference cases; invalid outputs fail explicitly.
  Source/evidence: [scoring.py](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/kronos/scoring.py>), [tests.xml](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/tests.xml>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/RESULTS.json>).


- [x] **WC:WC-121 · DONE** — Add energy and variogram scores for genuine joint forecast samples; normalize coordinates using training data.
  Done when: Add energy and variogram scores for genuine joint forecast samples; normalize coordinates using training data.
  Source note / next action: Primary empirical CRPS and secondary proper-score/coverage/PIT/joint implementations checked against analytic reference cases; invalid outputs fail explicitly.
  Source/evidence: [scoring.py](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/kronos/scoring.py>), [tests.xml](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/tests.xml>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/RESULTS.json>).


- [x] **WC:WC-122 · DONE** — Add Brier scores for meaningful events with thresholds frozen on training data.
  Done when: Add Brier scores for meaningful events with thresholds frozen on training data.
  Source note / next action: Native mean/median errors, MASE with training-only successive-observation denominator, and Brier with training-only thresholds computed on actual FX draws; irregular observation intervals disclosed.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/component_scores/RESULTS.json>).


- [ ] **WC:WC-123 · CONDITIONAL** — Use logarithmic score only where valid comparable predictive densities exist.
  Done when: Use logarithmic score only where valid comparable predictive densities exist.
  Source note / next action: No comparable predictive density is supplied for the mixture/sample roster; logarithmic score remains unavailable.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>).


- [ ] **WC:WC-124 · PARTIAL** — Freeze CRPS sample estimator and sample count; quantify Monte Carlo variability.
  Done when: Freeze CRPS sample estimator and sample count; quantify Monte Carlo variability.
  Source note / next action: Training U-statistic and evaluation V-statistic are explicit in successor v1. New 256-draw inference completed for successor and pinned Mega with a recorded sampling amendment. Earlier failed 256-draw fits remain preserved; sampling variability and independent tail qualification remain open.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/successor_development_01/RESULTS.json>), [REGISTRATION.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/mega_control_01/REGISTRATION.json>), [REPORT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/REPORT.json>).


- [ ] **WC:WC-125 · PARTIAL** — Use more samples if necessary for tail quantiles; 32 draws do not support precise extreme-tail claims.
  Done when: Use more samples if necessary for tail quantiles; 32 draws do not support precise extreme-tail claims.
  Source note / next action: Empirical V-statistic CRPS and original 32 draws frozen; split-half Monte Carlo diagnostics recorded. Three 128-draw workflows completed. The 256-draw attempts hit the retained Canvas 128-sample fitting cap and remain failed. Pipeline refitting differs from pure repeated sampling; precise extreme tails remain unsupported.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/all_scores_final/RESULTS.json>), [FINAL_QUEUE_PLAN.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/FINAL_QUEUE_PLAN.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/component_scores/RESULTS.json>).


- [x] **WC:WC-126 · DONE** — Record invalid outputs, support/coherence violations, tail misses and abstentions.
  Done when: Record invalid outputs, support/coherence violations, tail misses and abstentions.
  Source note / next action: Primary empirical CRPS and secondary proper-score/coverage/PIT/joint implementations checked against analytic reference cases; invalid outputs fail explicitly.
  Source/evidence: [scoring.py](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/kronos/scoring.py>), [tests.xml](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/tests.xml>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/RESULTS.json>).


- [x] **WC:WC-127 · DONE** — Report training seconds, total seconds, peak RSS and inference latency.
  Done when: Report training seconds, total seconds, peak RSS and inference latency.
  Source note / next action: Serial registered runs bind commands, source/config/data, versions, seed, outputs, timing and supervision; comparator fairness remains family-scoped.
  Source/evidence: [execute.py](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/execute.py>), [REGISTRATION.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/REGISTRATION.json>), [LEDGER.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/LEDGER.json>).


- [x] **WC:WC-128 · DONE** — Validate score implementations against analytic/simple reference cases.
  Done when: Validate score implementations against analytic/simple reference cases.
  Source note / next action: Primary empirical CRPS and secondary proper-score/coverage/PIT/joint implementations checked against analytic reference cases; invalid outputs fail explicitly.
  Source/evidence: [scoring.py](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/kronos/scoring.py>), [tests.xml](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/tests.xml>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/RESULTS.json>).


- [x] **WC:WC-129 · DONE** — Keep primary and secondary metrics fixed; do not choose success retrospectively from many metrics.
  Done when: Keep primary and secondary metrics fixed; do not choose success retrospectively from many metrics.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


## WorldCastr — 13. Statistics and independent confirmation

- [ ] **WC:WC-130 · BLOCKED** — Freeze candidate, comparators, source/data identities, horizons and aggregation before untouched evaluation.
  Done when: Freeze candidate, comparators, source/data identities, horizons and aggregation before untouched evaluation.
  Source note / next action: Need verified release/vintage evidence, a frozen untouched dataset and/or independent custodian; current revised-history artifacts do not satisfy this requirement.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>).


- [ ] **WC:WC-131 · PARTIAL** — Use chronological separation and embargo/purge appropriate to target overlap.
  Done when: Use chronological separation and embargo/purge appropriate to target overlap.
  Source note / next action: Current role chronology, training/selection separation and seed-within-origin/block-sensitivity analysis verified; untouched confirmation protocol remains unexecuted.
  Source/evidence: [FX_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/FX_AUDIT.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/RESULTS.json>).


- [ ] **WC:WC-132 · PARTIAL** — Fit model on train, mixture on selection and calibration only on a separate calibration split.
  Done when: Fit model on train, mixture on selection and calibration only on a separate calibration split.
  Source note / next action: Current role chronology, training/selection separation and seed-within-origin/block-sensitivity analysis verified; untouched confirmation protocol remains unexecuted.
  Source/evidence: [FX_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/FX_AUDIT.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/RESULTS.json>).


- [x] **WC:WC-133 · DONE** — Perform development-based power/precision planning for the proposed 2 percent CRPS gain.
  Done when: Perform development-based power/precision planning for the proposed 2 percent CRPS gain.
  Source note / next action: Component/EWMA/last-price scores and paired development precision planning computed from preserved actual forecast draws.
  Dependencies (source IDs): WC-091.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/component_scores/RESULTS.json>).


- [x] **WC:WC-134 · DONE** — Finalize proposed coverage guards and minimum useful gain before confirmation.
  Done when: Finalize proposed coverage guards and minimum useful gain before confirmation.
  Source note / next action: Future FX/weather confirmation and prospective protocols specify minimum useful gain, paired block inference, coverage guards, support, custody, maturity and abstention. Candidate/data freeze and execution remain separate open gates.
  Dependencies (source IDs): WC-133.
  Source/evidence: [CONFIRMATION_PROTOCOL.txt](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/CONFIRMATION_PROTOCOL.txt>).


- [ ] **WC:WC-135 · PARTIAL** — Use paired temporal blocks jointly across correlated targets; seeds are not independent market outcomes.
  Done when: Use paired temporal blocks jointly across correlated targets; seeds are not independent market outcomes.
  Source note / next action: Current role chronology, training/selection separation and seed-within-origin/block-sensitivity analysis verified; untouched confirmation protocol remains unexecuted.
  Source/evidence: [FX_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/FX_AUDIT.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/RESULTS.json>).


- [ ] **WC:WC-136 · PARTIAL** — Set block lengths from development dependence/horizon structure.
  Done when: Set block lengths from development dependence/horizon structure.
  Source note / next action: Current role chronology, training/selection separation and seed-within-origin/block-sensitivity analysis verified; untouched confirmation protocol remains unexecuted.
  Source/evidence: [FX_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/FX_AUDIT.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/RESULTS.json>).


- [ ] **WC:WC-137 · PARTIAL** — Prespecify confidence intervals and multiplicity handling for regional/secondary comparisons.
  Done when: Prespecify confidence intervals and multiplicity handling for regional/secondary comparisons.
  Source note / next action: Current role chronology, training/selection separation and seed-within-origin/block-sensitivity analysis verified; untouched confirmation protocol remains unexecuted.
  Source/evidence: [FX_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/FX_AUDIT.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/screen/RESULTS.json>).


- [x] **WC:WC-138 · DONE** — Classify insufficient data or precision as inconclusive.
  Done when: Classify insufficient data or precision as inconclusive.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [x] **WC:WC-139 · DONE** — Preserve failures/null effects and prohibit test-guided retries.
  Done when: Preserve failures/null effects and prohibit test-guided retries.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [ ] **WC:WC-140 · BLOCKED** — Require a new untouched confirmation sample after redesign.
  Done when: Require a new untouched confirmation sample after redesign.
  Source note / next action: Need verified release/vintage evidence, a frozen untouched dataset and/or independent custodian; current revised-history artifacts do not satisfy this requirement.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>).


## WorldCastr — 14. Prospective operation and delivery

- [x] **WC:WC-141 · DONE** — Issue immutable timestamped shadow forecasts before outcomes exist.
  Done when: Issue immutable timestamped shadow forecasts before outcomes exist.
  Source note / next action: 18 pre-outcome EWMA shadow forecasts were issued previously; no new Mega prospective issue is claimed.
  Source/evidence: [ISSUED.json](</Volumes/PRO-BLADE/Worldcaster/platform_20261129/shadow/20261129/ISSUED.json>), [SHADOW_MATURITY_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SHADOW_MATURITY_AUDIT.json>).


- [ ] **WC:WC-142 · WAITING_FOR_OUTCOMES** — Settle only matured outcomes and record late releases, missing values and revisions.
  Done when: Settle only matured outcomes and record late releases, missing values and revisions.
  Source note / next action: 18 original and 12 new prospective issues remain pending. Earliest original assumption December 7; new lower bound December 15. Zero legitimate settlements on December 1.
  Source/evidence: [RECEIPT.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/shadow_20261201/RECEIPT.json>), [SHADOW_MATURITY_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SHADOW_MATURITY_AUDIT.json>).


- [ ] **WC:WC-143 · PARTIAL** — Test artifact loading, missing-input fallback, positive support and coherent path output.
  Done when: Test artifact loading, missing-input fallback, positive support and coherent path output.
  Source note / next action: Artifact loading, positive support, exact continuation and dependency/rollback primitives pass engineering tests; deployment and all optional routes are not fully qualified.
  Source/evidence: [tests.xml](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/tests.xml>).


- [ ] **WC:WC-144 · PARTIAL** — Verify checkpoint recovery, exact replay, dependency invalidation and rollback.
  Done when: Verify checkpoint recovery, exact replay, dependency invalidation and rollback.
  Source note / next action: Artifact loading, positive support, exact continuation and dependency/rollback primitives pass engineering tests; deployment and all optional routes are not fully qualified.
  Source/evidence: [tests.xml](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/verification_01/tests.xml>).


- [ ] **WC:WC-145 · BLOCKED** — Perform independent replication and source/data custody checks.
  Done when: Perform independent replication and source/data custody checks.
  Source note / next action: Need verified release/vintage evidence, a frozen untouched dataset and/or independent custodian; current revised-history artifacts do not satisfy this requirement.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>).


- [x] **WC:WC-146 · DONE** — Update model cards with domain-specific findings, negative results and unsupported claims.
  Done when: Update model cards with domain-specific findings, negative results and unsupported claims.
  Source note / next action: Current model card and handoff state three-seed findings, earlier negatives, exact-source reproduction, domain limits and unresolved independent/prospective/deployment gates.
  Dependencies (source IDs): WC-026; WC-105.
  Source/evidence: [MODEL_CARD_20261201.md](</Volumes/PRO-BLADE/Worldcaster/mega_20261130/MODEL_CARD_20261201.md>), [MEGA_IMPLEMENTATION_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/MEGA_IMPLEMENTATION_HANDOFF.md>).


- [x] **WC:WC-147 · DONE** — Publish a complete internal report and machine-readable result cube with regional and compute breakdowns.
  Done when: Publish a complete internal report and machine-readable result cube with regional and compute breakdowns.
  Source note / next action: Internal report, figures and machine-readable evidence; unavailable regional inference and incomplete program gates remain explicit.
  Dependencies (source IDs): WC-026; WC-105.
  Source/evidence: [REPORT.html](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/REPORT.html>), [REPORT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/REPORT.json>), [RESULT_CUBE.jsonl](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/all_scores_final/RESULT_CUBE.jsonl>).


- [ ] **WC:WC-148 · CONDITIONAL** — Evaluate downstream decision value only under a separately specified decision protocol.
  Done when: Evaluate downstream decision value only under a separately specified decision protocol.
  Source note / next action: Downstream economic or operational value requires a separately frozen decision, cost and action protocol after an admissible forecast cohort exists. No trading-value result is invented from forecasting scores.
  Dependencies (source IDs): WC-089.
  Source/evidence: [CONFIRMATION_PROTOCOL.txt](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/CONFIRMATION_PROTOCOL.txt>).


- [x] **WC:WC-149 · DONE** — Require deployment qualification before adoption; no automatic promotion from development experiments.
  Done when: Require deployment qualification before adoption; no automatic promotion from development experiments.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


- [x] **WC:WC-150 · DONE** — Obtain explicit authorization for paid compute, external publication or deployment when required by scope.
  Done when: Obtain explicit authorization for paid compute, external publication or deployment when required by scope.
  Source note / next action: Scope and evidence controls recorded and applied; this status does not close experiments governed by these controls.
  Source/evidence: [SCOPE_AND_GATES.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SCOPE_AND_GATES.json>), [FINAL_HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/full_program_20261127/FINAL_HANDOFF.md>).


## WorldCastr — Evidence

- [x] **WC:A01 · DONE** — Reconcile and hash all current WorldCastr project inventories.
  Source note / next action: Current 150-obligation ledger and continuation tasks consolidated with a separate 1,614-entry historical appendix. All 21 legacy source identities match; historical status is not promoted to fresh acceptance.
  Source/evidence: [LEGACY_INVENTORY_SUMMARY.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/LEGACY_INVENTORY_SUMMARY.json>), [LEGACY_SOURCE_RECONCILIATION.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/LEGACY_SOURCE_RECONCILIATION.json>).


## WorldCastr — Successor

- [x] **WC:A02 · DONE** — Implement versioned FX episodes, issue-time eligibility and label-maturity checks.
  Source note / next action: Implemented in successor_v1; 20 numerical, leakage, exact-resume, custody and failure-mode tests passed on source-bound qualification_03. Engineering evidence only.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/qualification_03/receipt.json>), [core.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/core.py>), [data.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/data.py>), [training.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/training.py>), [policy.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/policy.py>).


- [x] **WC:A03 · DONE** — Implement exact pinned EWMA adapter and baseline-only fallback.
  Source note / next action: Implemented in successor_v1; 20 numerical, leakage, exact-resume, custody and failure-mode tests passed on source-bound qualification_03. Engineering evidence only.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/qualification_03/receipt.json>), [core.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/core.py>), [data.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/data.py>), [training.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/training.py>), [policy.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/policy.py>).


- [x] **WC:A04 · DONE** — Implement all 24 causal features and fold-local normalization.
  Source note / next action: Implemented in successor_v1; 20 numerical, leakage, exact-resume, custody and failure-mode tests passed on source-bound qualification_03. Engineering evidence only.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/qualification_03/receipt.json>), [core.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/core.py>), [data.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/data.py>), [training.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/training.py>), [policy.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/policy.py>).


- [x] **WC:A05 · DONE** — Implement bounded drift/volatility transport and whole-path mixtures.
  Source note / next action: Implemented in successor_v1; 20 numerical, leakage, exact-resume, custody and failure-mode tests passed on source-bound qualification_03. Engineering evidence only.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/qualification_03/receipt.json>), [core.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/core.py>), [data.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/data.py>), [training.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/training.py>), [policy.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/policy.py>).


- [x] **WC:A06 · DONE** — Implement differentiable U-statistic training CRPS and V-statistic evaluation.
  Source note / next action: Implemented in successor_v1; 20 numerical, leakage, exact-resume, custody and failure-mode tests passed on source-bound qualification_03. Engineering evidence only.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/qualification_03/receipt.json>), [core.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/core.py>), [data.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/data.py>), [training.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/training.py>), [policy.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/policy.py>).


- [x] **WC:A07 · DONE** — Implement 50-parameter linear and 1,922-parameter MLP correction heads.
  Source note / next action: Implemented in successor_v1; 20 numerical, leakage, exact-resume, custody and failure-mode tests passed on source-bound qualification_03. Engineering evidence only.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/qualification_03/receipt.json>), [core.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/core.py>), [data.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/data.py>), [training.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/training.py>), [policy.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/policy.py>).


- [x] **WC:A08 · DONE** — Implement source/data-bound checkpoints and exact interrupted training resume.
  Source note / next action: Implemented in successor_v1; 20 numerical, leakage, exact-resume, custody and failure-mode tests passed on source-bound qualification_03. Engineering evidence only.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/qualification_03/receipt.json>), [core.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/core.py>), [data.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/data.py>), [training.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/training.py>), [policy.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/policy.py>).


- [x] **WC:A09 · DONE** — Implement conservative alpha selection and explicit fallback/unavailable states.
  Source note / next action: Implemented in successor_v1; 20 numerical, leakage, exact-resume, custody and failure-mode tests passed on source-bound qualification_03. Engineering evidence only.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/qualification_03/receipt.json>), [core.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/core.py>), [data.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/data.py>), [training.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/training.py>), [policy.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/policy.py>).


- [x] **WC:A10 · DONE** — Qualify contracts, gradient correctness, target isolation, tamper handling and replay.
  Source note / next action: Implemented in successor_v1; 20 numerical, leakage, exact-resume, custody and failure-mode tests passed on source-bound qualification_03. Engineering evidence only.
  Source/evidence: [receipt.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/qualification_03/receipt.json>), [core.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/core.py>), [data.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/data.py>), [training.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/training.py>), [policy.py](</Volumes/PRO-BLADE/Worldcaster/successor_v1/policy.py>).


- [x] **WC:A11 · DONE** — Run synthetic identity and known-correction numerical experiments.
  Source note / next action: Six synthetic fits completed; identity oracle replay exact and known-scale correction behavior measured. Learned no-signal degradations retained. No market efficacy claim.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/synthetic_successor_01/RESULTS.json>).


- [x] **WC:A12 · DONE** — Freeze exact development folds, purge, tuning controls and global compute budget.
  Source note / next action: Exact chronological folds, label purges, 35-origin gate, 22 exposed evaluation origins, four-setting controls and 1,800-second global budget frozen before execution.
  Source/evidence: [REGISTRATION.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/successor_development_01/REGISTRATION.json>).


- [x] **WC:A13 · DONE** — Execute registered successor development fits and retain every result.
  Source note / next action: All 144 inner and 12 final fits completed within retained limits; no failed fits.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/successor_development_01/RESULTS.json>), [EXECUTION.jsonl](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/successor_development_01/EXECUTION.jsonl>).


- [x] **WC:A14 · DONE** — Evaluate all successor policies on the exposed development roster with paired uncertainty.
  Source note / next action: All four successor families scored on 256 draws with matched EWMA controls and seed-within-origin block intervals. Pinned Mega separately replayed exactly and scored with explicit 256-draw inference amendment.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/successor_development_01/RESULTS.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/mega_control_01/RESULTS.json>).


- [x] **WC:A15 · DONE** — Measure cold/warm latency, training cost and fallback service coverage.
  Source note / next action: Inclusive fitting, 12 fresh-interpreter end-to-end issues, repeated in-process issuance and fallback checks measured. OS page cache uncontrolled; no production SLA claimed.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/cold_latency_01/RESULTS.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/operations_01/RESULTS.json>).


- [ ] **WC:A16 · BLOCKED** — Freeze candidate and obtain untouched independent confirmation before adoption.
  Source note / next action: No untouched cohort or independent custodian. Successor gain is development-only and below the proposed 2% target; no promotion.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/successor_development_01/RESULTS.json>).


## WorldCastr — Weather

- [x] **WC:A17 · DONE** — Implement mask-aware expert fitting without zero-filling missing targets.
  Source note / next action: Separate masked seasonal/ridge/Canvas path qualified and executed on 500 development and 500 transfer stations, plus five supported leave-latitude-band-out studies. Ten tests passed. Local pre-cutoff history access is explicit. Full Mega integration remains separately open.
  Source/evidence: [qualification.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/weather_masked_02/qualification.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/weather_masked_02/RESULTS.json>).


- [x] **WC:A18 · DONE** — Implement mask-aware distribution-mixture fitting on a common scoring roster.
  Source note / next action: Separate masked seasonal/ridge/Canvas path qualified and executed on 500 development and 500 transfer stations, plus five supported leave-latitude-band-out studies. Ten tests passed. Local pre-cutoff history access is explicit. Full Mega integration remains separately open.
  Source/evidence: [qualification.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/weather_masked_02/qualification.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/weather_masked_02/RESULTS.json>).


- [x] **WC:A19 · DONE** — Qualify train-only station normalization and explicit local-history access.
  Source note / next action: Separate masked seasonal/ridge/Canvas path qualified and executed on 500 development and 500 transfer stations, plus five supported leave-latitude-band-out studies. Ten tests passed. Local pre-cutoff history access is explicit. Full Mega integration remains separately open.
  Source/evidence: [qualification.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/weather_masked_02/qualification.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/weather_masked_02/RESULTS.json>).


- [x] **WC:A20 · DONE** — Execute full-panel development and supported leave-region-out checks.
  Source note / next action: Separate masked seasonal/ridge/Canvas path qualified and executed on 500 development and 500 transfer stations, plus five supported leave-latitude-band-out studies. Ten tests passed. Local pre-cutoff history access is explicit. Full Mega integration remains separately open.
  Source/evidence: [qualification.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/weather_masked_02/qualification.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/weather_masked_02/RESULTS.json>).


- [ ] **WC:A21 · BLOCKED** — Reconcile exact prior frozen-ensemble replay prerequisites and execute if available.
  Source note / next action: Exact original refit has an array-only lower bound of 841,788,000 bytes before imports/estimator workspace, exceeding the 768 MiB cap. Exact matching local fitted state is not available. No substituted estimator called an exact replay.
  Source/evidence: [PRIOR_WEATHER_REPLAY_ASSESSMENT.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/PRIOR_WEATHER_REPLAY_ASSESSMENT.json>).


## WorldCastr — Data

- [ ] **WC:A22 · PARTIAL** — Recheck full raw NOAA reconstruction and remote shard availability.
  Source note / next action: All 1,000 retained stations independently reconstructed from current raw NOAA daily files and matched; 118 earlier receipts plus 882 resumed receipts. The original 32 remote Daytona shards remain unrechecked; current raw replay does not certify historical vintages.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/raw_noaa_resume_01/RESULTS.json>), [INTERRUPTION.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/raw_noaa_full_01/INTERRUPTION.json>), [NORTHFLANK_READ_ONLY_STATUS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/NORTHFLANK_READ_ONLY_STATUS.json>).


## WorldCastr — Mega

- [ ] **WC:A23 · BLOCKED** — Resolve or explicitly retain residual-coordinate learned-retrieval incompatibility.
  Source note / next action: Optional learned latent retrieval remains explicitly disabled for residual neural coordinates. Qualified residual memory expert is available. A residual-coordinate fitting adapter and matched ablation are still unimplemented.
  Source/evidence: [RETRIEVAL_DISPOSITION.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/RETRIEVAL_DISPOSITION.json>).


## WorldCastr — Comparators

- [ ] **WC:A24 · PARTIAL** — Reconcile old finance source/checkpoint and matched-data comparability.
  Source note / next action: Recovered neural receipts, 28 weights and forecast archives; all 152 objects match. Recomputed original-target scores and ledgers within 4.17e-17. Industry-return/GLD and demographic targets do not match current FX; fresh forward replay from the historical GPU weights remains unperformed.
  Source/evidence: [OLD_FINANCE_COMPARABILITY.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/OLD_FINANCE_COMPARABILITY.json>), [OLD_FINANCE_NUMERICAL_RECONCILIATION.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/OLD_FINANCE_NUMERICAL_RECONCILIATION.json>).


- [ ] **WC:A25 · PARTIAL** — Register matched tuning controls; retain TimesFM resource and pretraining limits.
  Source note / next action: Successor heads and EWMA received the same three chronological folds and four candidate settings. Pinned Mega is a separate selected-policy control; equivalent tuning across all architecture families remains open. Published TimesFM float32 storage exceeds the worker cap.
  Source/evidence: [REGISTRATION.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/successor_development_01/REGISTRATION.json>), [TIMESFM_RESOURCE_ASSESSMENT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/TIMESFM_RESOURCE_ASSESSMENT.json>), [COMPETITOR_TUNING_DISPOSITION.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/COMPETITOR_TUNING_DISPOSITION.json>).


## WorldCastr — Operations

- [x] **WC:A26 · DONE** — Exercise immutable issuance, corruption fallback, loading and rollback with exact receipts.
  Source note / next action: 12 source/data/gate-bound research policies exercised for exact repeat, missing-checkpoint baseline fallback, tamper rejection, cutoff refusal and local rollback rehearsal. No deployment.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/operations_01/RESULTS.json>).


- [ ] **WC:A27 · WAITING_FOR_OUTCOMES** — Recheck prospective maturity and settle only eligible outcomes.
  Source note / next action: 18 existing issues remain pending (earliest assumed settlement December 7). Issued 12 additional source-bound EWMA forecasts on December 1; earliest new settlement December 15. Zero outcomes settled.
  Source/evidence: [SHADOW_MATURITY_AUDIT.json](</Volumes/PRO-BLADE/Worldcaster/execution_20261201/SHADOW_MATURITY_AUDIT.json>), [RECEIPT.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/shadow_20261201/RECEIPT.json>).


## WorldCastr — Data

- [ ] **WC:A28 · PARTIAL** — Reconcile external driver source clocks, revisions and remaining acquisition gaps.
  Source note / next action: Current contents and public archive access reconciled. Historical revision/first-publication clocks and complete paired driver histories remain unverified; no extra driver admitted by assumption.
  Source/evidence: [EXTERNAL_SOURCE_RECONCILIATION.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/EXTERNAL_SOURCE_RECONCILIATION.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/public_source_probes_01/RESULTS.json>).


## WorldCastr — Energy

- [ ] **WC:A29 · BLOCKED** — Reconcile Energy24 and paired ERCOT issued-weather data prerequisites.
  Source note / next action: Original Energy24 remains 0/10,800 executed, all unavailable. DAM product starts November 2010; unauthenticated API returned 403. Public GEFS metadata is accessible but a verified paired issued-weather/price dataset remains absent. Original closed protocol unchanged.
  Source/evidence: [EXTERNAL_SOURCE_RECONCILIATION.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/EXTERNAL_SOURCE_RECONCILIATION.json>).


## WorldCastr — Evidence

- [x] **WC:A30 · DONE** — Verify new outputs and publish a current model registry, results and handoff.
  Source note / next action: Current model registry, report, diagram, performance figures and handoff generated from receipts. Numerical reconstruction and local evidence-link checks pass; report scripts compile and figures were visually inspected. Browser layout preview was blocked by the local-file URL policy and is not claimed.
  Source/evidence: [REPORT.html](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/REPORT.html>), [CURRENT_RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/CURRENT_RESULTS.json>), [HANDOFF.md](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/HANDOFF.md>), [REPORT_QA.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/REPORT_QA.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/numerical_verification_01/RESULTS.json>).


## WorldCastr — Legacy projects

- [x] **WC:A31 · DONE** — Inventory the 1,614 historical requirements and verify their 21 owning source files.
  Source note / next action: All 1,614 overlapping historical requirement entries retained verbatim in JSON and rendered in a checklist appendix. All 21 source files rehashed and unchanged; per-item acceptance not requalified.
  Source/evidence: [LEGACY_REQUIREMENTS_1614.md](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/LEGACY_REQUIREMENTS_1614.md>), [LEGACY_SOURCE_RECONCILIATION.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/LEGACY_SOURCE_RECONCILIATION.json>).


- [ ] **WC:A32 · PARTIAL** — Requalify Heavy64/Scout12 components and reconcile exact-job Gate A prerequisites.
  Source note / next action: 903 component tests passed with zero failures/errors/skips under the current v2 supervisor after preserving and correcting a wrong gradient-cosine test oracle and binding the bundled FMTS fixture. Source-bound recovery registration and 38-fit Gate A queue frozen. No exact-job profile or scientific fit executed.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/legacy_qualification_03/RESULTS.json>), [gate_a_queue.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/legacy_registration_01/gate_a_queue.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/legacy_qualification_02/RESULTS.json>), [tensor_admission.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/legacy_tensor_01/tensor_admission.json>).


## WorldCastr — Operations

- [x] **WC:A33 · DONE** — Reconcile current terminal states for known monthly-campaign cloud runs.
  Source note / next action: GET-only current reconciliation: 32 job definitions, 51 visible runs, 28 SUCCESS, 23 FAILED, zero active and zero request errors. No scientific result inferred from run exit status.
  Source/evidence: [CLOUD_TERMINAL_STATUS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/CLOUD_TERMINAL_STATUS.json>).


## WorldCastr — Evidence

- [x] **WC:A34 · DONE** — Independently recompute current FX and weather scores from saved forecast draws.
  Source note / next action: Independent pairwise empirical CRPS and quantile coverage reconstructed from saved draws: 30 FX and 232 weather metric records passed. This is a same-operator numerical audit, not independent custody or scientific replication.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/numerical_verification_01/RESULTS.json>).


## WorldCastr — Weather

- [ ] **WC:A35 · PARTIAL** — Integrate and qualify missing-target handling in the full Mega model before full-panel Mega use.
  Source note / next action: Current compact masked source passed 22 tests and actual-panel dense-form numerical verification after a retained failed reassociation attempt. The corrected 500-station six-stage engineering route completed under the unchanged 768MiB cap. Three 146-update development fits evaluated all 29 exposed origins per seed; Canvas assigned zero neural weight in every seed. Full and neural-off CRPS both 0.2542957001, nominal 90% coverage 43.21%. Fixed-setting calibration on nine reserved origins per seed completed; both pipelines CRPS 0.2333357143 and coverage 50.40%. Independent raw calculations within the same workspace verified 435 primary scores and 174 calibrated scores/arrays. Optional masked branches, spatial residual dependence, convergence/fair-budget qualification, regional full-Mega transfer and untouched confirmation remain open. Historical failures are preserved; no adoption.
  Source/evidence: [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/mega_masked_qualification_04/RESULTS.json>), [MEGA_MASKED_PROFILE_RECONCILIATION.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/MEGA_MASKED_PROFILE_RECONCILIATION.json>), [README.md](</Volumes/PRO-BLADE/Worldcaster/mega_masked_v1/README.md>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/mega_masked_500_profile_03/RESULTS.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/framework_20261201/qualification_03/RESULTS.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/framework_20261201/profile_02/RESULTS.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/framework_20261201/compact_numeric_02/RESULTS.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/framework_20261201/compact_numeric_03/RESULTS.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/framework_20261201/development_01/RESULTS.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/framework_20261201/calibration_01/RESULTS.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/framework_20261201/raw_score_audit_01/RESULTS.json>), [RESULTS.json](</Volumes/PRO-BLADE/Worldcaster/framework_20261201/calibration_raw_audit_01/RESULTS.json>).


## WorldCastr — Legacy projects

- [x] **WC:A36 · DONE** — Recover and rehash old W0/W1 artifacts, then reconstruct their original-target scores and ledgers.
  Source note / next action: All 152 retained objects matched, including 28 weights and 28 forecast archives. Original-target scores and self-financing ledgers reconstructed for 1,122 W0/W1 origins. Maximum summary difference 4.17e-17; no new model fit or forward replay from weights.
  Source/evidence: [OLD_FINANCE_CUSTODY.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/OLD_FINANCE_CUSTODY.json>), [verification.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/old_finance_numeric_01/verification.json>), [OLD_FINANCE_NUMERICAL_RECONCILIATION.json](</Volumes/PRO-BLADE/Worldcaster/all_projects_20261201/OLD_FINANCE_NUMERICAL_RECONCILIATION.json>).

