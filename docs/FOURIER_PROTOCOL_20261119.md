# Fourier composition inside residual CA-JEPA

The machine-readable plan in `results/fourier_20261119/plan.json` was frozen before the first efficacy run. It binds code, configuration, split, data, software checks and the resource probe. This is an exploratory extension on an already examined test set, not a new confirmatory test.

## Model

For each registered measured image channel, reflect-pad by eight pixels, apply an orthonormal real 2-D FFT, multiply by three smooth radial masks, and invert while retaining complex phase. The masks are nonnegative and sum to one, including an explicit DC assignment to the coarse band. Signed spatial bands therefore sum to the original image up to floating-point error. The overlapping bands are not an orthogonal energy decomposition or identified biological layers.

Two cutoffs start at 0.06 and 0.18 cycles per pixel, with sigmoid temperature 0.015. The learned version parameterizes positive ordered intervals by softplus and normalizes their sum to the maximum radial frequency. These frequencies are not wavelengths in nanometres. Pixel-scale frequency is also not a common physical length scale across these acquisitions.

A shared small CNN encodes each channel/band. Its input is average-pooled fourfold for compute, while the FFT, band mean/absolute mean/RMS, and recomposition use all 256-by-256 pixels. Channel and band identity embeddings, the three statistics, attention weights and bounded gains form a feature representation and a recomposed image for each measured channel. Gains are `1 + 0.5*tanh(logit)`. The existing full image backbone encodes the recomposition, and a projected band representation is added to its output.

Gains start at one and the feature projection at zero. The wrapper is initialized in a private random-number context after all shared components, preserving the raw backbone, downstream parameter initialization and training random stream. The entire encoder, including the composition module, has an EMA target copy. The new parameters participate in ordinary online updates and the differentiable CA meta-update. No future image enters an issued forecast.

The composition control uses three identical raw-image shares (`image / 3`) in place of frequency bands, with the same wrapper parameters. It tests frequency separation against an otherwise shared learned raw-image transformation. Fixed and learned Fourier arms differ only in whether the ordered cutoff parameters are optimized.

Interpretive limit: the raw-share control matches stored parameter counts and wrapper structure. Its identical shares and symmetric initial band embeddings can reduce effective token diversity, so it does not establish equal functional expressivity or isolate Fourier transforms from every possible alternative filter bank. This clarification does not change the frozen implementation or comparison.

## Frozen comparison

- Five arms: numerical residual; raw-image residual CA-JEPA; composition-control CA-JEPA; fixed-band Fourier CA-JEPA; learned-band Fourier CA-JEPA.
- Five seeds each: 11, 23, 37, 51, 71; 25 declared attempts, including failures in the denominator.
- All 31 public movies redecoded at 256 pixels. Unchanged roles: 12 fit, 6 meta, 3 selection, 5 calibration, 5 test movies.
- Observed acquisition indices through 12; target indices 24 and 36. Five test movies have eight eligible outcomes. No physical-hour interpretation.
- Same residual anchor, full backbone, batch size four, two updates per epoch, 40-epoch maximum, two warmup epochs, selection from epoch four, patience ten, optimizer and revised objective as the retained residual experiment.
- Image arms have matched initialization, alternating fit/meta roles and minibatch streams. The established numerical-only comparator pools fit and meta roles under supervised training; it is a practical comparator, not an isolated feature-removal control.
- Every completed run retains selection history, checkpoint, predictions and mixture arrays for clean selection/calibration/test, image missing, image absent, numerical delayed, blur and both absent.
- The primary summary is movie-balanced MAE of the exact equal-seed predictive-mixture median. Also retain per-horizon and per-movie errors, seed dispersion, NLL, coverage, width, failure counts and training runtime.
- Compare each Fourier arm with raw images, numerical residual and the composition control; also compare learned versus fixed cutoffs. Report descriptive paired movie-bootstrap intervals. If seed failures occur, retain both survivor summaries and common-completed-seed contrasts.
- Recheck raw and numerical reruns against their earlier distributions to detect an unintended baseline change. Inspect selected Fourier checkpoints for cutoff, gain and feature-projection changes and relate performance to the predeclared image-availability and blur conditions.
- Do not retune based on these test scores or discard unfavorable outcomes.

## Channel and evidence limits

The real corpus has one grayscale channel. The module can accept multiple registered measured channels, and synthetic two-channel software tests check reconstruction and masks. No actual multi-wavelength efficacy is established. The CA-JEPA dataset pipeline currently has frame-level image availability; standalone composer support for partially missing individual channels is not an end-to-end multichannel dataset validation.

Seeds are optimization replicates, not biological replicates. Five calibration movies produce an unbounded distribution-free 90% simultaneous group interval. The runs do not establish convergence, tissue-healing prediction, cell-type segmentation, mechanistic frequency bands or new biomaterial utility.

Frequency-based attention and Fourier image filtering have prior art: [FcaNet (ICCV 2021)](https://openaccess.thecvf.com/content/ICCV2021/html/Qin_FcaNet_Frequency_Channel_Attention_Networks_ICCV_2021_paper.html) and [GFNet (NeurIPS 2021)](https://arxiv.org/abs/2107.00645). The contribution here is the matched integration and measured comparison in CA-JEPA, not Fourier transforms or spectral attention themselves.
