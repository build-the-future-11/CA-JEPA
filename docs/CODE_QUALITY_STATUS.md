# Code quality status

Date: 25 November 2026.

The current source passes 145 tests. Branch-aware coverage is 85% overall. This
is a measured engineering property, not evidence that the model is biologically
effective.

## Enforced for new external-data work

- Ruff checks for syntax, undefined names, imports and basic style.
- Mypy checks the canonical manifest/admission module.
- Pytest runs under branch coverage with an 80% repository threshold.
- External manifests reject cross-split wells, movies, duplicate paths and
  duplicate image hashes.
- Large downloads are assembled from verified byte ranges and admitted only
  after exact size and published checksum verification.

## Remaining engineering gaps

- The historical command-line orchestration layer has 31% direct coverage; its
  content hashing and command routing are tested, while long experiment execution
  remains exercised through lower-level integration tests and retained receipts.
- Historical scripts use compact formatting and are not yet globally lint-clean;
  broad mechanical rewrites are avoided because they could obscure scientific
  provenance.
- Hosted CI is configured but has not been observed on a remote repository.
- `uv.lock` now freezes dependency resolution; a clean-install verification on a
  second environment remains outstanding.
- The complete 3.7 GB HUVEC/SKOV-3 archive is checksum- and ZIP-verified. Its
  1,363-image segmentation manifest passes the admission validator; 11 of 187
  public endpoint rows fail the exact image join and remain rejected.
