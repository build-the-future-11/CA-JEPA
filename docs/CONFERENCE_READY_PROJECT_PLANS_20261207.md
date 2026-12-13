# CA-JEPA conference-readiness program

**Plan date:** 7 December 2026

**Scope:** every active research workstream in the Stanford-Ben / CA-JEPA repository
**Outcome promised by this plan:** if every applicable gate is completed, the project will have an auditable, submission-ready conference package. This does not promise a positive result, scientific confirmation, acceptance, data access, GPU allocation, or author approval.

## 1. Current truth and planning boundary

The current evidence is technically strong but scientifically mixed or negative.

| Workstream | Current evidence | Planning decision |
|---|---|---|
| Core image utility | Numerical residual remains strongest or statistically indistinguishable in the most defensible matched studies | Keep numerical as default; run one properly powered image-utility study |
| Fourier composition | Frozen Fourier comparison was negative | Treat as a falsifiable mechanism study, not a rescue claim |
| Bounded evolution and QPI pretraining | Bounded image mean seed MAE 0.047442 versus numerical 0.047781; interval crosses zero | Test transfer utility with independent pretraining seeds and new parents |
| Future-shape geometry | Strong on GigaDB/HUVEC, negative on no-retuning SKOV-3 | Preserve the frozen candidate and seek true external confirmation |
| Raw-image automation | Combined arm Dice 0.5549 versus control 0.6374; 7/12 fits selected final epoch | Resolve convergence and failure mechanisms before any promotion |
| Official video models | SimVP and PredFormer pass synthetic qualification; 0/36 scientific fits | Run the fixed official-model matrix after GPU/storage admission |
| Protected confirmation | Evaluator and fail-closed schemas exist; no untouched cohort or custodian | Make this the only route to a confirmatory claim |
| Engineering/release | 323 local tests pass; current raw-automation revision is uncommitted and lacks hosted CI | Freeze, review, independently replay, tag, and package |

Negative or inconclusive outcomes remain valid conference outcomes when the hypothesis, analysis, failure policy, and data boundary were fixed in advance. No project may be retuned on SKOV-3, BBBC019, GigaDB test movies, or another already inspected target and then relabeled confirmatory.

## 2. Portfolio structure

The program consists of these projects:

1. P0 — Evidence, engineering, and reproducibility foundation.
2. P1 — Core causal image-utility CA-JEPA.
3. P2 — Spectral/Fourier morphology mechanism.
4. P3 — Bounded temporal residuals and microscopy pretraining.
5. P4 — Parameter-free future-shape geometry.
6. P5 — Raw-image segmentation and end-to-end automation.
7. P6 — Full-width SimVP and PredFormer benchmark.
8. P7 — Independent prospective confirmation.
9. P8 — Integrated paper, artifact, and conference release.

Dependency order:

    P0 ─┬─> P1 ─┐
        ├─> P2 ─┤
        ├─> P3 ─┤
        ├─> P4 ─┼─> P7 ─> P8
        ├─> P5 ─┤
        └─> P6 ─┘

P1–P6 are development studies. Only P7 can generate a new confirmatory claim. P8 may still submit a rigorous development/negative-results paper if P7 is unavailable, but its title, abstract, and claims must say so.

## 3. Requirements shared by every research project

Every project must produce all applicable items below before it is called complete.

### 3.1 Protocol and data

- A unique study ID, immutable output directory, protocol JSON, source revision, environment lock, and SHA-256 manifest.
- A one-sentence primary question, one primary contrast, one primary endpoint, a practical margin, and an explicit falsifier.
- A causal-input audit proving that no future frame, mask, outcome, post-outcome metadata, or target-derived normalization reaches training or inference.
- A canonical manifest containing dataset, laboratory, experiment, biological parent, plate, well/wound, field, acquisition, frame, clock, treatment, role, license, and content digest.
- Splits at the highest verified biological-parent level. Unknown parentage is reported as unknown and cannot be converted into independence by folder names.
- Near-duplicate screening using exact hashes plus perceptual screening, followed by manual adjudication of candidate matches.
- Every screened, excluded, missing, corrupted, rejected, and failed unit retained in the denominator or a prespecified flow diagram.

### 3.2 Model and optimization

- Exact architecture, parameter count, input contract, preprocessing, initialization, optimizer, learning-rate schedule, precision, batch size, epoch/update budget, stopping rule, checkpoint rule, and random seeds recorded before the first target evaluation.
- Separate random streams for split construction, initialization, augmentation, minibatch order, and statistical resampling.
- At least five optimization seeds for a newly claimed learned mechanism unless a prospective power calculation justifies another number. Seeds measure optimization variability, not biological sample size.
- Source-only hyperparameter selection. The target or confirmation cohort is evaluated once after freezing.
- Equal causal information for paired image and numerical arms. Unequal parameters or compute are measured and disclosed rather than described as matched.
- NaN/Inf guards, nonzero-gradient checks, checkpoint reload parity, prediction replay, and deterministic CPU evaluation.
- All declared attempts count. Failed runs are not silently replaced; a retried infrastructure failure receives a new attempt ID linked to the original.

### 3.3 Evaluation and statistics

- Primary analysis at biological-parent level. Multiple frames, fields, crops, horizons, annotations, and seeds are not independent replicates.
- Report absolute performance for candidate and comparator, paired differences, effect interval, failure/completeness rate, and the prespecified decision.
- Use nested group cross-validation only for development. Confirmation uses a locked model and one-shot external evaluation.
- Use a cluster bootstrap or randomization procedure over biological parents. Image-level intervals are descriptive only.
- One primary hypothesis. Secondary endpoints use a declared hierarchy or multiplicity control and cannot rescue a failed primary endpoint.
- Report calibration, interval coverage/width where probabilistic outputs exist, risk–coverage for abstaining systems, worst-parent and worst-domain performance, and paired harm beyond the practical margin.
- Stress tests cover illumination, gamma, blur, resolution, crop/pad, rotation/reflection, time perturbation, missing frames, malformed inputs, and domain shift. Synthetic copies do not increase sample size.
- Runtime is measured after warm-up on a named device. Report peak VRAM/RAM, checkpoint bytes, training and inference time, energy if available, and actual cost. Component acceleration is never presented as pipeline acceleration.

### 3.4 Independent verification and release

- Clean-environment installation, full tests, lint, coverage, schema validation, artifact audit, and manuscript build.
- Replay on a second host from the packaged artifact. At least one learned arm is independently refit; exact equality is required only where the protocol promises it.
- A claim-to-evidence table connecting every abstract/result claim to a receipt, table, or figure.
- Model card, data statement, limitations, intended-use and non-use statement, failure policy, and licensing/redistribution review.
- Human author review, declaration completion, target-venue rule check, and explicit approval before submission.

## 4. Compute and storage plan

### 4.1 Verified current state

- The last repository-recorded Daytona sandbox admitted 4 CPU cores, 8 GB RAM, 10 GB disk, and no GPU. That historical account observation does not establish current GPU quota.
- Daytona now documents ephemeral GPU sandboxes with H100, H200, B200, B300, RTX Pro 6000, RTX 4090, RTX 5090, L40S, and MI355X options. Availability and account quota must be checked at execution time.
- Kaggle documents versioned notebooks, a free P100 option, possible T4 x2 environments, 12-hour GPU sessions, and 20 GB of autosaved working storage. The actual accelerator and weekly quota must be read from the account at run time.
- No Daytona or Kaggle CLI is currently installed in this workspace. No GPU reservation, paid budget, Kaggle quota, or credential is claimed.

### 4.2 Resource assignment

| Resource | Canonical use | Prohibited use |
|---|---|---|
| Local Apple MPS | Unit tests, smoke fits, debugging, compact-model profiling, inference replay | Canonical runtime comparisons or claims of CUDA reproducibility |
| Local CPU | Hashing, manifests, deterministic evaluation, closed-form baselines, statistics, paper builds | Full-width training |
| Daytona CPU | Clean installation, packaging, deterministic replay, independent CPU audit | Calling it independent scientific replication when operated by the same team |
| Daytona on-demand H100, one GPU per fit | Canonical P1/P3/P5 learned-model final refits and all P6 timing/reference fits | Starting before quota, image, storage, and cost are recorded |
| Daytona spot H100, fallback H200 then RTX Pro 6000/L40S | Restartable development folds and seed sweeps with persistent receipts | One-shot confirmation or irreplaceable final timing |
| Kaggle P100, or one T4 when T4 x2 is allocated | Public-data compact fits, clean-package replay, one independent refit per selected compact model | Restricted/DTA data, jobs that cannot checkpoint within a 12-hour session, or cross-device timing comparisons |
| Independent custodian host | P7 prediction custody and one-shot outcome evaluation | Model development or post-outcome tuning |

H100 is the primary Daytona target because the existing PyTorch/CUDA stack and both official architectures can be qualified on one mature CUDA device without distributed-training complexity. H200 is the first same-architecture fallback. RTX Pro 6000 or L40S is admitted only after the same batch-size and precision qualification. B200/B300/RTX 50-series devices are not canonical until the pinned framework passes compatibility and numerical-parity tests.

Use a persistent Daytona volume of at least 250 GiB for public datasets, environments, logs, and checkpoints. GPU sandbox filesystems are ephemeral; every epoch receipt and selected checkpoint must be written to the mounted volume before the next epoch begins. Mirror completed artifacts back to PRO-BLADE with SHA-256 verification.

### 4.3 GPU admission protocol

Before any GPU experiment:

1. Record account, region, capacity response, GPU model, driver, CUDA, cuDNN, PyTorch, Python, CPU, RAM, disk, and volume mount.
2. Run the full unit suite and a deterministic CPU replay.
3. Run one forward/backward optimizer step at intended shape, precision, and batch size.
4. Measure parameters, peak allocated/reserved VRAM, wall time, checkpoint size, and gradient finiteness.
5. Run a two-epoch smoke fit and reload it in a fresh process.
6. Estimate total GPU-hours from the measured median epoch time: declared fits × epochs × measured time × 1.25 contingency. Do not invent a budget before this measurement.
7. Obtain explicit budget approval if the estimate exceeds free/previously authorized capacity.

Canonical training uses BF16 autocast with FP32 loss/statistics on H100/H200 only after parity against a short FP32 reference. Otherwise use FP32. Never mix precision inside a primary contrast. Runtime tables are stratified by device; scientific predictions may be pooled only after replay parity passes.

Kaggle jobs are split so each version finishes in at most nine planned hours, leaving three hours for setup and variance. Only public, redistributable data enter Kaggle. Each notebook writes protocol, environment, logs, predictions, and hashes to versioned output; model selection is never performed from the public target results.

### 4.4 Declared learned-fit inventory

| Project | Declared slots | Notes |
|---|---:|---|
| P1 core CA-JEPA | 125 | Five arms × five folds × five seeds |
| P2 Fourier | 150 | Six arms × five folds × five seeds; up to 50 P1 baseline slots may be hash-identical reuse |
| P3 pretraining/transfer | 5 pretraining + 200 forecast | Five independent pretraining seeds; exact two-stage transfer matrix |
| P5 automation | 95 mandatory, 25 optional | 20 convergence/factor fits + 75 architecture fits; optional DeepLab scratch controls |
| P6 official models | 36 | Two models × six folds × three seeds |
| **Maximum mandatory project slots** | **611** | Counts optimization runs, not independent biological samples |
| **With optional P5 scratch controls** | **636** | Actual jobs may be lower only through receipt-proven identical reuse |

P4 is parameter-free and has no learned fit count. P7 runs frozen inference once. The fit inventory is a ceiling for planning, not authorization to spend: GPU-hour and cost approval follow the measured admission pilots.

## 5. P0 — Evidence, engineering, and reproducibility foundation

### Objective

Create one immutable foundation on which every later project can run without changing historical evidence.

### Work

1. Commit the current raw-automation revision on its existing branch; do not mix unrelated historical artifacts.
2. Regenerate the research package from the committed tree and bind it to commit, diff, environment, datasets, and outputs.
3. Push the branch, open a draft PR, run hosted CI, and require tests, 80% combined statement/branch coverage, Ruff, whitespace, schema, package-restore, and manuscript-build checks.
4. Extend the experiment registry through 7 December 2026; never overwrite earlier study identities.
5. Add a study launcher that creates immutable directories, writes protocol first, traps interruption, records resource telemetry, and refuses output overwrite.
6. Add a run ledger with statuses declared, admitted, running, completed, failed-scientific, failed-infrastructure, interrupted, audited, and excluded-with-reason.
7. Add data cards and license/redistribution decisions for GigaDB, HUVEC/SKOV-3, BBBC019, QPI, WHAD, controlled Zenodo, and porcine sources.
8. Build a minimal public artifact excluding restricted archives, credentials, correspondence, unlicensed third-party source, and live confirmation outcomes.

### Exit gate

P0 passes only when a clean host can restore the package, run all tests, replay all frozen predictions, rebuild the paper, and produce matching artifact hashes. Hosted CI must pass at the exact commit. This is engineering readiness, not efficacy.

## 6. P1 — Core causal image-utility CA-JEPA

### Primary question and falsifier

Does a causal image branch improve future wound-area prediction beyond an equal-information numerical anchor on independent biological parents? The image-utility hypothesis is falsified for this architecture if the prespecified parent-level advantage does not exceed the practical margin, if image removal/shuffling does not harm performance, or if the effect fails cross-laboratory transfer.

### Frozen candidate architecture

- Image encoder: 7×7 stride-4 stem; residual stages 32, 64, 128, 256 channels; two 3×3 GroupNorm–GELU residual blocks per stage; global pooling; 128-dimensional latent.
- Numerical stream: four causal numerical features into a 64-unit GRU.
- Metadata stream: three declared issue-time indicators (MDCK cell line, HGF/SF treatment, and PHA treatment) through a 64-unit two-layer MLP. No outcome-derived or post-issue variable enters.
- Temporal image stream: 128-unit GRU plus absolute adjacent-frame-difference encoder. Difference is divided by observed interval, projected through a zero-initialized 128×128 layer, and gated to at most 0.5.
- Dynamics: residual latent evolution with 256 hidden units and maximum six-unit integration steps.
- Anchor: a learned image-independent numerical anchor with image-availability and image-context paths removed.
- Image correction: residual bound 0.25 multiplied by gate maximum 0.5, so each member can alter the median by at most 0.125 normalized area.
- Output: hurdle probability plus location/scale distribution; sigma floor 0.01. Missing images return the numerical member; missing all causal inputs is an explicit failure.
- EMA target encoder, auxiliary JEPA loss, LoRA rank 4 reserved for separately declared prefix adaptation, never silently activated.

### Comparators and ablations

1. Constant-rate and nonincreasing-rate deterministic baselines.
2. Nested ridge/RBF numerical baselines.
3. Separately fitted residual numerical CA-JEPA.
4. Static-image bounded model.
5. Temporal bounded model, the primary learned candidate.
6. CNN-GRU and ConvLSTM matched-input baselines.
7. Image-shuffled, mean-image, blurred-image, missing-image, repeated-first-frame, and time-permuted interventions without refitting.

### Experiment

- Development: five outer biological-parent folds; three inner folds; five seeds 11, 23, 37, 51, 71.
- Fixed cap: 120 epochs, four update blocks per epoch, batch 4, AdamW, learning rate 2e-4, controller learning rate 5e-4, weight decay recorded from the frozen config, gradient clip 1.0, patience 25, selection eligible after epoch 12.
- Primary development selection: mean parent-balanced inner-fold MAE. NLL is secondary and cannot choose the model.
- Final development matrix: numerical, static, temporal, CNN-GRU, ConvLSTM × five folds × five seeds = 125 fits. Deterministic baselines are fit within folds.
- Confirmation candidate: one source-selected architecture, one fixed ensemble rule, no target tuning.

### Analysis

- Primary: parent-balanced absolute wound-area error, candidate minus separately fitted numerical anchor.
- Secondary: NLL, CRPS, 90% coverage and width, horizon-specific MAE, failure rate, paired harm, image-intervention sensitivity, calibration, and worst-laboratory contrast.
- Practical margin: fixed from an independent pilot and domain relevance before confirmation; the historical 0.01 value is not automatically inherited.

### Compute

Use one Daytona H100 per fit; two concurrent sandboxes maximum until I/O and cost are measured. Use Kaggle P100 for one numerical and one temporal clean refit on public data. Local MPS is smoke-only.

### Exit gate

All 125 declared development fits resolve, convergence diagnostics pass, the model is frozen without target retuning, and an independent-host refit reproduces the qualitative decision. A negative decision is publishable and keeps numerical as default.

## 7. P2 — Spectral/Fourier morphology mechanism

### Primary question and falsifier

Does phase-preserving multiband morphology provide information beyond the same raw-image encoder? The mechanism is falsified if learned Fourier composition fails to beat raw-image CA-JEPA and the parameter-matched composition control, or if learned bands collapse without consistent intervention sensitivity.

### Architecture

- Reflect-pad eight pixels and apply orthonormal 2-D real FFT at full 256×256 resolution.
- Three smooth radial bands with initial cutoffs 0.06 and 0.18 cycles/pixel and temperature 0.015. Masks are nonnegative, sum to one, and preserve phase through inverse FFT.
- Shared band encoder: 1→8 3×3 convolution, GELU, 2× average pool, 8→16 3×3 convolution, GELU, global pool, 16→32 linear representation.
- Append band mean, mean absolute value, and RMS through a 3→32 projection.
- Learned attention over channel/band tokens and bounded gains 1 + 0.5 tanh(logit).
- Recompose the image, pass it through the P1 backbone, and add a zero-initialized 32→128 feature projection.
- Learned-cutoff arm parameterizes positive ordered intervals with softplus. Fixed-cutoff arm freezes them.

### Arms

1. Numerical residual.
2. Raw-image residual CA-JEPA.
3. Three identical raw shares, the parameter-matched composition control.
4. Fixed Fourier bands.
5. Learned Fourier bands, the primary candidate.
6. Fixed spatial Gaussian/Laplacian filter-bank control with the same token encoder and parameter budget.

### Experiment and analysis

- Five biological-parent folds × five seeds × six arms = 150 declared fits.
- Reuse P1 optimizer/update budget and identical random streams for paired image arms.
- One primary contrast: learned Fourier minus raw image. Fixed Fourier, composition, and spatial-filter contrasts are hierarchical secondary tests.
- Report band cutoffs, gains, attention entropy, projection norm, phase-preserving reconstruction error, blur sensitivity, frequency occlusion, and physical-scale sensitivity.
- If pixel size is unavailable, frequencies remain cycles/pixel and no biological wavelength claim is allowed.
- Stop escalation if the primary contrast is negative or if feature dependence does not reproduce across folds.

### Compute and exit

Daytona H100 for canonical fits; Kaggle P100 for a fixed-band replay. P2 is ready when all 150 slots and interventions resolve, the learned mechanism is interpretable without post-hoc cherry-picking, and the negative historical result remains visible.

## 8. P3 — Bounded temporal residuals and microscopy pretraining

### Primary question and falsifier

Can source-separated microscopy representation learning improve P1 without weakening the numerical fallback? Pretraining is unsupported if frozen and fine-tuned models fail to beat scratch under matched forecast seeds, or if gains depend on one pretraining initialization.

### Representation model

- Use the exact P1 image encoder so transfer does not require an adapter.
- Input: robust-normalized 256×256 QPI image.
- Masking: 40% of nonoverlapping 16×16 blocks, sampled independently per image and epoch.
- Decoder: 128→256 GELU→256 linear head reshaped to a 16×16 thumbnail; reconstruction loss is masked-pixel MSE. No source test images enter training.
- Pretraining seeds: 101, 211, 307, 401, 503.
- Cap: 100 epochs, batch 32, AdamW 3e-4, cosine decay, 10-epoch warm-up, weight decay 0.05, gradient clip 1.0. Select by acquisition-balanced validation MSE.

### Transfer matrix

- Initializations: scratch, frozen pretrained, full fine-tune, and last-two-stage fine-tune.
- First frozen outer fold: three pretrained policies × five pretraining seeds × five forecast seeds = 75 fits, plus five scratch forecast seeds = 80 fits.
- Choose one pretrained policy using only first-fold source validation.
- Remaining four folds: selected policy × five pretraining seeds × five forecast seeds, plus five scratch forecast seeds = 30 fits per fold and 120 fits total.
- Final forecast matrix: 200 declared fits. The five pretraining runs are separately declared. A scratch P1 checkpoint may be reused only when fold, source, schedule, initialization, and source hash are identical; otherwise it is a new declared fit.
- Required controls: training-set mean reconstruction, visible-pixel mean, random frozen encoder, shuffled pretraining images, and matched-update scratch training.
- Measure representation similarity, linear-probe segmentation Dice, forecast MAE, gate use, and image-removal sensitivity.

### Compute and exit

Pretraining uses Daytona H100 spot capacity with per-epoch persistent receipts; final selected refits use on-demand H100. One pretraining seed and frozen transfer run are repeated on Kaggle P100. Exit requires all five pretraining and 200 forecast slots to resolve, variability across pretraining seeds, matched optimization, and proof that the numerical fallback remains pixel- and missingness-invariant.

## 9. P4 — Parameter-free future-shape geometry

### Primary question and falsifier

Can a causal mass-conserving geometric front outperform scalar numerical forecasting for future 8×8 wound occupancy on new parents? The frozen geometry claim is falsified if the paired parent-level upper interval does not clear its practical margin or if it fails completeness.

### Candidate

- Inputs: two causal binary wound masks, their measured areas, ordered observation times, and requested future time.
- Front: partial distance-ordered erosion that exactly preserves the projected mass; equal-distance ties receive equal fractional mass.
- Damping grid for development only: 0.50, 0.80, 0.95, 1.00.
- Geometry mixture grid: 0.00, 0.50, 1.00 between uniform and distance-guided selection.
- Downsample the final mass-preserving mask to an 8×8 soft occupancy target.
- The existing frozen exponential-shape fallback remains a separate candidate and may not be retuned after its negative SKOV-3 result.

### Comparators

Persistence, linear erosion, exponential fallback, late-linear fallback as secondary, KPP occupancy surrogate, numerical ridge/RBF, frozen historical numerical model, uniform-mass control, shifted-shape control, and oracle-reference-mask diagnostics clearly labeled nondeployable.

### Experiment

- Source development uses five parent/group folds with all configuration selection inside each fold.
- No GPU is required. Run on local CPU and independently on Daytona CPU; require numerical equality of predictions.
- Primary endpoint: biological-parent-balanced mean absolute error across 64 occupancy cells.
- Secondary: mass error, centered spatial error, IoU at 0.5, Hausdorff-like boundary distance if physical scale is verified, failure/completeness, and worst-parent harm.
- Prospective confirmation uses the already frozen candidate and one numerical comparator. For the existing future-shape protocol, retain the prespecified 67 complete parents / 79 recruited at 15% attrition unless an independent statistician formally amends the protocol before outcome access.

### Exit gate

Exact cross-host replay, fixed source selection, untouched parent-level evaluation, and one-shot classification as supported, negative, inconclusive, or failed-completeness.

## 10. P5 — Raw-image segmentation and end-to-end automation

### Primary question and falsifier

Can raw prefix images yield reliable future-shape forecasts without reference masks or target-derived tuning? The automation hypothesis fails if the complete raw-to-forecast system does not beat the frozen numerical fallback under all-case scoring, or if abstention/completeness violates the frozen operational threshold.

### Stage A: convergence and factor diagnosis

- Preserve the current CompactUNet: two-level U-Net, base width 8, widths 8/16/32, GroupNorm–SiLU double convolutions, bilinear decoder, 29,777 parameters.
- Run the same four arms: control, robust-only, area-only, robust+area.
- Five seeds 11, 23, 37, 51, 71. Train each trajectory to 72 epochs and evaluate frozen checkpoints at epochs 12, 24, 48, and 72. This yields 20 fits, not 80 selectively restarted fits.
- AdamW 2e-3, weight decay 1e-4, batch 24, gradient clip 1.0, acquisition-balanced loss and validation.
- Augmentation is explicitly parameterized: planar illumination amplitude up to 20%, gamma 0.8–1.25, Gaussian blur sigma 0–1, and shared resolution factor 0.5–1.0. Geometric D4 augmentation remains common.
- Area loss weights 0, 0.1, 0.25, and 1.0 are studied only in nested source folds. The existing weight-1 result remains retained.
- Select epoch and factors using source acquisition validation only. SKOV-3 and BBBC019 remain locked transfer evaluations.

### Stage B: architecture benchmark

1. CompactUNet-8, the operational low-cost model.
2. U-Net-GN16: four encoder stages 16/32/64/128, 256 bottleneck, two 3×3 GroupNorm–SiLU convolutions per stage, bilinear decoding, skip concatenation, 1×1 logit head.
3. DeepLabV3+-R18: ImageNet ResNet-18 encoder, output stride 16, ASPP rates 6/12/18, 48-channel low-level projection, 256-channel decoder, single-channel input initialized from mean RGB stem weights.

Measure exact parameters rather than estimating them. Five acquisition folds × five seeds × three architectures = 75 fits using the Stage-A schedule. Pretraining is a declared factor; DeepLab also runs one scratch control per fold/seed if budget admission passes.

### Stage C: calibration, QC, and automation

- Loss: BCE plus soft Dice; selected area term is secondary and source-selected.
- Calibration: source-only temperature scaling of logits plus ensemble variance from five seeds and D4 disagreement.
- QC: freeze uncertainty band, component count, D4 disagreement, and minimum-gap suppression from calibration acquisitions.
- Produce risk–coverage curves and choose one operational point before external evaluation.
- End-to-end pipeline: robust normalization → segmenter → D4/seed ensemble → threshold/QC → measured areas and masks → P4 front and numerical/hybrid alternatives → 8×8 occupancy.
- Explicitly score three operational policies: fail closed; numerical fallback after segmentation rejection; and always-issue numerical. The primary policy is frozen before confirmation.

### Evaluation

- Segmentation endpoints: parent/acquisition-balanced Dice, IoU, area MAE/bias, closed-gap specificity, calibration error, and annotation sensitivity.
- Forecasting primary: all-case parent-balanced 8×8 occupancy MAE. Rejections are failures unless the frozen fallback issues a valid prediction.
- External stress: BBBC019 subsets, SKOV-3, illumination, resolution, crop/pad, gamma, rotation, malformed channels, constant images, and alternate annotations.
- Report conditional scores only beside completeness and all-case bounds.

### Compute and exit

Compact fits run on Daytona H100 or Kaggle P100; U-Net-GN16 and DeepLab use Daytona H100. One CompactUNet and one U-Net-GN16 refit occur on Kaggle. Exit requires resolved convergence, frozen QC, all 95 declared learned fits plus scratch controls if admitted, external transfer without retuning, and end-to-end independent replay.

## 11. P6 — Full-width SimVP and PredFormer benchmark

### Primary question and falsifier

Do full published video-model architectures improve wound-shape prediction enough to justify their compute over compact and deterministic methods? They are unsupported if they do not beat the frozen compact/numerical comparator on parent-level source folds and locked transfer, or if failure and resource cost dominate.

### Exact models

- SimVP from pinned OpenSTL revision eecf8a3: gSTA, hid_S 64, hid_T 512, N_S 4, N_T 8, MLP ratio 8. Current qualification measures 38,292,868 parameters.
- PredFormer from pinned revision a1493c4: Quadruplet TSST, dimension 256, 8 heads, head dimension 32, depth 1, Ndepth 6, patch 8, scale dimension 4. Current qualification measures 25,396,224 parameters.
- Preserve the official widths/depths. Do not call a reduced model an official comparison.

### Wound-task adapter

- Two observed frames; four channels per frame: 64×64 soft occupancy, broadcast area fraction, relative observation time, and requested relative horizon.
- Predict the last output slot occupancy, differentiably average to 8×8, and train on unclipped MSE. Clip only reported predictions.
- No fabricated intermediate frames or future auxiliary labels.
- Comparators use identical two-prefix information and output target.

### Fixed matrix

- Six folds: five source acquisition folds plus one all-source locked transfer fold.
- Seeds 11, 23, 37.
- Two models × six folds × three seeds = 36 final fits.
- 120 epochs, batch 16, AdamW 1e-3, weight decay 1e-4, equal-domain/acquisition weighting, no target hyperparameter search.
- Save protocol, epoch log, best source-validation checkpoint, last checkpoint, optimizer state, predictions, and reload receipt. Retain every failure.
- Add matched reports for P4 front, P5 selected compact model, CNN/ConvLSTM, and numerical baseline; do not retrain those on transfer outcomes.

### Daytona execution

1. Qualify both models on one on-demand H100 at batch 16 and FP32; test BF16 parity.
2. Run one seed/fold pilot for each model and measure epoch time, VRAM, checkpoint size, and loss trajectory.
3. Freeze the resulting compute budget without changing the 120-epoch scientific contract.
4. Run restartable source folds on spot H100 with persistent volume; run the all-source transfer fits and final runtime reference on on-demand H100.
5. Use at most two concurrent GPUs. Each fit remains single-GPU; DDP adds no scientific value at this scale.
6. If H100 is unavailable, requalify H200, then RTX Pro 6000/L40S. Do not mix device types in a runtime comparison.

Kaggle is limited to forward/backward and checkpoint-reload portability because the 12-hour and 20 GB constraints may not admit a full official fit. No Kaggle result substitutes for the Daytona 36-fit matrix.

### Exit gate

All 36 slots resolve, convergence/resource tables are complete, source and transfer rankings are reported without retuning, license constraints are resolved, and at least one selected checkpoint replays on a second CUDA host.

## 12. P7 — Independent prospective confirmation

### Roles

- Model team: supplies frozen source, model/checkpoint, manifest without outcomes, and issued predictions.
- Data owner: supplies eligibility and authoritative biological-parent mapping.
- Independent custodian: holds outcomes, append-only registry, outcome digest, and signing key.
- Independent statistician/reviewer: validates power, margin, analysis, and final receipt before outcome access.
- Author: approves declarations, interpretation, and submission.

No person may serve as model tuner and sole outcome custodian.

### Cohort admission

- Untouched laboratory/experiment with raw prefixes, future reference masks, physical time, scale, treatment, plate, well/wound, field, and biological-parent IDs.
- No parent, acquisition, frame, or near-duplicate overlap with development.
- Rights, DTA/ethics, computational-use and redistribution terms signed or documented.
- Prefix and future masks independently annotated, with a blinded adjudication policy and original annotations retained.
- Independent pilot parents are separate from confirmation parents.

### Power and freeze

1. Use the independent pilot to estimate paired parent-level variance, rejection/failure probability, and practical harm.
2. Simulate the exact primary rule with attrition and fallback behavior.
3. Target at least 90% power at one-sided alpha 0.05 for the prespecified practical margin.
4. Freeze recruitment target, exclusions, model, comparator, endpoint, QC, fallback, missingness, multiplicity, and code before confirmation outcomes are available.
5. The existing 67/79 target applies only to the already frozen future-shape protocol. Recompute sample size for the changed fully automatic pipeline.

### One-shot analysis

- Primary endpoint: parent-balanced all-case 8×8 occupancy MAE difference for one candidate versus one comparator.
- Success requires the prespecified confidence bound to clear the practical margin and complete prediction issuance. Conditional accepted-case performance cannot establish success.
- Secondary: area MAE, centered spatial error, IoU, calibration, completeness, risk–coverage, paired harm, worst 20%, subgroup/domain diagnostics, and runtime.
- Freeze SHA-256 of source, environment, data manifest, checkpoint/model card, issued predictions, outcome digest, and analysis.
- Preflight without outcomes; create external timestamp/notary; execute once; mark the cohort consumed before parsing outcomes.
- Preserve negative, inconclusive, malformed, and failed-completeness results.

### Exit gate

A signed custody chain, admitted cohort, complete predictions, consumed one-shot receipt, parent-level analysis, independent review, and immutable outcome. If data access never occurs, P7 remains explicitly blocked and P8 changes to a development/negative-results submission.

## 13. P8 — Integrated paper, artifact, and conference release

### Paper strategy

Avoid salami slicing. The preferred submission is one coherent paper:

**Working title:** Causal Image Utility in Automated Scratch-Assay Forecasting: Matched Models, Failure-Aware Evaluation, and External Confirmation

Core narrative:

1. Images may add morphology beyond area history, but past evidence was fragile.
2. A bounded image model, parameter-free geometry, and raw-image pipeline are evaluated under equal causal information.
3. Spectral, pretraining, and high-capacity architectures test specific mechanisms rather than expanding an unconstrained model zoo.
4. Failures, abstentions, negative results, compute, and biological-parent uncertainty are first-class outcomes.
5. Independent confirmation, if obtained, is reported once under frozen custody; otherwise the paper is explicitly development-only.

P2 or P6 becomes a separate paper only if it has a distinct primary question, complete independent evaluation, and enough evidence to stand alone without duplicating P1/P5 tables.

### Required manuscript content

- Abstract with exact cohort sizes, biological units, primary effect and interval, completeness, and confirmation status.
- Dataset flow diagram and split/custody diagram.
- Architecture diagram for numerical anchor, bounded image correction, raw segmentation, and geometry.
- Main table with absolute candidate/comparator performance, paired effect, interval, failures, parameters, GPU-hours, and peak memory.
- Learning curves and convergence table.
- Risk–coverage plot, calibration plot, paired-parent forest/violin plot, failure gallery, and domain stress heatmap.
- Ablation table with all seeds and declared attempts.
- Claim-to-evidence appendix, data statement, model cards, compute statement, licenses, and negative-result ledger.
- TRIPOD+AI and PROBAST+AI assessment; CLAIM checklist for medical imaging; ARRIVE 2.0 only if animal data enter the study.
- No clinical, healing, mechanistic wavelength, molecular, or deployment claim unless separately supported.

### Venue route

Choose the venue only after the final evidence type is known:

- MIDL, ISBI, or MICCAI for a complete medical-imaging/methodology study.
- A responsible-ML, datasets/benchmarks, or negative-results venue for a development-only audit.
- A workshop only when the scope is intentionally preliminary, not as a way to soften missing evidence.

Verify the current official call, page limit, anonymity, artifact policy, ethics requirements, preprint policy, and deadline at packaging time. No 2027 rule is assumed here.

### Final release gate

1. All applicable P0–P7 gates are classified passed, negative, inconclusive, failed, or externally blocked.
2. Paper numbers regenerate only from frozen receipts.
3. Two-person factual and statistical review.
4. All pages rendered and visually inspected; references and fonts verified.
5. Clean public artifact restored on a second host.
6. Tagged commit, release checksum manifest, archived environment, model/data cards, and exact inference example.
7. Author approves title, author order, affiliations, acknowledgments, conflicts, data/code availability, ethics, venue, and submission.
8. Submission receipt is retained separately from the research result.

## 14. Execution order and decision gates

### Phase 0 — Freeze and admit

- Complete P0.
- Resolve data roles and licenses.
- Verify Daytona GPU quota, cost, persistent volume, and Kaggle quota.
- Freeze project protocols before new target evaluation.

### Phase 1 — Source-only development

- P5 Stage A convergence first.
- Run P1 and P4 deterministic/source folds.
- Run P2 and P3 only after the shared P1 baseline is frozen.
- Select one compact automatic pipeline.

### Phase 2 — Capacity benchmark

- Qualify P6.
- Run the two pilot fits.
- Approve measured GPU-hour/storage budget.
- Complete the 36-fit matrix without target retuning.

### Phase 3 — Independent replay

- Kaggle public-data refits and Daytona clean replays.
- Package audit, prediction parity, failure reconciliation, and claim table.
- Freeze the single confirmation candidate and comparator.

### Phase 4 — Protected confirmation

- Admit pilot and confirmation parents.
- Freeze power, margin, custody, and prediction policy.
- Issue all predictions before outcome access.
- Execute P7 exactly once.

### Phase 5 — Conference package

- Build P8 from receipts.
- Complete reporting checklists, author review, venue verification, artifact release, and submission.

## 15. Stop/go rules

- **Go to longer training** only if source learning curves remain improving and the protocol fixed the extension before target review.
- **Go to larger architectures** only after the compact convergence/failure study is resolved.
- **Go to P6 full matrix** only after measured GPU/storage admission and successful two-fit pilot.
- **Go to confirmation** only with new biological parents, authoritative grouping, custody separation, power, and immutable predictions.
- **Promote an automatic model** only if the full operational policy, including failures/fallbacks, clears the frozen parent-level margin.
- **Stop a mechanism** when its primary source-controlled contrast is negative and no new causal hypothesis was declared before seeing the result.
- **Submit a negative paper** when the study is complete and informative; do not add unplanned models until one becomes favorable.

## 16. Definition of conference-ready

The program is conference-ready when:

- the repository, experiments, datasets, and artifacts are hash-bound and independently replayable;
- every declared run and failure is accounted for;
- development and confirmation data are unmistakably separated;
- the primary result is parent-level, powered, and reported with its effect interval and completeness;
- architectures, baselines, ablations, compute, calibration, robustness, and limitations are complete;
- the paper claims exactly what the evidence supports, including a negative or inconclusive result;
- venue rules, declarations, licenses, ethics, author approval, and submission artifacts are complete.

Full implementation makes the work submission-ready. It cannot guarantee a favorable result, independent data access, GPU quota, or conference acceptance.

## 17. External compute references

- Daytona GPU sandboxes: https://www.daytona.io/docs/en/gpu-sandboxes/
- Daytona limits and GPU quota: https://www.daytona.io/docs/en/limits/
- Kaggle notebook environments and accelerator specifications: https://www.kaggle.com/docs/notebooks

## 18. Master work breakdown structure

The task IDs below are the canonical execution order. “Done” means the listed artifact exists, is hash-bound, and passes its acceptance check. Planning text alone never closes a task.

### P0 tasks — foundation

| ID | Task | Depends on | Required artifact | Acceptance |
|---|---|---|---|---|
| P0.01 | Snapshot current worktree and classify every modified/untracked path | None | worktree_inventory.json | Every path assigned to current revision, historical evidence, ignored runtime, or unrelated user work |
| P0.02 | Freeze raw-automation source revision | P0.01 | Git commit plus source_manifest.json | Commit contains only intended revision; diff review and tests pass |
| P0.03 | Build current portable package from committed tree | P0.02 | research_package.tar.gz and receipt | Fresh extraction passes 323+ tests and replay audit |
| P0.04 | Push branch and open draft PR | P0.02 | PR URL and remote SHA receipt | Remote SHA equals local commit; no merge implied |
| P0.05 | Expand hosted CI | P0.02 | workflow run receipt | Tests, coverage, Ruff, schemas, restore, audit, and manuscript build pass |
| P0.06 | Implement immutable study launcher | P0.02 | scripts/freeze_study.py and tests | Rejects overwrite, writes protocol before execution, traps interruption |
| P0.07 | Implement matrix dispatcher and ledger | P0.06 | scripts/run_study_matrix.py, ledger schema, tests | Resume reuses completed receipts and never silently replaces failure |
| P0.08 | Implement reconciliation and packaging | P0.07 | scripts/reconcile_study.py, scripts/package_study.py | Rebuilds summary from receipts; refuses incomplete export |
| P0.09 | Complete data/license cards | P0.01 | data_registry/cards/*.json | Rights, allowed computation, allowed redistribution, provenance and parent uncertainty explicit |
| P0.10 | Create public-minimal artifact filter | P0.09 | distribution_policy.json and audit | Restricted data, credentials, correspondence and unlicensed sources excluded |
| P0.11 | Restore on second clean host | P0.03 | independent_restore_receipt.json | Package, environment, tests, predictions and paper verified |
| P0.12 | Freeze P0 baseline | P0.04–P0.11 | signed P0_GATE.json | Every P0 acceptance field true or explicitly blocked |

### P1 tasks — core CA-JEPA

| ID | Task | Depends on | Required artifact | Acceptance |
|---|---|---|---|---|
| P1.01 | Materialize verified parent/group folds | P0.09 | p1_splits.json | No parent overlap; unknown parentage blocks confirmatory labeling |
| P1.02 | Implement and test exact candidate/comparator registry | P0.06 | p1_models.json and architecture tests | Parameter counts, missing-image invariance and correction bound verified |
| P1.03 | Freeze 125-slot protocol | P1.01–P1.02 | p1_protocol.json | Fits, seeds, budgets, selection, endpoints and failure rules fixed |
| P1.04 | Run two-slot compute pilot | P1.03 and GPU admission | p1_compute_pilot.json | VRAM, time, checkpoint, precision parity and projected cost recorded |
| P1.05 | Execute and reconcile 125 slots | P1.04 | p1_matrix/ and p1_reconciliation.json | Every slot complete or retained as declared failure |
| P1.06 | Run image interventions | P1.05 | p1_interventions.npz/json | No refitting; same cases and checkpoints |
| P1.07 | Analyze parent-level effects | P1.05–P1.06 | p1_analysis.json and figures | Primary contrast and all prespecified secondary outputs generated |
| P1.08 | Independent refit/replay | P1.07 | p1_independent_receipt.json | Qualitative decision and prediction tolerance verified |
| P1.09 | Freeze P1 model card and decision | P1.08 | P1_GATE.json | Promote, retain numerical, or stop mechanism using frozen rule |

### P2 tasks — spectral mechanism

| ID | Task | Depends on | Required artifact | Acceptance |
|---|---|---|---|---|
| P2.01 | Verify FFT reconstruction and physical-scale metadata | P0.12 | p2_input_audit.json | Numerical reconstruction tolerance passes; unavailable scale remains unavailable |
| P2.02 | Implement Gaussian/Laplacian matched control | P2.01 | module, tests, parameter receipt | Parameter budget and input contract matched to spectral wrapper |
| P2.03 | Freeze 150-slot protocol | P1.03, P2.02 | p2_protocol.json | Primary/hierarchical contrasts fixed before new results |
| P2.04 | Reuse or rerun P1 arms by exact hash | P1.05, P2.03 | p2_reuse_receipt.json | Reuse only when fold, seed, code, data, schedule and checkpoint rule match |
| P2.05 | Execute unique spectral/control fits | P2.04 | p2_matrix/ | All unique slots and failures retained |
| P2.06 | Mechanism analysis | P2.05 | p2_mechanism_analysis.json | Cutoffs, gains, entropy, norms and interventions reported for all folds |
| P2.07 | Independent fixed-band replay | P2.06 | p2_kaggle_receipt.json | Clean public-data replay passes |
| P2.08 | Freeze P2 decision | P2.07 | P2_GATE.json | Supported, negative, or inconclusive without further target tuning |

### P3 tasks — pretraining and transfer

| ID | Task | Depends on | Required artifact | Acceptance |
|---|---|---|---|---|
| P3.01 | Re-audit QPI source groups, licenses and duplicate screen | P0.09 | p3_data_audit.json | Train/validation separation and source rights verified |
| P3.02 | Implement five-seed masked reconstruction protocol | P3.01 | p3_pretrain_protocol.json and tests | Mask streams, decoder, selection and baselines frozen |
| P3.03 | Run five pretraining seeds | P3.02 and GPU admission | p3_pretraining/ | All seeds, histories and selected encoders retained |
| P3.04 | Freeze first-fold 80-fit transfer stage | P1.03, P3.03 | p3_transfer_stage1.json | No target data in policy selection |
| P3.05 | Run and select transfer policy | P3.04 | p3_stage1_analysis.json | One policy selected only by source validation |
| P3.06 | Freeze remaining 120 slots | P3.05 | p3_transfer_stage2.json | Four folds, seeds and scratch controls fixed |
| P3.07 | Run remaining folds | P3.06 | p3_transfer_stage2/ | All declared slots accounted |
| P3.08 | Representation and forecast analysis | P3.07 | p3_analysis.json | Pretraining-seed variation, probes, MAE and intervention dependence reported |
| P3.09 | Kaggle refit and final decision | P3.08 | p3_kaggle_receipt.json and P3_GATE.json | Portability checked; no single-seed transfer claim |

### P4 tasks — geometry

| ID | Task | Depends on | Required artifact | Acceptance |
|---|---|---|---|---|
| P4.01 | Verify mass preservation and legacy parity | P0.12 | p4_parity.json | All historical arrays exact within declared tolerance |
| P4.02 | Freeze folds, candidate grid and comparators | P4.01 | p4_protocol.json | No SKOV/confirmation tuning |
| P4.03 | Execute CPU source folds and controls | P4.02 | p4_development/ | Every candidate/control prediction retained |
| P4.04 | Cross-host deterministic replay | P4.03 | p4_daytona_cpu_receipt.json | Prediction arrays and selections match |
| P4.05 | Build frozen candidate artifact | P4.04 | p4_candidate_package.tar.gz | Model card/spec, source, predictions and hashes complete |
| P4.06 | Decide confirmation eligibility | P4.05 | P4_GATE.json | Candidate and comparator fixed or track stopped |

### P5 tasks — raw automation

| ID | Task | Depends on | Required artifact | Acceptance |
|---|---|---|---|---|
| P5.01 | Freeze 20-fit convergence/factor protocol | P0.12 | p5_stage_a_protocol.json | Four arms, five seeds, 72 epochs and checkpoint epochs fixed |
| P5.02 | Run Stage A | P5.01 and GPU admission | p5_stage_a/ | All trajectories and four checkpoint epochs retained |
| P5.03 | Diagnose factor effects and convergence | P5.02 | p5_stage_a_analysis.json | Source-only decision; target remains locked |
| P5.04 | Implement U-Net-GN16 and DeepLabV3+-R18 | P5.03 | modules, tests, parameter receipts | Forward/backward, reload, input contract and exact counts pass |
| P5.05 | Freeze 75-fit architecture protocol | P5.04 | p5_stage_b_protocol.json | Folds, seeds, pretraining factor and selection fixed |
| P5.06 | Run Stage B and optional 25 scratch controls | P5.05 | p5_stage_b/ | All admitted slots accounted |
| P5.07 | Freeze ensemble, calibration and QC | P5.06 | p5_qc_policy.json | Operational point selected from source calibration only |
| P5.08 | Run locked external/stress evaluation | P5.07 | p5_external/ | No threshold, checkpoint or policy changes after opening target evaluation |
| P5.09 | Compare three operational policies | P5.08, P4.05 | p5_policy_analysis.json | Fail-closed, numerical fallback, always-numerical scored on all cases |
| P5.10 | Kaggle compact/U-Net refits | P5.06 | p5_kaggle_receipt.json | Public package restores and qualitative decision reproduces |
| P5.11 | Freeze automatic candidate | P5.09–P5.10 | P5_GATE.json | One candidate/comparator/policy pair or stop |

### P6 tasks — official full-width models

| ID | Task | Depends on | Required artifact | Acceptance |
|---|---|---|---|---|
| P6.01 | Resolve source/license/dependency package | P0.10 | p6_source_receipt.json | Pinned blobs match; redistribution rules explicit |
| P6.02 | Freeze 36-fit wound adapter protocol | P5.11, P6.01 | p6_protocol.json | Inputs, outputs, epochs, folds and seeds fixed |
| P6.03 | H100 qualification and two pilot fits | P6.02 and GPU admission | p6_compute_pilot.json | Batch 16, precision, VRAM, runtime and checkpoint budget pass |
| P6.04 | Approve measured spend/storage | P6.03 | p6_resource_admission.json | User-authorized budget and persistent destination recorded |
| P6.05 | Execute source-fold matrix | P6.04 | p6_source_matrix/ | 30 source slots accounted |
| P6.06 | Execute locked transfer matrix | P6.05 | p6_transfer_matrix/ | Six transfer slots issued without target selection |
| P6.07 | Cross-model and resource analysis | P6.06 | p6_analysis.json | Accuracy, failures, params, GPU-hours, VRAM and latency reported |
| P6.08 | Second-CUDA-host replay and final decision | P6.07 | p6_independent_receipt.json and P6_GATE.json | Selected checkpoint portability and decision verified |

### P7 tasks — prospective confirmation

| ID | Task | Depends on | Required artifact | Acceptance |
|---|---|---|---|---|
| P7.01 | Select intended-use setting and candidate/comparator | P1/P4/P5/P6 gates | p7_scope_decision.json | One primary system and comparator; no model zoo |
| P7.02 | Obtain data-owner eligibility and authoritative parent mapping | P7.01 | owner_attestation.json | Access, roles, times and parent units explicit |
| P7.03 | Complete governance, license, DTA/ethics review | P7.02 | governance_receipt.json | Computational and publication uses permitted |
| P7.04 | Name custodian and statistician | P7.01 | role_attestations.json | Real separation and responsibilities accepted |
| P7.05 | Run independent pilot | P7.02–P7.04 | pilot_receipt.json | Pilot parents excluded from confirmation |
| P7.06 | Freeze margin, power and recruitment | P7.05 | power_plan.json | 90% target power and attrition simulation reviewed |
| P7.07 | Collect/admit confirmation cohort | P7.06 | confirmation_manifest.json | Target complete parents reached; no overlap/leakage |
| P7.08 | Annotate and adjudicate masks blinded | P7.07 | annotation_receipt.json | All primary masks double-annotated/adjudicated |
| P7.09 | Issue complete frozen predictions | P7.08 | issued_predictions.json | Every case/model pair present or explicit failure |
| P7.10 | Preflight, timestamp and freeze | P7.09 | frozen_protocol.json and external timestamp | All hashes and signatures valid without outcome access |
| P7.11 | Execute one-shot evaluation | P7.10 | consumed registry and final receipt | Exactly one consumed outcome evaluation |
| P7.12 | Independent methodological review | P7.11 | P7_GATE.json | Supported, negative, inconclusive or failed-completeness classification signed |

### P8 tasks — paper and submission

| ID | Task | Depends on | Required artifact | Acceptance |
|---|---|---|---|---|
| P8.01 | Choose evidence route and venue class | P1–P7 gates | venue_decision.json | Development-only or confirmatory scope stated |
| P8.02 | Freeze claim-to-evidence map | P8.01 | claim_evidence.csv/json | Every headline claim points to immutable evidence |
| P8.03 | Generate tables and figures from receipts | P8.02 | generated/ plus provenance | No manually typed result number |
| P8.04 | Draft and internally review manuscript | P8.03 | manuscript source and review log | Methods reproducible; negative results and limits retained |
| P8.05 | Complete reporting and risk-of-bias checklists | P8.04 | checklist bundle | All applicable TRIPOD+AI, PROBAST+AI, CLAIM/ARRIVE items addressed |
| P8.06 | Build, render and inspect final PDF | P8.05 | build receipt and page renders | No warnings, clipping, overlap or unresolved references |
| P8.07 | Restore public artifact independently | P8.06 | final_restore_receipt.json | Tests, examples and paper rebuild pass |
| P8.08 | Author approval and declarations | P8.07 | signed author checklist | Author order, affiliations, ethics, conflicts and availability approved |
| P8.09 | Tag and publish approved release | P8.08 | release URL, tag and checksums | Remote bytes match local package |
| P8.10 | Submit and retain receipt | P8.09 | submission receipt | Destination and submitted files verified |

## 19. Canonical directory and artifact contract

All new work uses fresh paths under:

    results/conference_ready_20261207/PX/STUDY_ID/

Every study directory contains:

| Path | Purpose |
|---|---|
| protocol.json | Immutable scientific and execution specification written before runs |
| source_manifest.json | SHA-256 of code, configs, schemas and model definitions |
| data_manifest.json | Dataset versions, roles, parents, cases and content hashes |
| environment.json | OS, Python, dependencies, hardware, driver and precision |
| matrix.json | Every declared slot and its immutable identity |
| ledger.jsonl | Append-only state changes with timestamps and parent attempt IDs |
| runs/SLOT_ID/ | Slot config, logs, metrics, checkpoints, predictions and failure receipt |
| reconciliation.json | Completeness, duplicate-slot and hash audit |
| analysis.json | Primary and secondary results generated from predictions |
| figures/ | Generated figures plus source data and provenance |
| model_card.json | Candidate behavior, intended use, limitations and failure policy |
| receipt.json | Final artifact hashes and status |

No script may write results into an existing completed directory. Retries create a new attempt under the same declared slot and link the earlier failure. Selected checkpoints are copied, not moved, into packages so the run evidence remains intact.

### Planned common command interface

These interfaces are P0 deliverables and do not yet exist merely because they are listed here.

    python scripts/freeze_study.py --spec plans/PX_PROTOCOL.yaml --output results/.../STUDY_ID
    python scripts/run_study_matrix.py --study results/.../STUDY_ID --max-workers 2
    python scripts/reconcile_study.py --study results/.../STUDY_ID
    python scripts/analyze_study.py --study results/.../STUDY_ID
    python scripts/package_study.py --study results/.../STUDY_ID --output output/...tar.gz

Each command exits nonzero on incomplete, changed, duplicate, nonfinite, or mismatched evidence. Analysis never launches training. Packaging never repairs evidence.

## 20. Data acquisition and annotation standard operating procedure

### 20.1 Admission

1. Record source URL/owner, version, retrieved time, size and publisher checksum.
2. Hash every archive and decoded file.
3. Parse all available laboratory, experiment, parent, plate, well, wound, field, frame, treatment, time and physical-scale metadata.
4. Separate verified facts, owner assertions, inferred fields and unknown fields.
5. Reject confirmation role when the highest biological parent cannot be verified.
6. Screen exact duplicates across all development and candidate confirmation sources.
7. Screen perceptual near duplicates at multiple image scales and manually adjudicate candidates blinded to outcomes.
8. Bind license, DTA/ethics and redistribution decisions before compute.

### 20.2 Annotation

- Write an annotation manual defining wound-gap boundary, debris, illumination artifacts, borders, closed wounds, partial fields and unusable frames.
- Train annotators on development-only examples; do not reveal model predictions or future forecasts.
- Double-annotate every confirmation prefix and future reference mask independently.
- Keep original annotations. Adjudication creates a third mask and reason record; it does not overwrite either source mask.
- Report inter-annotator Dice, area difference and boundary disagreement by parent/domain.
- Freeze which mask is primary before model scoring. Alternate masks support sensitivity analysis only.
- Annotation IDs are independent of model case IDs until the custodian binds them.
- A manual review of a model rejection follows a frozen policy and never sees the future outcome.

### 20.3 Cohort flow accounting

The final flow diagram includes all screened parents, experiments, wells, wounds, fields, frames, eligible cases, excluded cases by reason, corrupted inputs, model rejections, failed predictions, analyzed parents and sensitivity-only cases.

## 21. Statistical analysis plan

### 21.1 Primary estimand

For each biological parent, average the case-level primary loss across all eligible cases. The primary effect is the arithmetic mean across parents of:

    candidate parent loss − comparator parent loss

Lower is better. The complete automatic system, including frozen fallback behavior, is the candidate. Model seeds are combined by the frozen ensemble rule before case scoring.

### 21.2 Confirmation decision

- Practical margin delta is chosen from intended-use relevance and independent pilot data before confirmation.
- Use 20,000 deterministic parent-level bootstrap resamples with seed 20261207.
- Primary success: the one-sided 95% upper confidence bound for candidate-minus-comparator is below negative delta, every required prediction record is present, and the frozen completeness rule passes.
- Negative: the lower confidence bound is at or above negative delta or the candidate is materially harmful.
- Inconclusive: interval crosses the decision boundary without a completeness failure.
- Failed-completeness: required issuance, data, parent or protocol conditions fail.
- Exact parent-level sign-flip/randomization is a secondary diagnostic, not an alternate success gate.

If the independent statistician selects a different valid interval construction before outcome access, that exact method and software are frozen in the protocol and this section is amended before P7.10.

### 21.3 Secondary families

1. Predictive accuracy: area MAE, shape MAE, centered spatial error, IoU.
2. Reliability: NLL/CRPS, coverage, interval width, calibration error.
3. Safety: completeness, rejection, fallback frequency, paired harm, worst 20%.
4. Robustness: domain, laboratory, cell line, treatment, horizon and perturbation.
5. Efficiency: parameters, peak memory, GPU-hours, energy/cost when measured, latency.

Within each family, report raw effects and Holm-adjusted p-values only when formal tests are useful. Secondary results cannot reverse the primary decision. Subgroups with fewer than ten parents are descriptive unless the protocol supplies another justified threshold.

### 21.4 Missingness and failures

- No complete-case deletion caused by model failure.
- A valid prespecified numerical fallback is scored as the system output.
- Without a fallback, failed/rejected predictions receive the frozen worst-case loss or trigger failed-completeness according to the protocol.
- Missing outcomes caused by cohort attrition are reported and handled only by the prespecified recruitment/analysis rule; no outcome-based imputation.
- Infrastructure failure before prediction issuance is retried under a linked attempt; scientific failure is never relabeled infrastructure.

### 21.5 Sensitivity analyses

- Each original annotator mask versus adjudicated mask.
- Equal-parent versus equal-laboratory weighting.
- Confirmed physical clock only.
- Excluding predeclared unusable imaging artifacts.
- Full FP32 versus admitted BF16 replay on a fixed subset.
- Ensemble versus each seed.
- Conditional accepted-case scores alongside all-case bounds, never alone.

## 22. Compute wave and scheduler plan

### 22.1 Queue discipline

- Maximum two simultaneous Daytona GPU fits until the resource pilot shows storage and I/O stability.
- Paired candidate/comparator slots are interleaved by fold and seed to reduce calendar/hardware drift.
- A single slot never changes GPU type, precision, container or dependency lock after it starts.
- Every epoch writes atomic history and resource telemetry to persistent storage.
- Best and last checkpoints are retained. Intermediate deletion occurs only after reconciliation and only when the frozen retention policy permits it.
- A 15-minute heartbeat records PID, epoch, GPU utilization, memory, disk and last artifact hash.
- Dispatcher stops admitting new work at 15% free persistent volume or after two repeated infrastructure failures of the same class.

### 22.2 Waves

| Wave | Work | GPU policy | Gate to next wave |
|---|---|---|---|
| C0 | P0 restore, tests, CPU audits | No GPU | P0_GATE passes |
| C1 | P5 Stage A and P1 two-fit pilot | 1 on-demand H100 | Budgets and precision admitted |
| C2 | P1 source matrix and P4 CPU | Up to 2 spot/on-demand H100 | P1 reconciliation complete |
| C3 | P2 unique fits and P3 pretraining/stage 1 | Up to 2 spot H100 | Mechanism and transfer policy frozen |
| C4 | P3 stage 2 and P5 architecture matrix | Up to 2 spot H100 | Selected compact pipeline frozen |
| C5 | P6 two-fit pilot | 1 on-demand H100 | Explicit spend/storage approval |
| C6 | P6 source and transfer matrix | Up to 2 GPUs; transfer on-demand | 36-slot reconciliation complete |
| C7 | Kaggle and second-host replays | Kaggle P100/T4 plus Daytona CPU | Independent receipts pass |
| C8 | P7 frozen inference/evaluation | Custodian-controlled | One-shot receipt immutable |

The calendar is recalculated from measured pilot times. No fixed completion date is credible before C1 and P7 data access. The internal development path should be managed as milestone work; the external confirmation path is dependency-driven, not date-promised.

### 22.3 Kaggle notebook split

- K0: environment, package restore and unit tests.
- K1: CompactUNet source refit.
- K2: U-Net-GN16 source refit.
- K3: P1 numerical and temporal replay.
- K4: P2 fixed-band replay.
- K5: P3 one pretraining seed plus frozen-transfer replay.

Each notebook uses a pinned public dataset version, disables internet after setup when possible, records the allocated GPU with nvidia-smi, stays below 9 planned hours, and exports outputs as a versioned private artifact until release approval.

## 23. Governance, ownership and approvals

| Decision | Responsible | Must approve | Evidence |
|---|---|---|---|
| Local implementation and audits | Codex/engineering in this workspace | Ryan for scope changes | Commit and receipts |
| GPU spend or paid quota | Ryan | Ryan | Resource admission |
| Data-owner contact or follow-up | Ryan | Ryan before sending | Draft plus sent-thread receipt |
| DTA/ethics authority | Data owner/institution and Ryan | Authorized signatories | Executed agreement |
| Parent mapping | Data owner | Independent reviewer | Owner attestation |
| Statistical margin/power | Independent statistician | Ryan and custodian | Frozen power plan |
| Outcome custody | Independent custodian | Ryan and custodian | Role and key attestations |
| Model promotion | Frozen protocol | Ryan after evidence review | Project gate |
| Public release | Ryan | Ryan | Release checklist |
| Submission | Ryan/authors | All named authors | Author approvals and receipt |

Existing inquiries may be followed up only after explicit user authorization. A sent inquiry is not access, a DTA, parent mapping, or confirmation.

## 24. Risk register

| Risk | Trigger | Impact | Mitigation / fallback |
|---|---|---|---|
| No untouched cohort | No eligible owner/custodian agreement | P7 blocked | Submit honest development/negative-results paper; no confirmation claim |
| Parent mapping unresolved | Owner cannot identify biological preparation | Invalid inference | Restrict to development; do not count acquisitions as parents |
| Daytona GPU unavailable | Capacity/quota probe fails | Compute delay | Requalify approved H200/L40S class or request budgeted alternate; do not silently move devices |
| Kaggle quota unavailable | Accelerator/quota absent | Independent replay delayed | Use a separately provisioned CUDA host with approval |
| GPU cost exceeds authorization | Pilot projection too high | P6/P3 delayed | Apply staged stop gates, exact fit reuse, or request explicit expanded budget |
| External drive interruption | I/O errors, remount, hash mismatch | Artifact corruption | Persistent remote volume, atomic writes, frequent mirroring, full rehash |
| Model nonconvergence | Curves improve at cap or diverge | Unstable comparison | Use predeclared checkpoint grid/extension rule; never target-retune |
| Target leakage | Parent/hash/normalization audit fails | Scientific invalidity | Quarantine affected study, preserve invalid receipt, rerun under new identity |
| License prevents redistribution | Source terms unclear or restrictive | Artifact incomplete | Distribute hashes/download instructions and derived permissible artifacts only |
| Nondeterministic CUDA/MPS | Replay exceeds tolerance | Reproduction weakened | CPU evaluation, tolerance-bound prediction replay, record algorithms and device |
| Multiple-comparison drift | New arms proposed after results | False-positive risk | Require new hypothesis and protocol identity; preserve original decision |
| Negative primary result | Candidate misses margin | No promotion | Publish negative result; keep numerical default |
| QC rejects too many cases | Completeness below threshold | Operational failure | Score frozen fallback; no accepted-case rescue |
| Annotation disagreement | Low inter-annotator agreement | Endpoint uncertainty | Adjudicate blinded, report sensitivity, revise future protocol only before outcomes |
| Package leaks restricted content | Audit finds raw/restricted material | Governance breach | Fail release, rebuild through allowlist, never publish until clean |
| Author/venue facts unresolved | Missing affiliations/declarations/rules | Submission blocked | Keep final package local and complete facts before submission |

## 25. Review gates

### Gate A — engineering admissible

- Committed source, clean restore, hosted CI, schemas, immutable launcher and matrix ledger.

### Gate B — data admissible

- Rights, hashes, causal inputs, parent groups, duplicate screen and split audit pass.

### Gate C — compute admissible

- Qualified GPU/container, measured budget, storage, precision parity and explicit spend approval.

### Gate D — development complete

- Every declared slot resolved, reconciliation passes, source-only selection complete, negative results retained.

### Gate E — candidate frozen

- One model/system, comparator, preprocessing, QC, fallback, endpoint and analysis selected without target retuning.

### Gate F — confirmation admissible

- New parents, independent pilot, power, custodian, signed roles, complete issued predictions and external timestamp.

### Gate G — evidence complete

- One-shot result immutable, independent review complete, claim classification fixed.

### Gate H — conference ready

- Manuscript, reporting checklists, artifact restore, page QA, licenses, author declarations, release and submission files complete.

## 26. Planned tables and figures

| ID | Deliverable | Source |
|---|---|---|
| Table 1 | Cohorts, parents, cases, clocks, roles, licenses | Canonical manifests |
| Table 2 | Architectures, inputs, parameters, training and compute | Model/resource receipts |
| Table 3 | Parent-level primary results and intervals | Frozen analysis |
| Table 4 | Completeness, calibration, harm and robustness | P5/P7 analyses |
| Table 5 | Ablations and interventions with all seeds | P1–P3 |
| Table 6 | Full-width accuracy/compute trade-off | P6 |
| Figure 1 | Causal data, model and custody flow | Protocols |
| Figure 2 | CA-JEPA bounded architecture | Source/model registry |
| Figure 3 | Raw segmentation-to-forecast pipeline | P5 |
| Figure 4 | Learning and convergence curves | Run histories |
| Figure 5 | Parent-paired effects with intervals | Primary analysis |
| Figure 6 | Risk–coverage and calibration | QC receipts |
| Figure 7 | Domain/stress heatmap | Frozen external evaluation |
| Figure 8 | Failure and annotation-disagreement gallery | Blinded selected examples under fixed rule |

Every figure has a machine-readable source table, generation script, source hashes and caption claim audit.

## 27. First executable queue

The first queue is deliberately bounded to evidence preparation. It does not authorize GPU spend, external messages, or confirmation access.

1. P0.01 inventory the current dirty worktree and ignore rules.
2. Review the raw-automation revision against its research package.
3. Prepare the exact commit set and commit message for user review.
4. Implement P0 protocol and ledger schemas with unit tests.
5. Implement the immutable study launcher.
6. Implement reconciliation from declared slots and receipts.
7. Add current raw-automation studies to the experiment registry.
8. Build dataset/license cards from existing evidence.
9. Prepare Daytona capacity/volume probe and cost-estimation script.
10. Prepare Kaggle K0 restore notebook without uploading data.
11. Freeze P5 Stage-A protocol.
12. Freeze P4 deterministic protocol.
13. Stop and request approval before creating paid compute, sending data-owner follow-ups, pushing a new public release, or opening confirmation outcomes.

## 28. Final completion checklist

A project is not “done” until all relevant boxes are evidenced:

- [ ] Scope, primary question, falsifier and intended use frozen.
- [ ] Data rights, versions, hashes, parents and splits verified.
- [ ] Architecture, optimizer, seeds, budget and selection frozen.
- [ ] Compute admitted and actual resource use recorded.
- [ ] Every declared attempt resolved and reconciled.
- [ ] Failures, abstentions and exclusions retained.
- [ ] Primary parent-level analysis executed from frozen predictions.
- [ ] Calibration, robustness, harm, efficiency and sensitivity reported.
- [ ] Independent restore/replay and required refit pass.
- [ ] Candidate/model card and claim-to-evidence map frozen.
- [ ] Confirmation boundary accurately labeled.
- [ ] Paper tables/figures regenerate from receipts.
- [ ] Reporting, risk-of-bias, license and ethics reviews complete.
- [ ] Final PDF visually inspected.
- [ ] Public artifact restored on a second host.
- [ ] Author approval, release and submission receipts retained.

Until the final relevant box is evidenced, status remains planned, running, negative, inconclusive, failed, or externally blocked—not complete.
