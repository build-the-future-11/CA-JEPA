# Model card - exploratory wound-area residual candidates

**Intended use:** research replay and development comparison of future normalized ROI-complement area in the admitted public scratch-assay acquisitions. The retained numerical predictive mixture remains the default; no new image model is promoted.

**Inputs:** observed numerical area history and metadata through acquisition index 12; image variants additionally use only available prefix images. Target coordinates are 24 and 36. All area outputs are relative to the initial area. Current inference takes a hash-verified prepared cache; it is not a general raw-video endpoint. New data require source admission, endpoint/clock mapping, grouping, and matching preprocessing.

**Candidates:** a bounded kernel residual, a motion-plus-frozen-QPI residual MLP, and a task-trained spatial CNN with observed-area auxiliary supervision. Each adds at most 0.25 in normalized units to its numerical anchor before nonnegative projection. A correction bound does not bound error or guarantee improvement. The new heads provide point estimates, not calibrated intervals.

**Evidence:** 28 eligible acquisitions and 47 outcomes in grouped development evaluation; five historical acquisitions and eight outcomes in the reused historical comparison. Historical small improvements are not independently validated. All three acquisition-grouped image arms lose to their corresponding numerical controls. A three-filename-series kernel sensitivity favors the image-capable model, while mean-image replacement does better. All observations are development-exposed.

**Material limitations:** authoritative biological parentage is unresolved; series labels are only a sensitivity hypothesis. Conditions and selection coverage are imbalanced. One frozen pretraining seed was used. Additional training windows do not increase independent sample size. There is no confirmed time conversion, blinded annotation-error model, new biological cohort, animal-healing study, material-effect study, or clinical validation.

**Reproducibility:** source snapshots, checkpoint hashes, selection histories, predictions, negative controls and superseded attempts are retained. The fresh dependency environment reproduces corrected fits and rebuilt predictors on the same host. Full instructions and exact verification records accompany the review bundle.

**Deployment boundary:** no medical decision, patient prognosis, intervention selection, or biomaterial efficacy use is supported. The document describes observed scope and model limitations, not a clinical performance claim.
