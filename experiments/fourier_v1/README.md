> **Historical prototype record.** This directory retains the earlier untrained demo and its software checks. The integrated CA-JEPA implementation is in [spectral.py](../../src/ca_jepa/spectral.py), with completed forecasting comparisons in the [Fourier report](../../results/fourier_20261119/REPORT.md).

# Channel-by-frequency composition prototype

This is a separate experiment, not a replacement for the released CA-JEPA or a
new validated result. It combines two independent axes:

* **Measured channel:** an actual registered imaging channel, such as brightfield
  or a measured fluorescence band. A channel is not synthesized from grayscale.
* **Spatial frequency:** coarse-to-fine variation within each channel, measured
  in cycles per pixel. It is not optical wavelength, tissue depth, or a semantic
  biological compartment.

## Implemented architecture

`FourierBands` computes a 2D real FFT for each measured channel. Ordered, optionally
learnable radial cutoffs produce three smooth overlapping masks. The masks sum
to one at every frequency. Multiplication retains complex phase; inverse FFT
produces signed band images. Their sum reconstructs each measured channel to
floating-point precision, even after cutoff learning. DC belongs to the coarse
band. Do not clip or normalize individual bands before reconstructing them.

`ChannelFrequencyComposer` encodes each channel-band pair using a shared small
CNN, adds channel and band identity embeddings, and learns attention over those
pairs. The resulting embedding can later replace a visual encoder's output.
It also produces input-conditioned band gains in [0.5, 1.5] and recomposes each
channel separately. Gains initialize to one, so initial composition is identity.
Feature fusion does not pretend to create a new physical wavelength image.
Reconstruction is guaranteed by the partition; useful learned composition is
not guaranteed. Attention weights are not causal explanations or biological labels.

Missing channels are excluded before the FFT and from attention. A sample with
no measured channels is rejected. The frame module has no access to future
frames, outcomes, or sequence statistics. A later temporal integration must
still enforce the existing observed-prefix boundary.

## Current evidence and limitations

The existing scratch data have one grayscale channel. The demo uses a verified
frame from a **fitting** movie. Multichannel tests use explicitly synthetic
arrays, not fabricated fluorescence observations. No Fourier forecast model has
been trained or compared on the public test set. No claim of better accuracy,
denoising, independent biological layers, or novel Fourier learning follows.

The prototype uses registered equal-size channels and shared frequency cutoffs.
Registration, microscope calibration, channel bleed-through correction, and
development-only intensity normalization are not implemented here. Different
pixel sizes require physical spatial-frequency calibration. Reflection padding
mitigates periodic edge artifacts but does not remove them completely. Smooth
bands overlap, so their separate energies are not an additive energy partition.
All original bands remain available even when learned composition changes them.

## Reproduce

From the repository root:

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -m pytest -q experiments/fourier_v1/test_model.py
MPLCONFIGDIR=tmp/matplotlib XDG_CACHE_HOME=tmp/cache OMP_NUM_THREADS=1 .venv/bin/python experiments/fourier_v1/demo.py
```

## Next controlled forecasting experiment (not yet run)

Keep the numerical residual baseline and add an image-conditioned correction.
Compare raw-image encoding, fixed Fourier bands, learned Fourier bands, and a
local multiscale/wavelet control with matched training access and sensible
parameter/compute budgets. Test each measured channel alone and their combination
once genuine multichannel data exist. Include channel dropout, blur and intensity
perturbations; use fresh held-out experiments for confirmation. Preserve phase
in the main model; amplitude-only is an explicit ablation, not a substitute.
Do not add the adaptive auxiliary controller until the frequency representation
itself demonstrates added forecasting value.

Frequency-based neural representations already have precedents, including
[FcaNet (ICCV 2021)](https://openaccess.thecvf.com/content/ICCV2021/html/Qin_FcaNet_Frequency_Channel_Attention_Networks_ICCV_2021_paper.html)
and [Fourier neural operators](https://github.com/neuraloperator/neuraloperator/blob/main/doc/source/theory_guide/fno.rst).
The research question here is whether channel-by-frequency information helps
predict cellular trajectories beyond numerical history, not whether FFT layers
can be invented for the first time.
