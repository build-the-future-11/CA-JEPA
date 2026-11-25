# Evidence-gated residual continuation

Date: 19 November 2026.

## Question

Can image information improve the established numerical forecast without removing
the numerical fallback or allowing large unsupported corrections?

## Frozen design

The numerical constant-rate forecast is retained as a mixture component. The
visual branch proposes a bounded residual. A per-horizon gate assigns limited
mass to that proposal and otherwise preserves the numerical component. The gate
starts near zero, is capped by policy, becomes exactly zero when images are
absent, and is shrunk by observed image coverage and branch disagreement.

The gate receives five prefix-only support features: image contrast, edge energy,
first-to-last change, consecutive-frame change, and encoder drift. No future
image or outcome enters prediction. Training outcomes are used only by the
declared supervised objective.

The objective adds three separately reported terms: a hinge penalty for applied
corrections that are worse than the numerical fallback, direct help/harm gate
supervision, and a small activation penalty. These are development mechanisms,
not guarantees of test-set noninferiority.

## Frozen policy matrix

Four five-seed policies are declared before execution: conservative, balanced,
permissive, and an otherwise matched no-harm-loss ablation. Each uses the same
31-movie 256-pixel dataset, group splits, fitting schedule, selection rule, and
five seeds. Policies differ only in residual bound, gate cap/bias, disagreement
shrinkage, and safety-loss coefficients recorded in their YAML files.

Policy selection may use only the three selection movies. Test outcomes are
reported for every policy and must not be used to relabel a policy as
confirmatory. Comparators are the retained numerical residual, constant-rate,
raw residual CA-JEPA, and role-matched fixed residual results.

## Claim boundary

This is an exploratory continuation on the same five repeatedly examined test
movies and eight eligible outcomes. Seeds are not biological replicates. A gate
that avoids degradation here does not establish image utility, prospective
performance, biological validity, or a production-safe fallback. Failures and
interrupted runs remain part of the record.
