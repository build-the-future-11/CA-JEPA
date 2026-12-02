# Code quality status

## 1 December 2026 remaining-work execution

The final follow-through source passes **262 tests in 19.00 seconds** and scoped
Ruff. Aggregate statement-plus-branch coverage is **83.73%** (88.20% statements,
71.55% branches). New tests exercise artifact tampering, target leakage, input
clock mismatches, malformed archives, case completeness, evidence/dependency
validation, and the official-model causal adapter. Six real development cases
replay within 1e-12. See `results/remaining_work_execution_20261201/verification.json`.
All are same-host checks; official-model training and independent confirmation
remain unexecuted. Historical source/checkpoints and previous receipts remain intact.

## 1 December 2026 completion-pass reproduction

All 231 tests pass in a freshly installed hash-locked environment (64.32 seconds)
and from the restored 384-file research package (10.67 seconds). All arrays from
24 regressor and 54 neural refits match exactly; the restored-package neural
refit also matches. These are same-host checks, not hosted CI or independent-host
replication. Scoped Ruff and diff whitespace checks pass. Coverage was not
remeasured; the 83% result below belongs to the preceding verification.
See `results/completion_pass_20261201/reproduction.json` and
`output/completion_20261201/release_receipt.json`. The current historical audit
passes with four separately verified segmentation-development receipts.

## 1 December 2026 challenge verification

The current full suite passes **231 tests** in 31.54 seconds, with **83% aggregate
branch-aware coverage**, above the 80% repository gate. Scoped Ruff passes for
source, tests and new challenge scripts. CI now installs both dev and research
extras so the optical-flow dependency is present. These are local checks; no
remote CI execution or independent-host replication is implied.

The challenge audit verifies 115 bound artifacts, 78 grouped fitted checkpoint
records, zero SKOV-3 training groups, and recomputes 29 method scores. The
reference-mask hybrid is not independently confirmed and the v3 automatic
pipeline fails completeness. See `results/research_closeout_20261201/REPORT.md`
and the final supplement for the separate higher-resolution segmentation trial.

Date: 30 November 2026.

The segmentation bottleneck pass raises the current suite to **210 passing
tests in 15.74 seconds**. Ruff passes for `src`, `tests`, and the two new
segmentation commands; Mypy reports no issues for the new segmentation module.
The repository evidence audit passes with zero problems, 485 verified forecast
training receipts, three separately verified segmentation-development receipts,
459 usable non-smoke forecast runs, and no missing declared runs. A real
SKOV-3-frame inference smoke also completed with one admitted mask and no
failure after preserving and repairing an initial interface-name failure.
These are software and development-evidence gates, not biological confirmation.

The preprint completion pass independently installed 35 hash-locked packages in
a fresh environment on the same host. All **190 tests pass (137.83 seconds)**;
60 neural refits and 8,132 kernel-system refits exactly reproduce every saved
forecast. Feature rebuilding is also exact. All 118 selected neural/kernel
checkpoints replay. See `results/preprint_completion_20261126/` for runtime,
test, replay, refit and feature-parity receipts. New audit/reproduction/package
scripts pass scoped Ruff checks. Coverage was not remeasured and no external
machine or hosted-CI execution is implied. The older statements below retain
their historical scope.

The subsequent image-model investigation passes **190 tests in 14.56 seconds**.
All 60 corrected neural checkpoints reproduce saved predictions after reloading.
See `results/image_improvement_20261126/verification.json` and `tests_final.log`.
The original zero-gradient regression failure and affected attempts are preserved
in `gradient_amendment.json`; both neural studies were rerun after correction.
Coverage and clean-machine reproduction were not refreshed for this follow-up.

The final evolution suite passed **183 tests in 25.44 seconds**. Ruff passed for
current source, tests and the relevant execution/audit scripts; the final diff
whitespace check passed. The test log is
`results/evolution_20261126/tests_delivery_20261126_root.log`.
All 25 corrected checkpoint contract audits and both exported-model comparisons
passed. These are engineering checks, not biological efficacy evidence.

The prior 25 November source passed 148 tests with 85% branch-aware coverage.
That coverage and clean-environment receipt are historical; coverage and a fresh
independent environment were not rerun for the current 183-test source.

## Enforced for new external-data work

- Ruff checks for syntax, undefined names, imports and basic style.
- Mypy checks the canonical manifest/admission module.
- Pytest runs under branch coverage with an 80% repository threshold.
- External manifests reject cross-split wells, movies, duplicate paths and
  duplicate image hashes.
- Large downloads are assembled from verified byte ranges and admitted only
  after exact size and published checksum verification.

## Remaining engineering gaps

- The historical command-line orchestration layer has 29% direct coverage; its
  content hashing and command routing are tested, while long experiment execution
  remains exercised through lower-level integration tests and retained receipts.
- Historical scripts use compact formatting and are not yet globally lint-clean;
  broad mechanical rewrites are avoided because they could obscure scientific
  provenance.
- Hosted CI is configured but has not been observed on a remote repository.
- `uv.lock` freezes dependency resolution. A second environment created with
  `uv sync --frozen --all-extras --active` passes all 148 tests at 85% branch
  coverage; the machine-readable receipt is in
  `data_registry/clean_environment_receipt_20261125.json`.
- The complete 3.7 GB HUVEC/SKOV-3 archive is checksum- and ZIP-verified. Its
  1,363-image segmentation manifest passes the admission validator; 11 of 187
  public endpoint rows fail the exact image join and remain rejected.
