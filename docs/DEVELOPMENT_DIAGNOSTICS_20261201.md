# Completed development diagnostics

All results below use previously exposed outcomes; no confirmation occurred.

| Imaging variant | Complete/6 | Conditional MAE |
|---|---:|---:|
| identity | 6 | 0.089638 |
| gamma_0.7 | 5 | 0.105353 |
| illumination_gradient | 4 | 0.097237 |
| resolution64 | 0 | undefined |
| resolution96 | 5 | 0.104294 |
| rotate90 | 6 | 0.089530 |
| crop_pad_10pct | 0 | undefined |

Conditional MAEs use different accepted subsets and cannot be ranked as all-case efficacy. All-case bounds and every rejection are retained.

Automatic prefix-area MAE is **7.936 percentage points** across the 12 original prefix frames. No SKOV-3 calibration was fitted.

Current-host single-thread warm median latency is **0.492 seconds per two-frame case**; the combined diagnostic process peaked at 479.0 MiB RSS. This is not isolated production memory or an independent-host result.

All six SKOV-3 relative horizons are 1, outside the source feature range of 3 to 8.33. One zero-area prefix is also outside source range. This identifies unsupported extrapolation as a plausible failure mechanism; it does not prove that horizon shift caused the neural losses. The source-selected temporal CNN transfers worse than ConvLSTM, confirming that source ranking is not target ranking. Nonzero gradients and recorded loss reductions rule out the earlier zero-gradient implementation failure for these fits, but do not establish convergence.

Timing stress retains actual targets while perturbing the reported prefix gap. All 68 one-frame erosion requests reject, while last-mask persistence remains defined. Rescaling and translating the entire clock changes erosion predictions by zero. GigaDB erosion MAE rises from 0.040482 to 0.052623/0.052442 for half/double prefix gaps; SKOV-3 damped shape rises from 0.067044 to 0.068724/0.086431. These are clock-error sensitivities, not evidence at newly observed horizons.

The 36 hypothetical bootstrap scenarios preserve 20,000 fixed-seed parent resamples and the any-failure rule. With 67 independent normal parents, assumed SD 0.03 and true gain 0.02, simulated support is 0.7275 without failures and 0.38 with 1% independent per-parent failure. At the 0.01 boundary it is 0.025 without failure. There are only 400 simulated studies per scenario; zero observed false support does not imply zero risk. These assumptions are not an empirical recruitment recommendation. F11/F12/F13 remain open for the real next study.
