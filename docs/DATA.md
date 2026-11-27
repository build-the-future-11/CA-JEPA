# Data specification and provenance

**26 November 2026 update:** this document retains historical protocol details.
The statements below about absent 256px training and equal-length-only batching
describe the original release, not the current implementation. Multiple retained
256px studies now exist; current batching supports padded irregular prefixes.
See [the current execution record](EVOLUTION_EXECUTION_20261126.md) for new
microscopy pretraining, biological admission contracts and ongoing experiments.
Historical physical-clock and biological-independence limitations still apply.

The implementation distinguishes simulated engineering fixtures, public scratch-assay development data, and the intended biomaterial study. Only the first two have executable loaders. No longitudinal HGF-TrAP biomaterial cohort is included.

## Public source and rights

Zaritsky A, Natan S, Kaplan D, Ben-Jacob E, Tsarfaty I (2015), *Live time-lapse dataset of in vitro wound healing experiments*, GigaScience 4:8, [doi:10.1186/s13742-015-0049-6](https://pmc.ncbi.nlm.nih.gov/articles/PMC4341232/). Images and processed cellular-region masks are obtained together from [GigaDB doi:10.5524/100118](https://gigadb.org/dataset/100118). The discovery API response, URLs, published byte lengths, received SHA-256 hashes, failures, and archives are retained in `data/public/source/`. No unrelated images and assay curves are paired.

The original Cell Image Library [CIL:43406](https://www.cellimagelibrary.org/images/43406) licenses that source image as [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Preserve attribution to Assaf Zaritsky and the original authors when redistributing derivatives. GigaDB file metadata does not include a per-file license or populated MD5. The article declares CC0 for associated data unless otherwise stated. Retain conservative source-image attribution; the software license does not relicense source files.

```bash
python scripts/fetch_public_data.py --workers 3
PYTHONPATH=src python scripts/prepare_public_data.py --image-size 64 --clock index --output data/public/processed_index
```

`--allow-partial` explicitly allows conversion when archives are absent or unusable and writes every failure to the audit. It must not be described as a complete dataset. Published byte lengths check transfer completeness; locally computed SHA-256 establishes reproducible identity, not independent proof that a source is scientifically correct. Retrieved file-level MD5 values are blank.

## Outcome, clocks, and exclusions

ROI label 1 denotes cellular foreground and 0 denotes wound/background, checked visually against paired microscopy. The development target is zero-pixel count divided by initial zero-pixel count across the entire fixed field. Small background islands remain as in the published mask. This is an image-derived measurement, not independent biochemical evidence. No additional segmentation model is trained.

Image intensity is divided by its integer dtype maximum (255 for observed uint8 images), then the full field is resized with bilinear interpolation. There is no movie-wise normalization, crop, or future-dependent fit. Both compact and full-capacity public development runs use 64 x 64 images. The full architecture also passed a separate forward/backward software check on two synthetic 256 x 256 groups. No 256-pixel training or comparative resolution study was performed.

Image numbering starts at 000 in inspected MDCK records and 001 in the inspected DA3 record. The first published image defines acquisition index zero. The executed public task uses index 12 to forecast indices 24 and 36, fixed before examining outcome performance. It makes no claim of matched elapsed-hour prediction across cell lines. Original numbering and metadata remain in `acquisition_audit.json`. There is no future interpolation.

A material metadata conflict prevents a defensible common physical clock: original [CIL MDCK metadata](https://www.cellimagelibrary.org/images/44501) specify 15.7-minute intervals and 0.879-micrometre pixels, while readable GigaDB MDCK parameter files specify 14.5 minutes and 1.24 micrometres. These latter values match DA3. No one-to-one mapping or authoritative reconciliation has been established. Both records are preserved and neither is silently corrected. Normalized pixel area does not require physical pixel scale. `--clock metadata` is available only for explicitly labeled archive-clock diagnostics, not the canonical benchmark. The model and loader support true timestamps when trusted.

Some archive members are malformed or truncated despite matching the published archive byte length. Conversion masks undecodable images and labels separately, retaining member indices and errors. A valid numerical label may remain usable when its image is corrupted. Missing late masks are never assigned zero wound area. For index evaluation, unusable timing metadata is retained as unknown; it does not alter frame indices. Movies with unreadable initial ROI or otherwise unusable image/mask records are excluded with a reason. Physical-time evaluation would additionally exclude unresolved timing. Outcome-related missingness limits the scored population; report eligible counts and missingness by horizon.

There are 31 named movies and six cell-line/treatment conditions. Three name prefixes (`DKWH7`, `SN29`, `SN77`) are acquisition-name proxies, not verified donor or preparation identifiers. Condition and prefix holdouts are development analyses. Frames do not increase independent experiment counts, and development forecasting does not validate biomaterial response or clinical healing.

## Array schema and causal inputs

A `Trajectory` retains group/specimen/field identifiers, condition, times in an explicit unit (verified physical timestamps or acquisition indices), images `[T,C,H,W]`, nonnegative target `[T]`, observation masks, metadata, optional counts, and source. NPZ+JSON avoids pickle and verifies SHA-256 by default. `make_batch` separates prefix tensors from future targets. Numerical features are last observed target, current measurement flag, age since that measurement, and current image availability. Forward fill uses actual earlier observations only. Metadata has three binary features: MDCK, HGF, PHA; arbitrary specimen IDs are excluded.

Outputs include singular `target`, `target_mask`, absolute `future_times`, explicit `cutoff`, training-only `future_images`, and their masks. Public counts are unavailable, so their masks are false and that dataset cannot evaluate the full morphology auxiliary. Batches require matching prefix lengths; index evaluation retains complete acquisition slots, including masks for missing images.

## Engineering fixtures and evaluation

`make_synthetic` generates independently parameterized moving wound boundaries, exact simulated geometry, and simulated counts. All records carry `synthetic-engineering-fixture-v1`. It tests gradients, fitting, leakage boundaries, masks, adaptation, and reporting. It is not experimental cell data or HGF-TrAP evidence. Train/test instances share the simulator family.

Scoring averages forecasts within fields, fields within specimens, and specimens within groups. Failures are counted separately. Paired bootstrap uses matched group errors, not frames or seeds. Calibration uses maximum residual per registered group; empty-label groups receive zero score and are reported. Nominal 90% finite split-conformal radius needs at least nine calibration groups; smaller sets return infinity. Condition shift may violate exchangeability even with a finite radius.

## Verified acquisition outcome

All 31 archives were downloaded, totaling 3,178,487,274 bytes and matching published file lengths. All 31 movies were admitted to acquisition-index development. The conversion contains 3,261 decodable images over 3,274 acquisition slots and 2,206 valid ROI labels. It records 13 undecodable images, nine undecodable ROI members, and one unusable timing file. The fixed index-24 and index-36 endpoints have 28 and 19 eligible movie labels, respectively. These are available-label populations, not complete-case evidence for all 31 outcomes.

Two early SHA-256 receipts differed during overlapping transfers. Before model evaluation, both archives were fetched independently into isolated destinations. Their complete bytes matched the stable source archives and final manifest; gzip CRC checks passed. No canonical processed arrays or manifest were rewritten. The earlier receipts and full resolution are preserved in `data/public/source/source_integrity_resolution.json`. The exact transient mechanism is not established. The downloader now locks each destination and uses process-specific temporary files; a concurrent same-destination regression test verifies atomic behavior.

## Completed experiments using these data

The original public main matrix completed 85 computational runs (17 methods, five seeds) on one group partition. The condition/prefix study completed 90 runs (nine holdouts, two methods, five seeds), with all checkpoint, source, protocol, and data hashes verified. These studies reuse the same 31 movies and do not constitute 175 independent biological experiments. Exact main-suite ensemble outputs and five-seed public adaptation outputs are also retained.

Five original public `shuffled_descriptor` runs are invalid for the intended ablation because shuffling also changed the model-initialization random stream; the same defect affects five engineering runs. Their receipts remain intact. All ten corrected replacements across the datasets completed, with separate five-seed summaries. Consolidated comparisons replace only the defective arm. See `docs/ABLATION_INVALIDATION.md`.

The observed shift results do not establish a broad CA-JEPA benefit: the constant-rate baseline has substantially lower primary error, and performance against fixed JEPA changes with the holdout axis. Late reference-label missingness and the empty DA3 + HGF secondary horizon remain visible in `results/public_shifts/horizon_analysis.json`. The public corpus supplies no compatible count/event labels, so the three-auxiliary biomaterial method and zero-cell discrimination remain unevaluated here.

Full-capacity training, 128/256/512-pixel comparative efficacy, reconciliation of physical acquisition times, independently verified preparation-level generalization, a prospective paired biomaterial cohort, and a blinded segmentation/endpoint audit remain absent. The completed software checks and compact public experiments do not replace them.

The 26 November provenance recheck retains the original data note's description
of 31 experiments and 4–6 independent replicates per condition, with movie names
listed in Table 2. The current forecasting manifest does not separately resolve
preparation/day/plate/well relationships; this operational limitation should not
be described as the source lacking any replication statement. The outcomes
remain repeatedly examined development data. See
`data_registry/gigadb_rights_recheck_20261126.json`.
