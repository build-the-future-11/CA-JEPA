# CA-JEPA implementation and numerical qualification

The 20 December code revision improves training numerics and reproducibility.
It does not complete or reopen the frozen scientific program. Compute spending
for this work is $0; all new qualification uses local CPU and synthetic inputs.

## Changes

- The hurdle lognormal likelihood computes in at least FP32, retaining FP64
  when supplied. Zero outcomes use benign operands in the inactive positive
  branch. The observed float16 loss previously had a finite value but non-finite
  first and second derivatives at component scale 0.01; the regression is fixed.
- Supervised targets retain their precision independently of autocast outputs.
  Future-image inputs retain image precision independently of target precision.
  Component-median loss arithmetic also runs in at least FP32.
- Controller clipping accumulates norms in FP64 (on CPU for MPS), avoiding
  float32 norm overflow for finite entries. NaN and infinite entries still
  raise before assignment to controller parameters or an optimizer step.
- Meta-update errors identify the first invalid stage and affected parameter
  names. Checks cover the inner objective, inner gradients, look-ahead
  parameters, outer score, regularization, and controller gradients.
- CI installs the existing `uv.lock` with `uv sync --locked --all-extras`.
  `make check` provides source lint, typing, tests, and the 80% coverage gate.
  `make qualify-numerics` runs the independent synthetic numerical qualification.
  `make paper-current` builds the consolidated development manuscript.

These changes preserve the architecture, parameter counts, loss definition on
valid active branches, and failure rejection. They change numerical execution
and therefore change the source digest; old experimental admission does not
carry over automatically.

## Executed qualification

The immutable [attempt report](../results/conference_ready_20261207/P0/model_hardening_20261220/attempt_001.json)
records 24/24 passing configurations and 102 paired model/controller updates:

| Capacity | Encoder policies | Precision | Seeds | Updates per configuration |
| --- | --- | --- | --- | --- |
| Compact | All, frozen, last two stages | FP32, BF16 | 11, 23, 37 | 5 |
| Registered full temporal model (6,021,391 parameters) | All, frozen, last two stages | FP32, BF16 | 11 | 2 |

Eight synthetic groups are split into disjoint fitting/meta blocks and swapped
between updates. The fixture seed is 1701, images are 16 by 16 pixels, and all
initializations are random. Every configuration completes with finite checked
losses/gradients and preserves the configured correction bound. Full capacity
refers to parameter count; this is not full-resolution or biological validation.

All eight zero/positive-target likelihood cases across FP16, BF16, FP32, and
FP64 have finite first and second derivatives. Separate regression tests compare
first and second derivatives with FP64 finite differences. A constructed finite
gradient vector `[3e30, 4e30]` overflows the standard FP32 norm calculation;
the revised controller clipping returns approximately `[0.6, 0.8]`.

The retained [pre-change probe](../results/conference_ready_20261207/P0/model_hardening_20261220/likelihood_before.jsonl)
was run against commit `9bc44ad7ca22de46c17ef656314a74adc5774af9` using the
adjacent `likelihood_probe.py`. The post-change report binds its implementation
and qualification script by SHA-256. The [verification receipt](../results/conference_ready_20261207/P0/model_hardening_20261220/verification.json)
records test, coverage, static-check, locked-environment, and dispatch-rejection
results, including the initially failing historical-fixture tests and their repair.
The final local suite passes 465 tests with no skips, 84.179% combined
statement/branch coverage, source-wide Ruff, and package-wide mypy. The
locked-environment dry run reports no changes. Both P1 and P3 production
preflights reject the new source, as required by their original freezes.

## Reproduce

```sh
python -m pip install uv==0.12.5
uv sync --locked --all-extras
make check
make qualify-numerics NUMERICS_OUT=results/my_numerical_qualification/report.json
make paper-current
```

The numerical qualifier refuses to overwrite an existing result. Use a new
output path for each attempt. Tectonic is required for the PDF build. No dataset
or pretrained checkpoint download is needed for the synthetic qualifier.

## Scientific boundaries and next admission

P1 protocol v8 and P3 transfer protocol v2 keep their original source hashes.
Their unchanged production dispatchers reject this new implementation. The
tests isolate historical artifact construction using the declared source
fixture and separately verify rejection of a changed source. No production
guard is bypassed, and no old receipt or failed scientific slot is rewritten.

P3.05 remains terminal failed at 0/240 completed shadows and 0/80 final refits,
with no outer opening. The new checks do not identify its unique failure cause
or demonstrate CUDA stability. A reviewed successor protocol, a newly qualified
full-resolution runtime, and admitted free compute are required before another
scientific transfer attempt. The original failure remains reportable evidence.

P1 remains at 0/375 scientific shadows and 0/125 final refits. Its frozen
shadow-only projection is 112.329 T4 GPU-hours including contingency, before
final refits. The $0 constraint does not admit paid capacity. The 85-task ledger
remains 24 passed, 49 planned, 11 externally blocked, and one failed. Independent
restore, author freeze, rights, untouched confirmation data/governance, and
publication decisions remain open where specified by that ledger.

The consolidated paper reports both the completed historical studies and these
implementation findings. It is a development manuscript for author review;
this repository revision is not an approved scientific release or submission.
