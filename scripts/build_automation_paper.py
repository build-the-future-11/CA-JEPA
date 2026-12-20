#!/usr/bin/env python3
"""Generate a complete manuscript revision only from completed study receipts."""
import json
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from evaluate_external_future_shape import digest, write

ROOT = Path("manuscript/automation_20261203")
STUDY = Path("results/raw_automation_mps_20261203")
EVALUATION = Path("results/raw_automation_evaluation_20261203")
ARMS = [(0, 0, "Matched control"), (1, 0, "Robust augmentation"), (0, 1, "Area loss"), (1, 1, "Robust + area")]


def name(seed, r, a):
    return f"seed{seed}_robust{r}_area{a}"


def interval(values, digits=3):
    values = np.asarray(values, dtype=float)
    return f"{values.mean():.{digits}f} [{values.min():.{digits}f}, {values.max():.{digits}f}]"


def table(headers, rows, columns):
    return ("\\begin{tabular}{" + columns + "}\\toprule\n" + " & ".join(headers) + r" \\" +
            "\n\\midrule\n" + "\n".join(" & ".join(map(str, row)) + r" \\" for row in rows) +
            "\n\\bottomrule\\end{tabular}\n")


def main():
    study = json.loads((STUDY / "summary.json").read_text())
    if study["completed_fits"] != 12 or study["declared_fits"] != 12:
        raise ValueError("Cannot generate completed-study paper from incomplete matrix")
    evaluation = json.loads((EVALUATION / "summary.json").read_text())
    receipt = json.loads((EVALUATION / "receipt.json").read_text())
    for path, expected in receipt["artifacts"].items():
        if digest(EVALUATION / path) != expected:
            raise ValueError("Changed evaluation artifact")
    fits = {r["fit"]: r for r in study["fits"]}
    seeds = (11, 23, 37)
    previous = Path("manuscript/development_20261201")
    generated = ROOT / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    for path in (previous / "generated").iterdir():
        shutil.copy2(path, generated / path.name)
    fit_rows = []
    for r, a, label in ARMS:
        rows = [fits[name(s, r, a)]["reports"]["skov3_transfer"] for s in seeds]
        fit_rows.append([label, interval([v["group_mean_dice"] for v in rows]),
                         interval([100 * v["group_area_mae"] for v in rows], 2),
                         interval([100 * v["coverage"] for v in rows], 1)])
    (generated / "automation_ablation.tex").write_text(table(
        ["Training arm", "SKOV-3 Dice", "Area MAE (pp)", "QC coverage (\\%)"], fit_rows, "lrrr"))
    bbbc_rows = []
    old_name = "scratch_segmenter_v4_resolution_20261201"
    old = evaluation[old_name]
    subsets = ("TScratch", "Melanoma", "HEK293")
    bbbc_rows.append(["Historical v4"] + [f'{old["bbbc"][d]["image_mean_dice"]:.3f}' for d in subsets]
                     + [str(sum(old["bbbc"][d]["accepted_images"] for d in subsets)) + "/56"])
    for r, a, label in ARMS:
        scores = [evaluation[name(s, r, a)]["bbbc"] for s in seeds]
        bbbc_rows.append([label] + [f'{np.mean([v[d]["image_mean_dice"] for v in scores]):.3f}' for d in subsets]
                         + [f'{np.mean([sum(v[d]["accepted_images"] for d in subsets) for v in scores]):.1f}/56'])
    (generated / "automation_bbbc.tex").write_text(table(
        ["Model/arm", "TScratch", "Melanoma", "HEK293", "Accepted"], bbbc_rows, "lrrrr"))
    raw_rows = []
    primary = evaluation[name(11, 1, 1)]
    control = evaluation[name(11, 0, 0)]
    for identifier, label in [(old_name, "Historical v4")] + [(name(11, r, a), label) for r, a, label in ARMS]:
        row = evaluation[identifier]["forecast"]["identity"]
        for method, short in (("automatic_front", "front"), ("automatic_hybrid", "hybrid")):
            m = row[method]
            score = "---" if m["conditional_shape_mae"] is None else f'{m["conditional_shape_mae"]:.5f}'
            lower, upper = m["all_case_mae_bounds"]
            raw_rows.append([f"{label}, {short}", f'{m["issued_cases"]}/6', score, f"[{lower:.5f}, {upper:.5f}]"])
    (generated / "automation_raw.tex").write_text(table(
        ["Segmentation and forecast", "Issued", "Conditional MAE", "All-case risk bounds"], raw_rows, "lrrr"))
    labels = {"identity": "Original", "gamma_0.7": "Gamma 0.7", "illumination_gradient": "Illumination",
              "resolution64": "64 pixels", "resolution96": "96 pixels", "rotate90": "Rotation", "crop_pad_10pct": "Crop/padding"}
    stress_rows = []
    for variant, label in labels.items():
        left, right = [d["forecast"][variant]["automatic_front"] for d in (old, primary)]
        stress_rows.append([label, f'{left["issued_cases"]}/6', f'{right["issued_cases"]}/6',
            "[" + ", ".join(f"{x:.4f}" for x in left["all_case_mae_bounds"]) + "]",
            "[" + ", ".join(f"{x:.4f}" for x in right["all_case_mae_bounds"]) + "]"])
    (generated / "automation_stress.tex").write_text(table(
        ["Input", "v4 issued", "New issued", "v4 risk bounds", "New risk bounds"], stress_rows, "lrrrr"))
    # Every seed and failure is shown; no target-selected best-seed plot.
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 3, figsize=(6.5, 3.1))
    colors = ["#546A7B", "#278A95", "#C18C32", "#8B4C77"]
    short_labels = ["Control", "Robust", "Area", "Both"]
    for arm_index, (r, a, _) in enumerate(ARMS):
        for seed_index, seed in enumerate(seeds):
            metrics = fits[name(seed, r, a)]["reports"]["skov3_transfer"]
            for ax, metric, factor in ((axes[0], "group_mean_dice", 1), (axes[1], "group_area_mae", 100)):
                ax.scatter(arm_index + (seed_index - 1) * .12, factor * metrics[metric], color=colors[arm_index], s=27)
    axes[0].set_ylabel("Acquisition-mean Dice")
    axes[0].set_title("SKOV-3\nsegmentation")
    axes[1].set_ylabel("Absolute area error (pp)")
    axes[1].set_title("SKOV-3\nmeasurement")
    for ax in axes[:2]:
        ax.set_xticks(range(4), short_labels, rotation=25, ha="right")
        ax.grid(axis="y", alpha=.2)
    coverage = np.array([[evaluation[name(s, 1, 1)]["forecast"][v]["automatic_front"]["issued_cases"] for v in labels] for s in seeds])
    axes[2].imshow(coverage, vmin=0, vmax=6, cmap="Blues", aspect="auto")
    axes[2].set_title("Full-factor front\ncases issued / 6")
    axes[2].set_yticks(range(3), [f"Seed {s}" for s in seeds])
    axes[2].set_xticks(range(7), ["Orig.", "Gamma", "Light", "64px", "96px", "Rot.", "Crop"], rotation=55, ha="right")
    for i in range(3):
        for j in range(7):
            axes[2].text(j, i, str(coverage[i, j]), ha="center", va="center", color="white" if coverage[i, j] > 3 else "black")
    fig.tight_layout()
    fig.savefig(generated / "automation_results.png", dpi=200)
    fig.savefig(generated / "automation_results.pdf")
    plt.close(fig)
    front = json.loads(Path("results/lean_front_20261203/summary.json").read_text())
    p = primary["forecast"]["identity"]["automatic_front"]
    c = control["forecast"]["identity"]["automatic_front"]
    primary_dice = fits[name(11, 1, 1)]["reports"]["skov3_transfer"]["group_mean_dice"]
    control_dice = fits[name(11, 0, 0)]["reports"]["skov3_transfer"]["group_mean_dice"]
    primary_mean = np.mean([fits[name(s, 1, 1)]["reports"]["skov3_transfer"]["group_mean_dice"] for s in seeds])
    control_mean = np.mean([fits[name(s, 0, 0)]["reports"]["skov3_transfer"]["group_mean_dice"] for s in seeds])
    fit_table = []
    for r, a, label in ARMS:
        for seed in seeds:
            f = fits[name(seed, r, a)]
            m = f["reports"]["skov3_transfer"]
            e = evaluation[name(seed, r, a)]["forecast"]["identity"]["automatic_front"]
            fit_table.append([label, seed, f["selected_epoch"], f'{m["group_mean_dice"]:.4f}',
                              f'{100*m["group_area_mae"]:.2f}', f'{e["issued_cases"]}/6',
                              "[" + ", ".join(f"{x:.4f}" for x in e["all_case_mae_bounds"]) + "]"])
    (generated / "automation_all_seeds.tex").write_text(table(
        ["Arm", "Seed", "Epoch", "Dice", "Area pp", "Issued", "Forecast risk bounds"], fit_table, "lrrrrrl"))
    text = r"""\section{Raw automation results and remaining failure modes}
All 12 declared segmentation fits completed, and every saved checkpoint replayed
its two-case CPU check exactly. Table~\ref{tab:rawablation} reports all three
initializations; brackets are seed ranges, not confidence intervals. The
segmentation population comprises 333 SKOV-3 images from 118 acquisition IDs;
it is different from the six eligible longitudinal forecast units.

\begin{table}[htbp]\centering\scriptsize
\input{generated/automation_ablation.tex}
\caption{Matched source-only factor ablation. Each cell reports mean [minimum,
maximum] across three seeds. Area error is in percentage points. All-image Dice
is descriptive even for cases that the operational QC gate rejects.}
\label{tab:rawablation}\end{table}

For the declared seed-11 realization, full-factor SKOV-3 Dice is
PRIMARYDICE versus CONTROLDICE for its matched control. A segmentation gain,
if present in an individual arm or seed, is not sufficient for forecasting qualification: area bias,
completeness, spatial allocation and horizon transfer are separate failure
mechanisms. All 12 per-seed outcomes and selected epochs appear in the appendix;
we do not select a favorable seed using target results.
Across three seeds the full-factor mean Dice is PRIMARYMEAN versus CONTROLMEAN
for the matched control, and it is worse in every paired seed. Neither added
factor improves three-seed mean Dice on this transfer population. The area-only
seed-11 gain reverses in the other two seeds. These observed failures reject
promotion of the proposed combined change; they do not prove that all forms
of augmentation or area-aware training are ineffective.
Seven of 12 fits select the final allowed epoch. The matched 12-epoch budget
therefore does not establish convergence or an optimal training budget. Longer
source-only budget ablations are needed before attributing all transfer losses
to the model design rather than incomplete optimization; the current claims
are restricted to the executed budget.

\begin{figure}[htbp]\centering
\includegraphics[width=\linewidth]{generated/automation_results.png}
\caption{Each point is a fitted seed on the same SKOV-3 segmentation population.
The right panel preserves every failed forecast under each declared stress.
Neither seeds nor perturbation copies are independent biological replicates.}
\end{figure}

\subsection{External segmentation is not reliable automatic issuance}
\begin{table}[htbp]\centering\small
\input{generated/automation_bbbc.tex}
\caption{BBBC019 subset mean Dice and number accepted by source-selected QC.
New-arm entries average three seeds; a fractional accepted count is a mean,
not a fractional image. All 56 images and 31 annotation sensitivities remain
in the artifact-level ledger.}\label{tab:bbbc}\end{table}
The frozen historical v4 model accepts 33/56 images: 11/24 TScratch,
11/20 Melanoma and 11/12 HEK293. Its image-mean area errors are 17.51, 14.86
and 12.08 percentage points, respectively. Alternate annotations change its
mean Dice by $-0.03548$ on the seven paired TScratch images, $+0.00961$ on
20 Melanoma images, and $-0.00259$ on four HEK293 images. These are annotation
sensitivities on selected paired subsets, not independent estimates of
annotation reliability. All new models retain the same primary masks and
never choose the more favorable annotation per image.

\subsection{Six-case automatic forecasts and imaging stress}
\begin{table}[htbp]\centering\scriptsize
\input{generated/automation_raw.tex}
\caption{Declared primary seed 11, plus historical v4, on all six original
forecast cases. Conditional MAE uses only issued cases. The paired bounds
retain all cases and expose incomplete systems. No favorable conditional score
can establish all-case superiority.}\label{tab:rawforecast}\end{table}
The primary full-factor automatic front issues PRIMARYISSUED/6 original
forecasts; its matched control issues CONTROLISSUED/6. Its all-case MAE is
identified only within PRIMARYBOUNDS, compared with CONTROLBOUNDS for the
control. These statements retain uncertainty from failures without pretending
that a failed forecast has a measured error of either zero or one. The
historical fully automatic hybrid is replayed at MAE 0.089638, binding the new
evaluator to the prior evidence. Reference-area hybrids remain component
diagnostics and are not used to claim an automatic-area improvement.

\begin{table}[htbp]\centering\scriptsize
\input{generated/automation_stress.tex}
\caption{Frozen imaging stresses for the primary full-factor front and historical
v4 front. Bounds are acquisition-balanced all-case loss bounds, not uncertainty
bands. Rows reuse the same six outcomes.}\label{tab:rawstress}\end{table}
The stress matrix, seed variability, and cross-dataset rejection rates prevent
a general reliability claim. QC can reject a useful image or accept an
incorrect mask. Small-gap suppression may conceal threshold uncertainty, so
the new inference records retain the unsuppressed uncertainty and a suppression
flag. Source QC quantiles do not provide a target-domain coverage guarantee.
Cropping also changes the visible field while the stress target is held fixed;
that deliberate mismatch tests sensitivity and is not a biologically observed
forecast task. No target-label calibration repairs these results.

\subsection{A leaner implementation without an invented accuracy gain}
All five source folds and the all-source transfer selection choose
$\phi=\omega=1$, ordinary linear erosion. Thus the new damping degree of freedom
does not improve the source-selected result. Selected MAE is 0.040482 on GigaDB,
0.044498 on HUVEC and 0.069655 on SKOV-3; the last remains worse than frozen
numerical MAE 0.068849. Removing geometry yields 0.049937, 0.044548 and
0.067047, respectively. Spatial structure helps some domains and harms the
tiny target cohort relative to uniform-within-support survival. Full-image
uniform and shifted-shape controls are retained separately. HUVEC-only choice
transferred to GigaDB gives 0.044026, showing source-domain selection sensitivity.
Against the numerical reference on SKOV-3, the selected front improves four
acquisitions and harms two, with mean MAE difference $+0.000806$; one of six
exceeds the descriptive 0.01 harm margin. Mean excess harm is 0.008380 and the
mean of the two worst acquisition contrasts is 0.032899. The descriptive
20,000-resample acquisition bootstrap spans $[-0.020132,0.027570]$ and cannot
certify independent-parent superiority. The near-zero average therefore hides
material heterogeneity rather than establishing equivalence.

The exact padding optimization has a measured same-host median speedup of
SPEEDUP times over three alternating-order passes of 68 linear-erosion cases.
All 408 case/rule arrays are unchanged with maximum absolute difference zero.
This is a genuine computational improvement to that component; it does not
imply the same speedup for the segmentation-dominated raw pipeline or establish
production throughput under a specified load.

\subsection{What the complete manuscript does and does not establish}
The current revision supplies executed ablations, an additional segmentation
dataset, failure-aware metrics, preserved negative results, source code and
fitted checkpoints. It remains a development study. The original full-width
SimVP/PredFormer benchmark has source and fold preparation but no completed
official fits; compact comparisons cannot substitute for those architectures.
Both full-width definitions pass two synthetic batch-16 GPU optimizer steps
(38,292,868 SimVP and 25,396,224 PredFormer parameters). SimVP first fails a
20\% allocator cap and passes under a 50\% cap; PredFormer passes under 20\%.
Observed driver allocations are 3.66 and 1.89 GB respectively. These bounded
checks neither execute the 36-fit, 120-epoch matrix nor reproduce the upstream
training frameworks. PredFormer's three unused profiling imports are omitted
after an AST usage check; its layers and forward function are unchanged.
There is no independently admitted, untouched cohort with certified biological
parents, no independent-host scientific replication, and no publication or
author-approval receipt. A publishable empirical audit can report mixed and
negative findings; acceptance, clinical usefulness, and universal model
superiority do not follow from software completeness.
"""
    replacements = {"PRIMARYDICE": f"{primary_dice:.6f}", "CONTROLDICE": f"{control_dice:.6f}",
        "PRIMARYMEAN": f"{primary_mean:.6f}", "CONTROLMEAN": f"{control_mean:.6f}",
        "PRIMARYISSUED": str(p["issued_cases"]), "CONTROLISSUED": str(c["issued_cases"]),
        "PRIMARYBOUNDS": "$[" + ", ".join(f"{v:.6f}" for v in p["all_case_mae_bounds"]) + "]$",
        "CONTROLBOUNDS": "$[" + ", ".join(f"{v:.6f}" for v in c["all_case_mae_bounds"]) + "]$",
        "SPEEDUP": f'{front["optimization"]["median_speedup"]:.2f}'}
    for key, value in replacements.items():
        text = text.replace(key, value)
    (generated / "automation_results.tex").write_text(text)
    main = (previous / "main.tex").read_text()
    main = main.replace("Auditing Image and Shape Information\\\\in Small-Cohort Wound Forecasting",
                        "From Reviewed Masks to Raw Images:\\\\Auditing Small-Cohort Wound Forecasting")
    main = main.replace("1 December 2026\\\\\\small Development revision", "3 December 2026\\\\\\small Full development revision")
    start, end = main.index(r"\begin{abstract}"), main.index(r"\end{abstract}") + len(r"\end{abstract}")
    abstract = r"""\begin{abstract}
Microscopy provides spatial structure, but a useful automatic forecaster must
justify its image information and tolerate measurement error. We audit normalized
future wound area and 8-by-8 wound-gap occupancy in public scratch-assay data.
Historical image models fail to establish reliable area gains. A shape model
improves reused GigaDB development MAE from 0.115506 to 0.087489, but its frozen
HUVEC transfer fails; a subsequent causal fallback helps HUVEC and fails on
SKOV-3. We extend the study to raw-image automation with 12 matched compact
segmentation fits, three seeds, two factor ablations, 56 additional BBBC019
image/mask pairs, and all-case evaluation of six longitudinal forecasts under
seven imaging conditions. Three-seed full-factor mean segmentation Dice is
PRIMARYMEAN versus CONTROLMEAN for the matched control; the seed-11 automatic front
issues PRIMARYISSUED/6 original cases with all-case MAE bounds PRIMARYBOUNDS.
Source-selected damping collapses to ordinary erosion, preserving that negative
finding. Removing redundant reflected distance transforms gives SPEEDUP-fold
same-host component acceleration with all 408 forecast arrays unchanged. We
report area and spatial diagnostics, annotation sensitivity, rejection bounds,
and all seed outcomes. The evidence separates information utility, measurement
quality and computational efficiency; it does not establish universal transfer,
an independently validated automatic system or calibrated clinical predictions.
\end{abstract}"""
    for key, value in replacements.items():
        abstract = abstract.replace(key, value)
    main = main[:start] + abstract + main[end:]
    main = main.replace("The contribution is an auditable empirical investigation", "The contribution is an auditable empirical investigation")
    main = main.replace("It has four parts:", "Its historical core has four parts:")
    main = main.replace("The study is deliberately framed around the evidence it can support.",
        "The raw-image extension adds a fixed factorial segmentation study, new external measurement evidence, complete-pipeline failure accounting, and an exact implementation acceleration. The study is framed around the evidence it can support.")
    main = main.replace("\\input{generated/completion.tex}\n", "")
    main = main.replace(r"\section{Interpretation and limits}",
        "\\input{generated/completion.tex}\n\\input{automation_methods.tex}\n\\input{generated/automation_results.tex}\n\n" + r"\section{Interpretation and limits}")
    main = main.replace("A compact challenge package supports cache-based refitting; independent-host reproduction and public redistribution terms remain unresolved.",
        "The new supplement binds code, compact checkpoints, source and target identities, per-case predictions, and the local test receipt. GPU refitting may differ at rounding level because of the documented MPS operation. Independent-host reproduction and final public-release declarations remain unresolved.")
    main = main.replace("The December 1 isolated package environment passes 231 tests; it runs on the same host, not an independent laboratory machine.",
        "The December 1 isolated package environment passed 231 tests; the pre-extension 2 December source passed 296 tests locally and on hosted CI. The current local test receipt is distributed with this revision; none of these checks constitutes independent laboratory replication.")
    main = main.replace(r"\begin{thebibliography}{99}", r"""The raw-image extension makes the measurement bottleneck explicit through
matched factor ablations, all-seed reporting, an additional 56-image challenge,
and complete accounting of rejection under imaging stress. It does not qualify
the declared combined candidate for promotion. The exact distance-transform
repair provides a separately verified computational gain. A rigorous next study
must freeze the whole raw-image pipeline, use independently identified
biological parents, and assess completeness and harm as well as average error.

\begin{thebibliography}{99}""")
    main = main.replace(r"\end{thebibliography}", r"""\bibitem{bbbc019} Broad Bioimage Benchmark Collection. BBBC019v2: Collective cell migration. CC BY 3.0. Accessed 3 December 2026. \url{https://bbbc.broadinstitute.org/BBBC019}.
\bibitem{zaritskyseg} A. Zaritsky, N. Manor, L. Wolf, E. Ben-Jacob, and I. Tsarfaty. Benchmark for multi-cellular segmentation of bright field microscopy images. \emph{BMC Bioinformatics} 14:319, 2013. \url{https://doi.org/10.1186/1471-2105-14-319}.
\end{thebibliography}""")
    appendix = r"""\section{All raw-automation seeds}
\begin{table}[!h]\centering\scriptsize
\input{generated/automation_all_seeds.tex}
\caption{Every completed fit. Epoch is zero-based. Dice and area error refer to
the 333-image segmentation population; issuance and risk bounds refer to six
original automatic-front forecasts. These populations and units must not be
interchanged.}\end{table}

\section{Data needed for rigorous automatic forecasting}
The next cohort must identify laboratory, biological preparation, day, plate,
well and field, with raw prefixes and independently reviewed future masks.
Parent-level splits must precede any image or threshold tuning. The controlled
32-sequence wound-series record at \url{https://zenodo.org/records/21031330}
requires owner approval and a data-transfer agreement; sequence count is not
verified independent-parent count. WHAD needs authoritative clock and well
mapping before forecast admission. Cell Tracking Challenge data may stress
representations, but individual-cell masks are not interchangeable with wound
gap outcomes. The old 67/79-parent proposal is not a validated power design for
the changed automatic pipeline. A new independent pilot must estimate paired
parent variation and failure probability, justify the practical margin, and
simulate the exact frozen decision rule. Access, custody and publication remain
external work; this appendix does not claim that those studies ran.
"""
    main = main.replace(r"\end{document}", appendix + "\n" + r"\end{document}")
    (ROOT / "main.tex").write_text(main)
    write(ROOT / "evidence_bindings.json", {"study": digest(STUDY / "summary.json"),
        "evaluation": digest(EVALUATION / "receipt.json"), "front": digest(Path("results/lean_front_20261203/receipt.json")),
        "generator": digest(Path(__file__)), "generated_files": {p.name: digest(p) for p in sorted(generated.iterdir()) if p.is_file()}})
    print({"manuscript": str(ROOT / "main.tex"), "completed_fits": 12, "evaluated_models": len(evaluation)})


if __name__ == "__main__":
    main()
