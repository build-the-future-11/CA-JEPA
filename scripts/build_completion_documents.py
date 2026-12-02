#!/usr/bin/env python3
"""Generate development cards and a manuscript extension from retained evidence."""
import json
from pathlib import Path

from evaluate_external_future_shape import digest


def main():
    diagnostics = Path("results/completion_diagnostics_20261201")
    imaging = json.loads((diagnostics / "imaging_stress.json").read_text())
    area = json.loads((diagnostics / "area_error.json").read_text())
    runtime = json.loads((diagnostics / "runtime.json").read_text())
    cards = Path("docs/MODEL_CARDS_20261201.md")
    artifacts = ["src/ca_jepa/boundary_forecast.py", "src/ca_jepa/shape_baselines.py", "src/ca_jepa/segmentation.py",
        "results/future_shape_candidate_20261127/numerical_model.npz",
        "results/future_shape_candidate_20261127/target_shape_anchor.npy",
        "results/scratch_segmenter_v4_resolution_20261201/checkpoint.pt"]
    hashes = {p: digest(Path(p)) for p in artifacts}
    cards.write_text("""# Current development model cards

Version: 1 December 2026. These cards describe the executed versions, not a
future confirmation selection. No model is authorized as a clinical tool,
biomaterial-ranking tool, autonomous laboratory controller or validated service.

## Fixed boundary/numerical hybrid

**Intended use:** nonclinical, exploratory 8x8 wound-gap occupancy forecasting on
the three exposed development domains. **Inputs:** two finite binary 256x256
causal prefix masks, area percentages, strictly ordered times, forecast time,
and a numerical prediction made with its retained feature contract. Images or
masks from the future must never enter issuance. Reference-area results assume
human-provided information; automatic-area results are reported separately.

**Algorithm:** causal linear erosion retaining deepest wound pixels, fractional
ties preserving mass, coarse aggregation, then an equal 50/50 blend with the
fitted numerical model. The numerical checkpoint and target anchor are required;
the whole hybrid is not parameter-free. The weight was declared after a failed
standalone SKOV-3 boundary test; all these outcomes are exposed development.

**Evidence:** SKOV-3 MAE 0.063733 versus retrospective strongest non-hybrid
0.067044, but only 2/6 units improve, the interval includes no benefit, and the
0.01 margin is not met. It loses to the strongest tested method in GigaDB and
HUVEC. No universal superiority, clinical utility or independent confirmation.

**Failures/exclusions:** fewer than two prefixes, invalid/binary-mask violations,
nonfinite or out-of-range areas, nonincreasing times and invalid horizons reject.
Every admitted case must have an explicit forecast or failure. Reference-mask
results exclude any assertion of automatic segmentation validity. Keep historical
failures and do not retune on protected outcomes.

## Historical fitted numerical comparator

**Role:** retained conservative default, not a claim of optimality. It predicts
the same occupancy endpoint using scalar prefix features, a fitted residual
kernel and the retained shape anchor. Training uses historical GigaDB development
groups; the new GigaDB cache averages repeated held-out predictions. HUVEC/SKOV-3
use the existing transfer feature mapping. Different prefix contracts prevent a
claim of equal information across all newly fitted baselines.

**Performance:** SKOV-3 reference-area MAE 0.068849; with v4 automatic areas,
0.090182. Area measurement error affects it materially. It does not output a
validated predictive interval. Check the saved feature/checkpoint/anchor hashes;
do not reuse a checkpoint with a new feature mapping without a new study.

## Strong deterministic comparators

Linear erosion was selected on the two source domains before the new SKOV-3
ranking. Constant front speed is the observed HUVEC winner; damped last-shape is
the observed SKOV-3 non-hybrid winner. They use causal geometry/scalars, have no
learned weights and were compared on the same 68 cases. Their domain-specific
rankings are retrospective, and none is a globally established strongest model.
The new study must select its comparator before its own outcomes are accessible.

## v4 segmentation and automatic hybrid

**Provenance:** 29,777-parameter compact U-Net, 16-epoch HUVEC development run at
128 pixels, epoch 14 selected by HUVEC validation, threshold 0.7, minimum gap 0.05.
D4 averaging, uncertainty/disagreement QC and rejection remain mandatory. A
prefix frame rejected by QC prevents a complete automatic forecast. Zero initial
estimated area is an explicit failure. No target label selected this checkpoint.

**Evidence:** exposed SKOV-3 segmentation Dice 0.628324, closed-negative
specificity 0.972222, image QC coverage 0.939940. All six original forecast cases
complete; fully automatic hybrid MAE is 0.089638. These are separate populations
and metrics; segmentation Dice does not establish forecasting improvement.

**Stress findings:** the new seven-variant test shows substantial loss of
completeness under illumination/resolution/crop changes. Automatic prefix-area
error and failure rates remain unresolved. Independent prefix review and a
deployment-specific input contract are required before any new-cohort claim.

## Version bindings

""" + "\n".join(f"- `{path}`: `{value}`" for path, value in hashes.items()) + "\n\nEvidence: `results/completion_diagnostics_20261201/receipt.json`,\n`results/research_closeout_20261201/challenge_audit.json`, and each original study receipt.\n")
    Path("results/completion_pass_20261201/model_bindings.json").write_text(json.dumps(hashes, indent=2) + "\n")
    lines = ["# Completed development diagnostics", "", "All results below use previously exposed outcomes; no confirmation occurred.", "",
        "| Imaging variant | Complete/6 | Conditional MAE |", "|---|---:|---:|"]
    for variant, row in imaging.items():
        value = f'{row["accepted_only"]["shape_mae"]:.6f}' if row["accepted_only"] else "undefined"
        lines.append(f'| {variant} | {row["complete"]} | {value} |')
    lines += ["", "Conditional MAEs use different accepted subsets and cannot be ranked as all-case efficacy. All-case bounds and every rejection are retained.", "",
        f'Automatic prefix-area MAE is **{area["mae_percentage_points"]:.3f} percentage points** across the 12 original prefix frames. No SKOV-3 calibration was fitted.', "",
        f'Current-host single-thread warm median latency is **{imaging["identity"]["warm_median_seconds"]:.3f} seconds per two-frame case**; the combined diagnostic process peaked at {runtime["process_peak_rss_bytes"] / 2**20:.1f} MiB RSS. This is not isolated production memory or an independent-host result.', "",
        "All six SKOV-3 relative horizons are 1, outside the source feature range of 3 to 8.33. One zero-area prefix is also outside source range. This identifies unsupported extrapolation as a plausible failure mechanism; it does not prove that horizon shift caused the neural losses. The source-selected temporal CNN transfers worse than ConvLSTM, confirming that source ranking is not target ranking. Nonzero gradients and recorded loss reductions rule out the earlier zero-gradient implementation failure for these fits, but do not establish convergence.", "",
        "Timing stress retains actual targets while perturbing the reported prefix gap. All 68 one-frame erosion requests reject, while last-mask persistence remains defined. Rescaling and translating the entire clock changes erosion predictions by zero. GigaDB erosion MAE rises from 0.040482 to 0.052623/0.052442 for half/double prefix gaps; SKOV-3 damped shape rises from 0.067044 to 0.068724/0.086431. These are clock-error sensitivities, not evidence at newly observed horizons.", "",
        "The 36 hypothetical bootstrap scenarios preserve 20,000 fixed-seed parent resamples and the any-failure rule. With 67 independent normal parents, assumed SD 0.03 and true gain 0.02, simulated support is 0.7275 without failures and 0.38 with 1% independent per-parent failure. At the 0.01 boundary it is 0.025 without failure. There are only 400 simulated studies per scenario; zero observed false support does not imply zero risk. These assumptions are not an empirical recruitment recommendation. F11/F12/F13 remain open for the real next study.", ""]
    Path("docs/DEVELOPMENT_DIAGNOSTICS_20261201.md").write_text("\n".join(lines))
    tex_rows = []
    for variant, row in imaging.items():
        label = variant.replace("_", r"\_")
        value = f'{row["accepted_only"]["shape_mae"]:.6f}' if row["accepted_only"] else "---"
        tex_rows.append(f'{label} & {row["complete"]}/6 & {value} \\\\')
    extension = r"""\section{Expanded development comparisons and automatic-input audit}
This extension was completed on 1 December 2026. It retains the earlier studies
and their failures. The new cache contains 68 unique forecasts from 45 acquisition
groups: 47/28 GigaDB, 15/11 HUVEC and 6/6 SKOV-3 cases/groups. Repeated forecasts
are not additional biological units. Twenty-nine methods were evaluated,
including geometry, closure curves, optical flow, a prefix-calibrated KPP
occupancy surrogate, grouped ridge/RBF fits, and compact neural comparators.
Five source outer folds and three inner folds govern regressor tuning; 54 neural
fits use three seeds and 120 fixed epochs. No SKOV-3 group enters fitting.
These compact models are not reproductions of full SimVPv2 or PredFormer
\cite{openstl,predformer}; the recurrent comparison is a compact ConvLSTM
adaptation \cite{convlstm}.

The strongest observed non-hybrid has MAE 0.040482 (GigaDB linear erosion),
0.044203 (HUVEC front speed) and 0.067044 (SKOV-3 damped shape). A fixed equal
boundary/numerical hybrid reaches 0.063733 on SKOV-3 but improves only 2/6 units
against damped shape; its interval includes zero and its mean advantage is below
0.01. It loses to the strongest baseline in the other domains. Source-selected
erosion and retrospective domain rankings are kept separate. ConvLSTM, temporal
CNN and numerical MLP SKOV-3 MAEs are 0.087576, 0.213102 and 0.252670.
Every SKOV-3 relative horizon is 1 versus the source range 3--8.33, identifying
an extrapolation risk without demonstrating a causal explanation of failure.
Historical numerical features and new two-prefix features differ, so budgets
are audited rather than claimed universally equal.

The v3 raw-image bridge rejects two of six cases. A separately declared v4
segmenter improves transfer Dice to 0.628324 and closed-negative specificity to
0.972222, and all six original forecast cases complete. The automatic-mask,
reference-area hybrid scores 0.063817, while fully automatic masks and areas
score 0.089638 versus 0.068849 reference-area numerical and 0.090182 numerical
with the same automatic areas. Automatic prefix-area MAE is 7.936 percentage
points. No target-based area calibration was fitted.

\begin{table}[htbp]\centering
\begin{tabular}{lrr}\toprule
Image perturbation & Complete & Conditional MAE \\
\midrule
""" + "\n".join(tex_rows) + r"""
\bottomrule\end{tabular}
\caption{Declared v4 imaging stresses on six exposed SKOV-3 cases. Conditional
scores use different accepted sets; failed cases remain in the ledger and no
accepted-only score can establish all-case efficacy.}
\end{table}

Timing perturbations retain the original outcome while halving/doubling the
reported prefix gap. GigaDB erosion MAE changes from 0.040482 to
0.052623/0.052442. All 68 missing-previous-prefix erosion requests reject;
last-mask persistence remains defined. Affine changes of the full clock have
zero effect. These tests assess sensitivity to input errors, not accuracy at
unobserved horizons. The single-thread current-host warm median is approximately
0.49 seconds per two-frame automatic case; total diagnostic-process peak RSS is
about 479 MiB, not a production memory guarantee.

A hypothetical operating-characteristic study uses the exact 20,000-resample
parent-bootstrap rule. At 67 parents, assumed normal paired SD 0.03 and true
advantage 0.02, support occurs in 72.75\% of 400 simulations without failure and
38\% with 1\% independent per-parent failure. At the margin boundary, false
support is 2.5\% without failure. Distributional variants and every scenario are
retained. These are assumed populations, not a measured power calculation for
this hybrid. Independent parent variation and a justified effect above the
margin are still missing.

The conclusion remains development-only: retain the numerical default, do not
promote the automatic pipeline, and obtain admitted untouched data and
independent custody before any confirmatory claim. The density-based mechanistic
benchmark is excluded for absent measured cell-density and physical-calibration
inputs; the occupancy surrogate is not biological parameter estimation
\cite{johnston}.
"""
    Path("manuscript/development_20261201/generated/completion.tex").write_text(extension)
    path = Path("manuscript/development_20261201/main.tex")
    tex = Path("manuscript/arxiv_20261127/main.tex").read_text()
    tex = tex.replace(r"27 November 2026\\\small arXiv submission package; not submitted",
                      r"1 December 2026\\\small Development revision for author review; not submitted")
    tex = tex.replace(r"\section{Conclusion}", r"\input{generated/completion.tex}" + "\n\n" + r"\section{Conclusion}")
    tex = tex.replace("The current Python 3.11 environment passes 195 tests.",
        "The historical Python 3.11 environment passed 195 tests. The December 1 isolated package environment passes 231 tests; it runs on the same host, not an independent laboratory machine.")
    old = "The retained shape protocol fixes a 0.01 practical MAE margin and, using the development dispersion only as a planning proxy, calls for 67 complete authoritative biological parents or 79 recruited at 15\\% attrition."
    new = "The historical shape protocol proposed 67 complete parents or 79 recruited at 15\\% attrition. That count is not validated for the new hybrid: proving superiority beyond the 0.01 margin requires an expected gain larger than the margin and an independent-parent dispersion estimate. The observed gain is below the margin, so more samples alone cannot justify that assumed effect."
    if old not in tex:
        raise ValueError("Expected historical power paragraph not found")
    tex = tex.replace(old, new)
    tex = tex.replace("This is a local arXiv submission package, not an uploaded or accepted preprint.",
        "This is a local development revision for author review, not an uploaded or accepted preprint. A compact challenge package supports cache-based refitting; independent-host reproduction and public redistribution terms remain unresolved.")
    tex = tex.replace("Thus spatial shape is predictive in some development settings,", "A December extension compares 29 methods and finds no cross-domain hybrid winner. Fully automatic forecasting completes six original SKOV-3 cases but loses completeness under imaging perturbations and remains limited by area error. Thus spatial shape is predictive in some development settings,")
    tex = tex.replace(r"\clearpage\appendix", r"\appendix")
    tex = tex.replace(r"\begin{thebibliography}{9}", r"\begin{thebibliography}{99}")
    tex = tex.replace(r"\end{thebibliography}", r"""\bibitem{johnston} S. T. Johnston et al. Estimating cell diffusivity and cell proliferation rate by interpreting IncuCyte ZOOM assay data using the Fisher--Kolmogorov model. \emph{BMC Systems Biology} 9:38, 2015. \url{https://pmc.ncbi.nlm.nih.gov/articles/PMC4506581/}.
\bibitem{convlstm} X. Shi et al. Convolutional LSTM Network: A Machine Learning Approach for Precipitation Nowcasting. 2015. \url{https://arxiv.org/abs/1506.04214}.
\bibitem{openstl} OpenSTL contributors. OpenSTL: A Comprehensive Benchmark of Spatio-Temporal Predictive Learning. Official implementation, accessed 1 December 2026. \url{https://github.com/chengtan9907/OpenSTL}.
\bibitem{predformer} PredFormer authors. Video Prediction Transformers without Recurrence or Convolution. Official implementation, accessed 1 December 2026. \url{https://github.com/yyyujintang/PredFormer}.
\end{thebibliography}""")
    path.write_text(tex)


if __name__ == "__main__":
    main()
