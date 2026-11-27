# arXiv submission notes

## Metadata

- Title: Auditing Image and Shape Information in Small-Cohort Wound Forecasting
- Author: Ryan Gomez
- Suggested primary category: cs.CV
- Suggested cross-list: cs.LG
- Optional cross-list for author review: q-bio.QM
- Comments: 13 pages, 8 tables, 1 figure. Exploratory development study with retained negative transfer results.
- License: author selection required in the arXiv submission form.

## Abstract

Microscopy records spatial structure that an area trajectory discards, but extra information and model capacity need not improve forecasting in small cohorts. We audit two endpoints in public scratch-assay data: normalized future wound area and future 8-by-8 wound-gap occupancy. For area, three repaired image families fail to beat their matched numerical controls in acquisition-grouped evaluation; a favorable filename-series sensitivity is weakened because replacing images with training-mean descriptors improves further. For shape, a nested acquisition-held-out anatomy kernel improves MAE from 0.115506 to 0.087489 on 28 GigaDB movies, but its frozen transfer to 15 HUVEC series is negative (0.094036 versus 0.075718 numerical). We preserve that failure, then declare a parameter-free causal fallback that retains the last observed wound support and projects its occupancy with a nonincreasing area ratio. The fallback reaches MAE 0.052551 on GigaDB and 0.050643 on HUVEC, but a subsequent no-retuning check on six SKOV-3 units is negative (0.082480 versus 0.068849 numerical). Thus spatial shape is predictive in some development settings, while learned and deterministic transfer remain domain-dependent. We retain failed attempts, bind forecast-level artifacts, and provide reproducible source and result packages. These are exploratory results on reused outcomes, not independent biological validation, a calibrated clinical predictor, or evidence for universal image utility.

## Upload contents and checks

Upload the `.tar.gz` source archive, not the locally compiled PDF, because TeX source is available. The archive has `main.tex` at its root, uses only relative paths, includes every generated table and the single PNG figure, and excludes logs, auxiliary files, local paths, code, data, and correspondence. The local PDF has embedded outline fonts and no JavaScript. No arXiv upload or submission has been performed.
