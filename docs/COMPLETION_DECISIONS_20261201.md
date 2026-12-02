# Completion decisions, 1 December 2026

The current research decision is **retain the historical numerical default; do
not promote the hybrid or the automatic pipeline**. The exposed-data hybrid does
not establish improvement beyond the 0.01 margin or robustness across domains.
A failed efficacy gate is an actual result, not a task that can be made positive
by writing more software. Independent confirmation remains unexecuted.

## Scope and next-study draft

The working scope is nonclinical research forecasting with independently reviewed
causal prefix masks. This is a planning assumption, not a claim that a laboratory,
cell line, treatment, clock, reviewer or deployment destination has been chosen.
The complete automatic route stays a separate development experiment. A07, A08,
A10 and E16 require a real setting and new-cohort inputs before they can be frozen.

For a next study, use a new identity (suggested `future_shape_confirmation_v3`),
preserve the historical v1/v2 files, and bind the exact candidate and comparator
artifacts. The hybrid is partly fitted: its numerical component requires the
checkpoint and anchor, even though its boundary rule and 50/50 weight are fixed.
Select the comparator using source evidence and the intended assay; keep the
source-selected erosion rule, damped shape, front speed and numerical controls
visible. The observed SKOV-3 winner cannot become a prospectively selected winner
by relabeling its exposed results. No candidate/comparator pair is finalized here.

Use one primary candidate-versus-comparator contrast. Treat other arms, IoU,
strata, segmentation and runtime as secondary descriptive analyses, with no
promotion based on a favorable subgroup. If more than one primary contrast is
needed, specify multiplicity control before outcome access. Fail the efficacy
claim when any admitted case lacks a required forecast; do not replace that rule
with an accepted-only analysis. These are draft design decisions, not a freeze.

The existing parent-bootstrap upper-bound rule requires an expected advantage
greater than 0.01. New simulation results are hypothetical sensitivity analyses;
they do not supply the missing independent-parent pilot SD or recruitment plan.
No 67/79-unit target is endorsed for the new hybrid.

## Density-based mechanistic comparator: justified exclusion

The retained cache contains two binary wound-gap masks, two area percentages,
observation coordinates, a future coordinate and occupancy targets. It does not
contain measured cell-density profiles, calibrated cell counts or verified
physical pixel/time calibration for all domains. Binary wound occupancy cannot
identify cell diffusivity and proliferation as biological parameters.

The original Fisher--Kolmogorov parameter-estimation study uses cell density and
leading-edge information. Its primary article was checked on 1 December:
[Johnston et al., 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4506581/).
The implemented prefix-fitted occupancy surrogate is retained as a geometry
control. An actual density-calibrated reproduction is excluded from this matched
cache comparison for missing required measurements. Admission of density,
physical calibration and independent biological units would reopen that task.

## Information and tuning budget audit

| Family | Causal input | Fitting/selection | Compute/limitations |
|---|---|---|---|
| Persistence, geometry, closure curves | Last two reference masks/areas and relative horizon; persistence uses last mask | Fixed rules; source-only family ranking | No learned parameters; masks contain human annotation information |
| KPP occupancy surrogate | Previous/last binary occupancy | 20 diffusion/growth pairs fit to prefix transition only | No future target in per-case calibration; no physical density interpretation |
| Numerical ridge/RBF | Five scalar prefix features | Five source outer folds, three inner group folds; 4 ridge and 12 RBF settings | 24 final fold/family fits, 192 hyperparameter trials, 576 inner systems |
| Image ridge/RBF | Same scalars plus two 8x8 prefix masks | Same folds and grids as numerical regressors | 133 versus 5 features; extra spatial information is explicit |
| Compact ConvLSTM/CNN | Two 8x8 masks plus scalar prefix features | 3 seeds, 120 epochs, 5 source folds plus source-to-SKOV-3 fit | 3,577 / 3,073 parameters; 18 fits per family; D4 augmentation |
| Numerical MLP | Five scalar features | Same 3 seeds/120 epochs/folds | 2,304 parameters; 18 fits; no spatial augmentation |
| Historical numerical/hybrid | Retained historical feature mapping; hybrid additionally uses last reference mask | Historical kernel/anchor; fixed 50/50 hybrid | Richer historical prefix contract; compute is not matched to new compact models |
| Automatic hybrid | Two raw frames through v4 segmentation, estimated areas and numerical model | Segmenter fitted on HUVEC; threshold/QC selected there | Adds annotation-supervised segmenter and D4 inference; six SKOV-3 cases only |

The retained neural training time is about 21.7 s for ConvLSTM, 13.1 s for CNN and
1.2 s for MLP on the original host run. These are recorded fit times, not a fair
compute cap. All 29 method scores remain visible. A strictly matched follow-up
must give each paired numerical/image family the same two observations, scalar
features, acquisition folds, seeds, training steps and tuning trials; separately
report parameter count, latency and human annotation cost. Current rankings do
not establish equal information or equal compute across every family.

## Full published video-model comparisons

Official implementations were verified at
[OpenSTL](https://github.com/chengtan9907/OpenSTL) and
[PredFormer](https://github.com/yyyujintang/PredFormer). Neither full-scale
comparison has run here. The available cache has two irregularly spaced mask
observations and one requested occupancy endpoint, whereas an original video
benchmark requires an explicitly matched temporal/input adapter and tuning plan.
The volume had only about 4.5 GiB free at intake and no CUDA device is used by
this pass. Record a concrete resource budget and source revision before admitting
those runs; compact local CNN results are never a substitute for them.

## External ownership and dependencies

| Gate | Actual contact/role | Next action | Timing |
|---|---|---|---|
| Controlled cohort access and biological parents | Dr. Uyar, contacted; acceptance unconfirmed | Owner supplies eligibility/DTA process and parent/time mapping | Await response; no date promised |
| WHAD grouping | Dr. Yalcin-Ozuysal, contacted; acceptance unconfirmed | Owner supplies authoritative tables and grouping | Await response |
| Porcine access | Hsin-ya Yang, contacted; separate animal study | Owner clarifies accessible data and endpoints | Await response |
| Custody and independent review | Unassigned | Name a party with real access separation and immutable registry | Before any outcome access |
| Author declarations and destination | Ryan Gomez | Review the concrete revised package and resolve declarations | After package review; no deadline invented |
| Local engineering and evidence reconciliation | Codex in this workspace | Execute, hash and report actual checks | This completion pass |

The three original inquiry threads were read again during this pass; each still
has one sent message and no reply. This does not exclude an unrelated reply in a
new thread. No access or institutional authority is inferred. No new message is
sent without explicit instruction to contact the recipient. A proposed follow-up
can simply request an update on the existing inquiry and the same missing
eligibility/grouping information; it must not imply a DTA was signed.

Independent-host reproduction, hosted CI, a durable backup destination, final
data/code redistribution terms, author review, submission and publication remain
separate gates. A temporary restored copy on this machine is a restore test,
not an independent backup or public release. The repository has no configured
Git remote. No upload or external deployment is inferred from a local package.
