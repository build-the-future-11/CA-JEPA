# Primary-source and novelty audit

Checked 18 November 2026. Sources below were checked through publisher, author repository, or arXiv records. This is a targeted audit, not an exhaustive systematic review. Bibliography entries support background statements, not results for this repository.

| Source | Verified scope | Consequence for CA-JEPA |
| --- | --- | --- |
| [I-JEPA, CVPR 2023](https://openaccess.thecvf.com/content/CVPR2023/html/Assran_Self-Supervised_Learning_From_Images_With_a_Joint-Embedding_Predictive_Architecture_CVPR_2023_paper.html) | Predicts latent image targets from context. | Latent prediction itself is established. |
| [V-JEPA 2, arXiv:2506.09985](https://arxiv.org/abs/2506.09985) | Video representation learning and action-conditioned robotic latent prediction. | Conditioning latent dynamics on context/actions is established; robot performance does not validate microscopy. |
| [Cell-JEPA, arXiv:2602.02093](https://arxiv.org/abs/2602.02093) | Single-cell transcriptomic representation learning; the abstract distinguishes improved absolute-state reconstruction from effect-size estimation. | Biological JEPA is established; a better state representation need not improve response prediction. |
| [GB-JEPA, arXiv:2608.05928v2](https://arxiv.org/abs/2608.05928v2) | Graph-connected gene blocks as prediction units for single-cell transcriptomics. Version 2 is titled *Graph-structured joint-embedding prediction for single-cell transcriptomics*, revised 27 October 2026. | Add this recent biological JEPA precedent. Older search snippets use the prior BioM-JEPA title; cite the checked version. |
| [BioJEPA-AC author repository](https://github.com/GPTomics/biojepa) | Public software for action-conditioned cellular perturbation representation prediction. | Cite as software, not as a peer-reviewed empirical validation. The mutable README is not a frozen benchmark receipt. |
| [GradNorm, ICML 2018](https://proceedings.mlr.press/v80/chen18a.html) | Learns task balance through gradient magnitudes. | Adaptive auxiliary weighting must be compared with established alternatives. |
| [Learning to Reweight Examples, ICML 2018](https://proceedings.mlr.press/v80/ren18a.html) | One-step meta-gradient example weights from a separate clean dataset. | A bilevel loss controller is an application/design choice, not a new general principle. |
| [VICReg, arXiv:2105.04906](https://arxiv.org/abs/2105.04906) | Variance and covariance penalties address representation collapse. | Keep fixed safeguards and outcome evaluation; dispersion alone is insufficient evidence of useful biology. |
| [LoRA, arXiv:2106.09685](https://arxiv.org/abs/2106.09685) | Low-rank parameter corrections with a frozen base model. | Rank-constrained adaptation is established; temporal prefix safety and negative-transfer evidence are the task-specific questions. |
| [Conformal tutorial, arXiv:2107.07511v6](https://arxiv.org/abs/2107.07511v6) | Finite-sample coverage under appropriate exchangeability assumptions. | Use calibration groups, finite-rank arithmetic, and honest shift limitations; model uncertainty is not automatically calibrated. |
| [Zaritsky et al., GigaScience 2015](https://academic.oup.com/gigascience/article/4/1/s13742-015-0049-6/2707535) and [dataset DOI](https://doi.org/10.5524/100118) | 31 time-lapse scratch-assay experiments across six conditions, with 4-6 replicates per condition. | A small cellular-image development resource, not paired biomaterial training data. Acquisition independence requires metadata inspection. |
| [Ho et al., Nature Materials 2026](https://www.nature.com/articles/s41563-026-02682-8) | TrAP functional assays and tissue-repair experiments; journal volume 25, pages 1646-1657, DOI verified. The data-availability statement identifies article/supplementary data and statistical source tables. | Supports biological motivation and assay choice, not availability of a longitudinal machine-learning corpus. Published endpoint images are not automatically same-specimen time series. |
| [Cheong et al., J. Controlled Release 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13007785/) | Gaussian-process-guided hydrogel release optimization with active learning. | ML-guided biomaterial screening is established; forecasting alone does not prove prospective screening utility. |
| [ConvLSTM, arXiv:1506.04214](https://arxiv.org/abs/1506.04214) | Convolutional recurrent spatiotemporal prediction, initially precipitation nowcasting. | Provides a temporal image baseline family; cited performance does not transfer automatically to this assay. |

Some direct publisher opens returned browser verification/redirect errors. Publisher-indexed primary content remained available in search for the Ho and Zaritsky papers; the DOI, bibliographic record, and stated scope were cross-checked. No inaccessible supplementary image or metadata file was treated as downloaded or audited by this review.

## Defensible contribution wording

"We implement and evaluate a two-stream forecast model with a fixed observed-outcome objective, a context-conditioned allocation among auxiliary objectives, and a prospectively restricted adaptation procedure. The experiment tests whether these constraints improve held-out assay forecasts beyond equal-information controls."

Replace "evaluate" with the specific executed evidence level when writing the abstract. Do not imply the full public or confirmatory matrix ran merely because the repository exposes it.

## Claims to avoid

- First JEPA for biology, first action-conditioned cellular model, first adaptive loss, or first AI biomaterial optimizer.
- Molecular binding, traction-force identification, or release kinetics inferred from cell morphology alone.
- Independent corroboration from image and numeric streams when the numeric labels derive from those images.
- Proven robustness from bounded weights, gradient clipping, variance penalties, or a low-rank norm cap.
- Biological efficacy, material ranking, clinical benefit, or experiment-cost reduction without a separate relevant study.
- A literature-wide novelty guarantee from this targeted audit.
