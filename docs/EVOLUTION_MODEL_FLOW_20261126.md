# Implemented bounded model and evidence flow

This diagram describes the corrected `repaired_source_v2` implementation. It
does not describe the invalidated initial bounded runs or imply completed
external validation. The historical GigaDB clock is acquisition index.

```mermaid
flowchart TD
    I[Observed prefix images and masks] --> E[Shared residual image encoder]
    I --> D[Adjacent observed differences divided by observed interval]
    D --> E2[Same image encoder weights]
    E2 --> Z[Initially zero projection and bounded temporal gate]
    E --> V[Visual recurrent state and rollout]
    Z --> V
    N[Observed gap-area history and numerical masks] --> X[Remove image-availability feature and image-derived context]
    X --> R[Numerical recurrent state and rollout]
    N --> C[Causal constant-rate prior]
    R --> A[Learned numerical residual anchor]
    C --> A
    M[Declared cell-line and treatment metadata] --> R
    M --> V
    V --> P[Bounded proposed image correction]
    V --> G[Development-trained bounded gate and support heuristic]
    A --> S[Numerical anchor plus gated correction]
    P --> S
    G --> S
    S --> Q[Two positive components centered on the same reported median]
    R --> H[Numerical hurdle probability]
    H --> Q
    Q --> O[Forecast, interval and explicit failure flag]
```

The gate is limited to 0.5 and the proposal to 0.25 normalized area units in this
campaign. The actual reported median correction is therefore at most 0.125.
The numerical hurdle can force zero. Missing images force zero image correction.
The support heuristic and training no-harm loss do not guarantee lower future
error. Image-free numerical behavior is tested through pixels, availability,
shared context and forecast context. Forecaster inputs must contain only
observations and covariates known at issue time.

Training alternates the fit and meta role blocks between epochs while retaining
shared weights. This is not a strict out-of-fold estimate from independently
refitted gate models; no such cross-fitting guarantee is claimed.

```mermaid
flowchart LR
    QPI[Verified QPI microscopy train and validation groups] --> PRE[Completed masked reconstruction pretraining]
    PRE --> TF[Frozen and fine-tuned transfer experiments]
    GIGA[Historical GigaDB development data] --> DEV[Legacy and repaired matched development runs]
    GIGA --> TF
    HUVEC[HUVEC canonical frame manifest and existing endpoint joins] --> HD[Retained external development results]
    DEV --> AUDIT[Receipt, source, checkpoint and prediction audits]
    TF --> AUDIT
    AUDIT --> SELECT[Selection-only model comparison and research package]
    WHAD[WHAD archive and unresolved parent mapping] -. pending admission .-> EXT[External validation]
    SELECT -. no transfer claim yet .-> EXT
    COHORT[Controlled cohort inquiry sent] -. access and DTA pending .-> CONF[Custodian-held confirmation]
    EXT -. requires powered protocol freeze .-> CONF
    PIG[Dryad crop download blocked] -. separate endpoint and animal admission .-> ANIMAL[Animal-held-out translational study]
```

The software confirmation guard requires a frozen artifact hash and complete
issued predictions. Actual outcome custody must be external to the training
process. There is no real sealed-cohort evaluation in the present evidence.
