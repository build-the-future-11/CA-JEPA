# Code quality status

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
