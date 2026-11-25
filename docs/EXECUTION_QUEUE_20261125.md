# CA-JEPA evidence recovery queue

Date: 25 November 2026.

| Work item | Status | Evidence / next gate |
|---|---|---|
| Preserve exploratory source | Complete | Git baseline `0fca56d` |
| External-data admission tooling | Complete | Git commit `4ce9d69`; canonical schema, checksum-safe download and leakage rejection |
| HUVEC/SKOV-3 code archive | Complete | Published MD5 matched; 341 files inventoried |
| HUVEC/SKOV-3 reference standard | Complete | 66,863,647 bytes and published MD5 matched; 980 files inventoried |
| HUVEC/SKOV-3 metadata audit | Complete with limits | 1,363 images / 246 segmentation units; only 11 analysis units for 0/8/12→24 HUVEC forecasting |
| HUVEC/SKOV-3 full image archive | Complete | 3,679,998,682 bytes; published MD5 matched; full ZIP test passed; 1,363 images and labels |
| HUVEC/SKOV-3 segmentation manifest | Complete for development | 1,363 content-hashed rows; no missing image/label, duplicate content or cross-split super-key |
| HUVEC/SKOV-3 canonical image/endpoint join | Complete with exclusions | 176/187 rows joined; 11 rejected explicitly; fully linked 0/8/12→24 cohort is 15 series / 11 analysis units |
| HUVEC/SKOV-3 numerical development benchmark | Complete, mixed | Nested group-held-out ridge improves both HUVEC tasks but is worse than linear on six-unit SKOV-3 |
| HUVEC/SKOV-3 image-descriptor ablation | Complete, negative | Image + numerical ridge is worse than numerical ridge on all three observed tasks; target-time images were never used |
| WHAD companion repository audit | Complete with limits | Repository sample and commit audited; full archive has insufficient published grouping metadata |
| WHAD 12.6 GB archive | Deferred | HUVEC/SKOV-3 is complete, but WHAD license/grouping gates remain and the project volume is at 96% capacity |
| Controlled 32-sequence cohort | User/institution action required | DTA request drafted; authorized identity/institution/governance required before sending |
| Forecasting protocol | Drafted, not frozen | No powered untouched test cohort assigned |
| Numerical comparator set | Complete on development split | Constant rate 0.051518 remains best; ridge residual 0.095919 and exponential 0.104757; negative results retained |
| Power analysis | Implemented, inputs absent | Requires practical margin and pilot SD at independent well/experiment level |
| Software tests and coverage | Complete for current source | 148 tests; 85% branch-aware coverage; lint and focused typing gates passed |
| Dependency resolution | Complete | `uv.lock` resolves 95 packages; a clean second environment passes all 148 tests at 85% coverage |
| Historical safe-gate matrix | Integrity-verified, exploratory | One seed completed and its extra gate arrays pass schema/reconstruction checks; it is not independent efficacy evidence |
| New model training | Paused by design | Starts only after data admission, split, endpoint and baseline protocol freeze |
| Prospective biomaterial validation | External laboratory work required | Needs powered independent experiments, frozen model, blinded endpoints and later confirmation batch |

The queue distinguishes work that can be completed in this repository from
external authority, laboratory and data-access requirements. Blocked items are
not reported as completed experiments.
