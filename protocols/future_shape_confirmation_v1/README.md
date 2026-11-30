# Future-shape confirmation protocol v1

This folder is a fail-closed template for a future untouched external cohort.
It is not a completed or registered confirmation study.

## Before copying the template

An independent custodian must supply an admitted public-prefix biological
manifest with authoritative parent IDs and no outcomes, keep the outcome file
unavailable to the model team, and issue its SHA-256 digest. The cohort must
contain at least 67 complete independent parents; 79 recruited parents is the
planning target at 15% attrition.

Copy `specification.template.json` to a new `specification.json`, replace every
sentinel, list every case and parent, and list every development parent in
`training_groups`. Do not weaken the endpoint, margin, analysis unit, failure
policy, or success rule.

## Prediction package

Issue exactly two predictions per case: one for
`causal_exponential_shape_fallback_v1` and one for
`frozen_numerical_comparator_v1`. Each successful prediction is a flat array of
64 finite values in [0,1]. Failures must be explicit; cases may not be omitted.

## Freeze artifacts

At minimum bind:

- `src/ca_jepa/confirmation.py`;
- the exact frozen prediction implementation;
- the exact numerical comparator implementation;
- the candidate `MODEL_CARD.json`;
- `FALLBACK_SPEC.json` or equivalent frozen configuration;
- the frozen numerical comparator model artifact;
- the manifest and issued predictions (bound automatically).

The candidate is parameter-free, but the numerical comparator is fitted. Its
frozen parameters must therefore be bound as a model artifact when predictions
are issued for the new cohort.

## Current blocker

The repository does not contain an untouched cohort, authoritative parent map,
independent custodian attestation, or sealed outcome digest. The template must
therefore fail real preflight today. That is an evidence boundary, not a code
failure.
