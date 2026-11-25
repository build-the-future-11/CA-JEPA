# Full-resolution continuation protocol

The previous paper, archive, source snapshots, predictions and invalidation ledger remain retained. This follow-up is exploratory because the existing public test outcomes have already been examined. It cannot be described as independent confirmation.

All 31 original microscopy archives are decoded again at 256 by 256 pixels. No 64-pixel image is upscaled. Labels, masks, timestamps, descriptors, movie identities and split roles must match the earlier dataset exactly. “Full resolution” here means the manuscript's proposed 256-pixel working input; raw camera frames are larger. Physical acquisition clocks and biological preparation independence remain unresolved.

The frozen matrix is in `results/continuation_20261119/plan.json`:

1. Ten full-architecture 256-pixel fine-tunes (CA-JEPA and fixed weights, five seeds) start from the retained 64-pixel checkpoints. Both receive eight additional updates, batch size two, learning rate 0.0001, and the original objective. Warm starts restore the model state, including EMA and auxiliary-scale buffers, but reset optimizers. No fresh normalizer warm-up is performed; inherited scales depend on the earlier selected checkpoint. Selection begins after two updates. This tests actual high-resolution training of the original encoder, not just a numerical check. It is a limited fine-tuning budget, not training from scratch to convergence.
2. Twenty-five improved 256-pixel runs compare residual CA-JEPA, role-matched fixed weights, pooled fixed weights, a supervised numerical residual model, and an unanchored CA-JEPA control. All use a learned stride-four image stem, the full residual-stage widths and latent dimension, batches of four, up to 40 epochs/two updates per epoch, and five seeds. The new stem processes the original 256-pixel input before learned downsampling; its efficiency is an architectural change, not evidence that the original encoder became faster.
3. Five residual-CA runs restore the original auxiliary objective and normalization as a training-package ablation.
4. Ten matched residual CA/fixed-role runs at 64 pixels provide a resolution comparison with the improved architecture and otherwise identical schedules.

The residual forecaster begins at the observed-prefix constant-rate prediction and learns bounded additive corrections to its positive component medians. Its hurdle prior is also based solely on that observed trend. This imports a strong numerical inductive bias into both streams; improvement cannot be credited to images or to adaptive weights without the corresponding controls. Missing numerical observations disable this prior. Future targets never construct it.

The improved training package reduces auxiliary and collapse coefficients, floors frozen warm-up normalizers at 0.01, ramps the auxiliary budget over five epochs, and adds a fixed absolute-error score for individual component medians. This component score is not mislabeled as the exact mixture median; evaluation still uses exact mixture quantiles. Selection begins at epoch four, after controller updates have occurred, for all matched methods. The numerical comparator disables image-related auxiliaries and collapse penalties as in the earlier harness.

Reported evidence will include every declared seed, failure, selected epoch, controller update count, source/data/checkpoint hash, per-movie/horizon outcome, point error and uncertainty score. The constant-rate baseline remains an explicit comparator. The public test set is small, preparation identities are unverified, and no favorable selected seed or horizon can replace the complete comparison.

## Pre-execution source corrections

Before any residual suite began, two explicit source amendments were retained in the continuation directory. The first keeps the positive residual correction differentiable at a zero rate prior. The second gives meta sampling its own random generator, ensuring identical fitting minibatches for the role-matched control. All 90 tests passed, including an end-to-end minibatch identity test. The earlier source snapshots remain retained; the already-running original-encoder suite uses its original frozen source. No configuration, data, split or completed result was changed by either amendment.

## Separately frozen numerical repair

The original matrix is preserved through completion. Residual CA seed 23 reproduced a nonfinite meta-gradient at its second controller update: a disabled outer mean-error term still evaluated a log-normal mean at virtual scale 35.487, overflowing before multiplication by zero. The repaired protected score omits disabled terms from computation and differentiation. The identical virtual outputs then gave score 1.748361 and finite meta-gradient norm 0.001608. An independent regression test failed before and passed after the correction; all 91 tests passed.

The repair plan in `results/continuation_20261119/repair_v3/plan.json` reruns all 40 nonlegacy slots, including every fixed control, with unchanged configuration bytes, datasets, split roles and architecture. Its source snapshot and outputs are separate from the original v2 matrix. These are 40 additional attempts, not replacements that erase the originals. The original-encoder ten-run fine-tune is retained and does not require this zero-coefficient correction. Any remaining genuine failures of the original objective are still reported, rather than suppressed.
