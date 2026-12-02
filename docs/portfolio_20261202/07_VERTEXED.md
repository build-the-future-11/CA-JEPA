# VertexED

Snapshot: 2026-12-02. **271 source records.**

Underlying source dates: 2026-11-18. These dates are distinct from the consolidation date.

Statuses retain the source wording and date. Checked boxes mean only the stated source-reported acceptance; this consolidation did not rerun tests or scientific studies. Historical/catalog rows are not distinct verified projects. Cross-register overlap is unresolved.

[Return to the master checklist](</Volumes/PRO-BLADE/Stanford-Ben/docs/ALL_PROJECTS_MEGACHECKLIST_20261202.md>)

Source status counts: AWAITING_REVIEW: 1; BLOCKED_HOSTED: 1; DECIDED: 2; DEFERRED_HOSTED: 1; DEFERRED_LATER: 7; IMPLEMENTED_LOCAL: 22; OPEN: 50; PARTIAL_HOSTED: 2; PARTIAL_LOCAL: 171; UNAVAILABLE_BETA: 3; VERIFIED_LOCAL: 11.

## VertexED — Release blockers and scope

- [x] **VERTEX:01.01 · DECIDED** — Choose the initial launch audience, qualifications and courses.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Retain the recorded owner decision; reassess only if scope changes.


- [ ] **VERTEX:01.02 · IMPLEMENTED_LOCAL** — Define which features are available at launch, limited beta, or unavailable.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Keep the own-notes beta scope; reconcile exact source/deployment ownership and collect controlled-account hosted acceptance before release.
  Source/evidence: [launchScope.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/launchScope.mjs>), [BETA_EXECUTION_2026-11-17.md](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/BETA_EXECUTION_2026-11-17.md>).


- [ ] **VERTEX:01.03 · PARTIAL_LOCAL** — Keep unavailable features out of primary calls to action.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Keep the own-notes beta scope; reconcile exact source/deployment ownership and collect controlled-account hosted acceptance before release.
  Source/evidence: [SiteLayout.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/layout/SiteLayout.tsx>), [StudyTools.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/StudyTools.tsx>), [PaperMaker.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/PaperMaker.tsx>), [features.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/content/features.ts>).


- [x] **VERTEX:01.04 · VERIFIED_LOCAL** — Review the expired AI usage policy against current provider pricing and supported inputs.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Keep the own-notes beta scope; reconcile exact source/deployment ownership and collect controlled-account hosted acceptance before release.
  Source/evidence: [aiUsagePolicy.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_lib/aiUsagePolicy.js>), [ai-usage-policy.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/ai-usage-policy.test.mjs>).


- [ ] **VERTEX:01.05 · PARTIAL_LOCAL** — Restore authorized AI operation without weakening spending limits.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Keep the own-notes beta scope; reconcile exact source/deployment ownership and collect controlled-account hosted acceptance before release.
  Source/evidence: [aiUsagePolicy.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_lib/aiUsagePolicy.js>).


- [ ] **VERTEX:01.06 · DEFERRED_HOSTED** — Verify deployed provider credentials and model configuration.
  Priority: Unassigned; owner: Deployment / data owner plus engineering.
  Source note / next action: Keep the own-notes beta scope; reconcile exact source/deployment ownership and collect controlled-account hosted acceptance before release.


- [ ] **VERTEX:01.07 · UNAVAILABLE_BETA** — Confirm audio and image requests have supported usage accounting; text-only approval is insufficient.
  Priority: Unassigned; owner: Later scope.
  Source note / next action: Keep the own-notes beta scope; reconcile exact source/deployment ownership and collect controlled-account hosted acceptance before release.
  Source/evidence: [aiUsagePolicy.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_lib/aiUsagePolicy.js>), [AnswerReviewer.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/AnswerReviewer.tsx>), [NotetakerQuiz.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/NotetakerQuiz.tsx>), [PaperMaker.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/PaperMaker.tsx>), [features.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/content/features.ts>).


- [ ] **VERTEX:01.08 · AWAITING_REVIEW** — Review and approve a useful initial teaching-content selection.
  Priority: Unassigned; owner: Independent reviewer / owner.
  Source note / next action: Keep the own-notes beta scope; reconcile exact source/deployment ownership and collect controlled-account hosted acceptance before release.


- [x] **VERTEX:01.09 · VERIFIED_LOCAL** — Populate publication approvals only after independent content and rights review.
  Priority: Unassigned; owner: Independent reviewer / owner.
  Source note / next action: Keep the own-notes beta scope; reconcile exact source/deployment ownership and collect controlled-account hosted acceptance before release.
  Source/evidence: [content.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/content.log>).


- [ ] **VERTEX:01.10 · PARTIAL_HOSTED** — Verify required database migrations on the intended hosted environment.
  Priority: Unassigned; owner: Deployment / data owner plus engineering.
  Source note / next action: Keep the own-notes beta scope; reconcile exact source/deployment ownership and collect controlled-account hosted acceptance before release.
  Source/evidence: [db_0.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/db_0.json>), [hosted_0.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/hosted_0.json>).


- [ ] **VERTEX:01.11 · PARTIAL_HOSTED** — Identify the exact deployed revision and compare it with the release candidate.
  Priority: Unassigned; owner: Deployment / data owner plus engineering.
  Source note / next action: Keep the own-notes beta scope; reconcile exact source/deployment ownership and collect controlled-account hosted acceptance before release.
  Source/evidence: [deployed-revision-lookup-0.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/deployed-revision-lookup-0.json>), [deployed-revision-lookup-1.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/deployed-revision-lookup-1.json>).


- [ ] **VERTEX:01.12 · PARTIAL_LOCAL** — Review and preserve the extensive existing uncommitted work.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Keep the own-notes beta scope; reconcile exact source/deployment ownership and collect controlled-account hosted acceptance before release.
  Source/evidence: [baseline-source.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/baseline-source.json>), [baseline.patch](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/baseline.patch>), [preservation.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261118/preservation.json>).


- [ ] **VERTEX:01.13 · PARTIAL_LOCAL** — Produce one reproducible candidate with matching source, build and test evidence.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Keep the own-notes beta scope; reconcile exact source/deployment ownership and collect controlled-account hosted acceptance before release.
  Source/evidence: [source-archive-receipt.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261118/source-archive-receipt.json>), [final-verification.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261118/final-verification.json>), [ci-accepted.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261118/ci-accepted.log>), [browser-failures.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261118/browser-failures.json>), [WORK_EXECUTION_2026-11-18.md](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/WORK_EXECUTION_2026-11-18.md>).


## VertexED — Navigation and information architecture

- [x] **VERTEX:02.01 · VERIFIED_LOCAL** — Inventory every public and authenticated route.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise route discovery, Back/refresh and context handoffs across all primary tools; retain drafts and verify signed-out return paths.
  Source/evidence: [route-inventory-20261117.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/evidence/route-inventory-20261117.json>).


- [x] **VERTEX:02.02 · VERIFIED_LOCAL** — Identify overlapping destinations: Today, learning workspace, study tools, resources, Hive and course libraries.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise route discovery, Back/refresh and context handoffs across all primary tools; retain drafts and verify signed-out return paths.
  Source/evidence: [BETA_EXECUTION_2026-11-17.md](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/BETA_EXECUTION_2026-11-17.md>), [route-inventory-20261117.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/evidence/route-inventory-20261117.json>).


- [ ] **VERTEX:02.03 · IMPLEMENTED_LOCAL** — Assign each destination a distinct purpose.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise route discovery, Back/refresh and context handoffs across all primary tools; retain drafts and verify signed-out return paths.
  Source/evidence: [BETA_EXECUTION_2026-11-17.md](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/BETA_EXECUTION_2026-11-17.md>), [launchScope.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/launchScope.mjs>).


- [ ] **VERTEX:02.04 · IMPLEMENTED_LOCAL** — Organize navigation around Plan, Focus, Practise, Review and Remember.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise route discovery, Back/refresh and context handoffs across all primary tools; retain drafts and verify signed-out return paths.
  Source/evidence: [launchScope.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/launchScope.mjs>), [beta-launch-scope.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/beta-launch-scope.test.mjs>).


- [x] **VERTEX:02.05 · VERIFIED_LOCAL** — Preserve established names such as Apex, Paper Maker and Answer Reviewer.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise route discovery, Back/refresh and context handoffs across all primary tools; retain drafts and verify signed-out return paths.
  Source/evidence: [StudyTools.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/StudyTools.tsx>).


- [ ] **VERTEX:02.06 · OPEN** — Give every primary feature one predictable navigation location.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise route discovery, Back/refresh and context handoffs across all primary tools; retain drafts and verify signed-out return paths.


- [ ] **VERTEX:02.07 · OPEN** — Add clear course/topic context to study screens.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise route discovery, Back/refresh and context handoffs across all primary tools; retain drafts and verify signed-out return paths.


- [ ] **VERTEX:02.08 · OPEN** — Preserve course/topic selection when moving between tools.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise route discovery, Back/refresh and context handoffs across all primary tools; retain drafts and verify signed-out return paths.


- [ ] **VERTEX:02.09 · PARTIAL_LOCAL** — Make the active destination obvious visually and to assistive technology.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise route discovery, Back/refresh and context handoffs across all primary tools; retain drafts and verify signed-out return paths.
  Source/evidence: [beta-launch-scope.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/beta-launch-scope.test.mjs>).


- [ ] **VERTEX:02.10 · OPEN** — Ensure browser Back returns to a useful state without discarding work.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise route discovery, Back/refresh and context handoffs across all primary tools; retain drafts and verify signed-out return paths.


- [ ] **VERTEX:02.11 · PARTIAL_LOCAL** — Ensure deep links open the intended topic, document or attempt.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise route discovery, Back/refresh and context handoffs across all primary tools; retain drafts and verify signed-out return paths.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>).


- [ ] **VERTEX:02.12 · PARTIAL_LOCAL** — Send signed-out users back to their intended destination after login.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise route discovery, Back/refresh and context handoffs across all primary tools; retain drafts and verify signed-out return paths.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>).


- [x] **VERTEX:02.13 · VERIFIED_LOCAL** — Keep administrative controls out of ordinary student navigation.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise route discovery, Back/refresh and context handoffs across all primary tools; retain drafts and verify signed-out return paths.
  Source/evidence: [launchScope.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/launchScope.mjs>), [beta-launch-scope.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/beta-launch-scope.test.mjs>).


- [ ] **VERTEX:02.14 · OPEN** — Provide useful not-found and unavailable-content screens.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise route discovery, Back/refresh and context handoffs across all primary tools; retain drafts and verify signed-out return paths.


- [ ] **VERTEX:02.15 · PARTIAL_LOCAL** — Make mobile navigation fit without obscuring work.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise route discovery, Back/refresh and context handoffs across all primary tools; retain drafts and verify signed-out return paths.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [visual-checklist-20261117.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/evidence/visual-checklist-20261117.json>).


## VertexED — Onboarding and first-session experience

- [ ] **VERTEX:03.01 · IMPLEMENTED_LOCAL** — Ask for qualification, board, subject and level only where relevant.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise interrupted setup and later profile edits; define syllabus-version inputs only where a reviewed course requires them.
  Source/evidence: [Onboarding.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/Onboarding.tsx>), [onboardingStatus.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/onboardingStatus.js>).


- [ ] **VERTEX:03.02 · OPEN** — Capture syllabus year/version where it changes the material.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise interrupted setup and later profile edits; define syllabus-version inputs only where a reviewed course requires them.


- [ ] **VERTEX:03.03 · IMPLEMENTED_LOCAL** — Collect an exam date or allow “not sure yet.”
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise interrupted setup and later profile edits; define syllabus-version inputs only where a reviewed course requires them.
  Source/evidence: [Onboarding.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/Onboarding.tsx>).


- [ ] **VERTEX:03.04 · IMPLEMENTED_LOCAL** — Collect realistic study availability.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise interrupted setup and later profile edits; define syllabus-version inputs only where a reviewed course requires them.
  Source/evidence: [starterPlanSchedule.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/starterPlanSchedule.mjs>), [starter-plan-schedule.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/starter-plan-schedule.test.mjs>).


- [ ] **VERTEX:03.05 · IMPLEMENTED_LOCAL** — Allow optional fields to be skipped.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise interrupted setup and later profile edits; define syllabus-version inputs only where a reviewed course requires them.
  Source/evidence: [beta-launch-scope.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/beta-launch-scope.test.mjs>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>).


- [ ] **VERTEX:03.06 · PARTIAL_LOCAL** — Save onboarding progress and support resuming.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise interrupted setup and later profile edits; define syllabus-version inputs only where a reviewed course requires them.
  Source/evidence: [onboarding-recovery-runtime.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/onboarding-recovery-runtime.test.mjs>), [onboardingRecovery.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/onboardingRecovery.mjs>).


- [ ] **VERTEX:03.07 · IMPLEMENTED_LOCAL** — Explain when a selected course lacks approved content.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise interrupted setup and later profile edits; define syllabus-version inputs only where a reviewed course requires them.
  Source/evidence: [Onboarding.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/Onboarding.tsx>).


- [ ] **VERTEX:03.08 · IMPLEMENTED_LOCAL** — Offer an appropriate alternative, such as using the student’s own notes.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise interrupted setup and later profile edits; define syllabus-version inputs only where a reviewed course requires them.
  Source/evidence: [Onboarding.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/Onboarding.tsx>).


- [x] **VERTEX:03.09 · VERIFIED_LOCAL** — Avoid generating a plan before the required context is available.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise interrupted setup and later profile edits; define syllabus-version inputs only where a reviewed course requires them.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [onboarding-first-plan-persistence.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/onboarding-first-plan-persistence.test.mjs>).


- [ ] **VERTEX:03.10 · IMPLEMENTED_LOCAL** — Show a short, editable summary before finishing.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise interrupted setup and later profile edits; define syllabus-version inputs only where a reviewed course requires them.
  Source/evidence: [Onboarding.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/Onboarding.tsx>).


- [x] **VERTEX:03.11 · VERIFIED_LOCAL** — Lead into one useful first activity.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise interrupted setup and later profile edits; define syllabus-version inputs only where a reviewed course requires them.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>).


- [ ] **VERTEX:03.12 · PARTIAL_LOCAL** — Carry onboarding choices into the dashboard and planner.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise interrupted setup and later profile edits; define syllabus-version inputs only where a reviewed course requires them.
  Source/evidence: [first-session-handoff.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/first-session-handoff.test.mjs>), [onboarding-first-plan-persistence.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/onboarding-first-plan-persistence.test.mjs>).


- [ ] **VERTEX:03.13 · PARTIAL_LOCAL** — Allow later changes without silently erasing existing work.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise interrupted setup and later profile edits; define syllabus-version inputs only where a reviewed course requires them.
  Source/evidence: [onboarding-first-plan-persistence.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/onboarding-first-plan-persistence.test.mjs>), [planner-sync.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/planner-sync.test.mjs>).


- [ ] **VERTEX:03.14 · PARTIAL_LOCAL** — Verify interrupted, repeated and partially completed onboarding.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise interrupted setup and later profile edits; define syllabus-version inputs only where a reviewed course requires them.
  Source/evidence: [onboarding-first-plan-persistence.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/onboarding-first-plan-persistence.test.mjs>), [onboarding-recovery-runtime.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/onboarding-recovery-runtime.test.mjs>).


## VertexED — Dashboard / Today

- [ ] **VERTEX:04.01 · PARTIAL_LOCAL** — Make “Continue where you left off” prominent.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify empty/partial/corrupt histories, dismiss/reschedule actions and completed-task refresh with controlled accounts on two devices.
  Source/evidence: [LearningToday.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/dashboard/LearningToday.tsx>).


- [ ] **VERTEX:04.02 · PARTIAL_LOCAL** — Show the actual unfinished document, attempt or session.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify empty/partial/corrupt histories, dismiss/reschedule actions and completed-task refresh with controlled accounts on two devices.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>).


- [ ] **VERTEX:04.03 · IMPLEMENTED_LOCAL** — Show reviews that are genuinely due.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify empty/partial/corrupt histories, dismiss/reschedule actions and completed-task refresh with controlled accounts on two devices.
  Source/evidence: [Main.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/Main.tsx>), [srDeck.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/srDeck.ts>), [today-plan-dashboard-runtime.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/today-plan-dashboard-runtime.test.mjs>).


- [ ] **VERTEX:04.04 · IMPLEMENTED_LOCAL** — Show today’s planned tasks and their durations.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify empty/partial/corrupt histories, dismiss/reschedule actions and completed-task refresh with controlled accounts on two devices.
  Source/evidence: [studyEcosystem.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/studyEcosystem.ts>), [learningModel.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/learningModel.mjs>).


- [ ] **VERTEX:04.05 · PARTIAL_LOCAL** — Explain the reason for each recommended next action.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify empty/partial/corrupt histories, dismiss/reschedule actions and completed-task refresh with controlled accounts on two devices.
  Source/evidence: [learningModel.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/learningModel.mjs>), [todayPlanCore.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/todayPlanCore.mjs>).


- [ ] **VERTEX:04.06 · IMPLEMENTED_LOCAL** — Distinguish overdue work from optional suggestions.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify empty/partial/corrupt histories, dismiss/reschedule actions and completed-task refresh with controlled accounts on two devices.
  Source/evidence: [learningModel.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/learningModel.mjs>).


- [ ] **VERTEX:04.07 · PARTIAL_LOCAL** — Offer a useful starting point for students with no history.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify empty/partial/corrupt histories, dismiss/reschedule actions and completed-task refresh with controlled accounts on two devices.
  Source/evidence: [learningModel.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/learningModel.mjs>).


- [ ] **VERTEX:04.08 · IMPLEMENTED_LOCAL** — Let students dismiss or reschedule recommendations.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify empty/partial/corrupt histories, dismiss/reschedule actions and completed-task refresh with controlled accounts on two devices.
  Source/evidence: [LearningToday.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/dashboard/LearningToday.tsx>), [TodayPlanPanel.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/dashboard/TodayPlanPanel.tsx>), [todayPlan.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/todayPlan.ts>).


- [ ] **VERTEX:04.09 · PARTIAL_LOCAL** — Avoid duplicate recommendations from multiple systems.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify empty/partial/corrupt histories, dismiss/reschedule actions and completed-task refresh with controlled accounts on two devices.
  Source/evidence: [todayPlanCore.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/todayPlanCore.mjs>), [Main.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/Main.tsx>), [today-plan.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/today-plan.test.mjs>).


- [ ] **VERTEX:04.10 · PARTIAL_LOCAL** — Base statistics on recorded activity with clear definitions.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify empty/partial/corrupt histories, dismiss/reschedule actions and completed-task refresh with controlled accounts on two devices.
  Source/evidence: [learning-integrity.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/learning-integrity.test.mjs>), [LearningWorkspace.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/LearningWorkspace.tsx>).


- [ ] **VERTEX:04.11 · PARTIAL_LOCAL** — Show insufficient-data states instead of invented readiness scores.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify empty/partial/corrupt histories, dismiss/reschedule actions and completed-task refresh with controlled accounts on two devices.
  Source/evidence: [LearningWorkspace.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/LearningWorkspace.tsx>), [learning-publication-recovery.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/learning-publication-recovery.spec.ts>).


- [ ] **VERTEX:04.12 · PARTIAL_LOCAL** — Distinguish recorded scores, self-assessments and AI suggestions.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify empty/partial/corrupt histories, dismiss/reschedule actions and completed-task refresh with controlled accounts on two devices.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>).


- [ ] **VERTEX:04.13 · PARTIAL_LOCAL** — Keep secondary analytics below immediate study actions.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify empty/partial/corrupt histories, dismiss/reschedule actions and completed-task refresh with controlled accounts on two devices.
  Source/evidence: [Main.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/Main.tsx>).


- [ ] **VERTEX:04.14 · PARTIAL_LOCAL** — Refresh the dashboard after completing an activity.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify empty/partial/corrupt histories, dismiss/reschedule actions and completed-task refresh with controlled accounts on two devices.
  Source/evidence: [today-plan-dashboard-runtime.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/today-plan-dashboard-runtime.test.mjs>).


- [ ] **VERTEX:04.15 · PARTIAL_LOCAL** — Preserve usable dashboard behavior when AI is unavailable.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify empty/partial/corrupt histories, dismiss/reschedule actions and completed-task refresh with controlled accounts on two devices.
  Source/evidence: [LearningToday.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/dashboard/LearningToday.tsx>).


## VertexED — Apex tutor

- [ ] **VERTEX:05.01 · OPEN** — Verify real authenticated request and response behavior.
  Priority: Unassigned; owner: Deployment / data owner plus engineering.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.


- [ ] **VERTEX:05.02 · PARTIAL_LOCAL** — Test supported models through the actual usage-accounting path.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.
  Source/evidence: [ai-usage-policy.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/ai-usage-policy.test.mjs>).


- [ ] **VERTEX:05.03 · PARTIAL_LOCAL** — Preserve conversation history within the correct account.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.
  Source/evidence: [conversation-store.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/conversation-store.test.mjs>).


- [ ] **VERTEX:05.04 · PARTIAL_LOCAL** — Make new conversation, rename and delete behavior predictable.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.
  Source/evidence: [apexConversation.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/contracts/apexConversation.js>), [conversationStore.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/conversationStore.mjs>), [AIChatbot.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/AIChatbot.tsx>), [conversation-store.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/conversation-store.test.mjs>), [conversations.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/conversations.spec.ts>).


- [ ] **VERTEX:05.05 · OPEN** — Carry selected course, topic and source context into the conversation.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.


- [ ] **VERTEX:05.06 · PARTIAL_LOCAL** — Let the student inspect or remove attached context.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.
  Source/evidence: [TutorContextControls.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/chat/TutorContextControls.tsx>), [conversations.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/conversations.spec.ts>), [browser-context-filters-corrected.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/browser-context-filters-corrected.json>).


- [ ] **VERTEX:05.07 · PARTIAL_LOCAL** — Distinguish source-backed explanations from general generated guidance.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.
  Source/evidence: [ApexMessageList.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/chat/ApexMessageList.tsx>), [conversations.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/conversations.spec.ts>), [browser-context-filters-corrected.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/browser-context-filters-corrected.json>).


- [ ] **VERTEX:05.08 · OPEN** — Keep cited sources accessible.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.


- [ ] **VERTEX:05.09 · PARTIAL_LOCAL** — Handle missing or withdrawn sources honestly.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.
  Source/evidence: [content-publication-boundary.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/content-publication-boundary.test.mjs>).


- [ ] **VERTEX:05.10 · PARTIAL_LOCAL** — Offer hint-first interactions for practice.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.
  Source/evidence: [tutorModes.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/tutorModes.mjs>), [learning-model.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/learning-model.test.mjs>).


- [ ] **VERTEX:05.11 · PARTIAL_LOCAL** — Avoid revealing protected delayed-assessment answers.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.
  Source/evidence: [durable-learning-store.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-store.test.mjs>).


- [ ] **VERTEX:05.12 · OPEN** — Render mathematics, tables and code accessibly.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.


- [ ] **VERTEX:05.13 · PARTIAL_LOCAL** — Preserve the student’s draft after failures.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.
  Source/evidence: [useApexChat.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/hooks/useApexChat.ts>), [conversations.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/conversations.spec.ts>).


- [ ] **VERTEX:05.14 · PARTIAL_LOCAL** — Prevent duplicate submission from repeated clicks.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.
  Source/evidence: [useApexChat.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/hooks/useApexChat.ts>).


- [ ] **VERTEX:05.15 · PARTIAL_LOCAL** — Explain allowance exhaustion and temporary capacity limits.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.
  Source/evidence: [chatbotApi.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/chatbotApi.ts>), [apexChatError.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/apexChatError.mjs>), [conversations.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/conversations.spec.ts>), [allowance-final-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/allowance-final-checkpoint.json>).


- [ ] **VERTEX:05.16 · PARTIAL_LOCAL** — Provide meaningful retry behavior after timeouts.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.
  Source/evidence: [useApexChat.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/hooks/useApexChat.ts>), [apexChatError.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/apexChatError.mjs>).


- [ ] **VERTEX:05.17 · IMPLEMENTED_LOCAL** — Clearly distinguish a cancelled interface request from confirmed cancellation of provider work.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.
  Source/evidence: [useApexChat.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/hooks/useApexChat.ts>), [ApexCommandBar.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/chat/ApexCommandBar.tsx>), [conversations.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/conversations.spec.ts>).


- [ ] **VERTEX:05.18 · PARTIAL_LOCAL** — Provide useful handoffs to notes, practice and planning.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.
  Source/evidence: [AIChatbot.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/AIChatbot.tsx>), [GlobalChatPanel.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/chat/GlobalChatPanel.tsx>), [conversations.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/conversations.spec.ts>), [browser-context-filters-corrected.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/browser-context-filters-corrected.json>).


- [ ] **VERTEX:05.19 · OPEN** — Evaluate representative course questions and failure cases with live providers.
  Priority: Unassigned; owner: Deployment / data owner plus engineering.
  Source note / next action: Verify context removal, accessible source links, withdrawal behavior, hints and representative authenticated provider failures under usage accounting.


## VertexED — Notes and Study Notebook

- [ ] **VERTEX:06.01 · PARTIAL_LOCAL** — Verify each supported import format.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [source-file-import.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/source-file-import.test.mjs>), [pdf-import.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/pdf-import.test.mjs>).


- [ ] **VERTEX:06.02 · IMPLEMENTED_LOCAL** — Explain supported file sizes and types before upload.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [SourceFileImport.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/notebook/SourceFileImport.tsx>), [source-file-import.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/source-file-import.test.mjs>).


- [ ] **VERTEX:06.03 · PARTIAL_LOCAL** — Detect empty, unreadable and scanned PDFs appropriately.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [pdf-import.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/pdf-import.test.mjs>), [source-file-import.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/source-file-import.test.mjs>).


- [ ] **VERTEX:06.04 · PARTIAL_LOCAL** — Preserve source titles and relevant page references.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [ai-notebook-integrity.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/ai-notebook-integrity.spec.ts>), [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>).


- [ ] **VERTEX:06.05 · PARTIAL_LOCAL** — Show extraction progress and actionable failures.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [SourceFileImport.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/notebook/SourceFileImport.tsx>), [learning-os.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/learning-os.spec.ts>).


- [ ] **VERTEX:06.06 · PARTIAL_LOCAL** — Let students inspect extracted text before generating study material.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [ai-notebook-integrity.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/ai-notebook-integrity.spec.ts>), [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>).


- [ ] **VERTEX:06.07 · PARTIAL_LOCAL** — Keep original source material separate from generated summaries.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [ai-notebook-integrity.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/ai-notebook-integrity.spec.ts>), [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>).


- [ ] **VERTEX:06.08 · PARTIAL_LOCAL** — Support reliable note editing and autosave.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [notebook-print-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/notebook-print-checkpoint.json>), [ai-notebook-integrity.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/ai-notebook-integrity.spec.ts>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [deviceDraftJournal.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/deviceDraftJournal.mjs>), [NotebookStructuredEditor.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/notebook/NotebookStructuredEditor.tsx>).


- [ ] **VERTEX:06.09 · PARTIAL_LOCAL** — Preserve drafts across navigation and refresh.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [notebook-print-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/notebook-print-checkpoint.json>), [ai-notebook-integrity.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/ai-notebook-integrity.spec.ts>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>).


- [ ] **VERTEX:06.10 · PARTIAL_LOCAL** — Recover unsaved changes after failed cloud writes.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [notebook-print-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/notebook-print-checkpoint.json>), [ai-notebook-integrity.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/ai-notebook-integrity.spec.ts>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [notetaker-drafts.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/notetaker-drafts.test.mjs>), [notebook.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/notebook.test.mjs>).


- [ ] **VERTEX:06.11 · PARTIAL_LOCAL** — Handle simultaneous edits without silently overwriting.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [persistence-recovery.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/persistence-recovery.spec.ts>), [snapshot-recovery-runtime.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/snapshot-recovery-runtime.test.mjs>), [notetakerDrafts.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/notetakerDrafts.mjs>), [notetaker-drafts.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/notetaker-drafts.test.mjs>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [drafts-review-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/drafts-review-checkpoint.json>).


- [ ] **VERTEX:06.12 · PARTIAL_LOCAL** — Generate flashcards and quizzes from the intended selection.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [notebook.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/notebook.ts>), [notebook.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/notebook.test.mjs>), [ai-notebook-integrity.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/ai-notebook-integrity.spec.ts>).


- [ ] **VERTEX:06.13 · PARTIAL_LOCAL** — Link generated material back to its source.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [notebook-print-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/notebook-print-checkpoint.json>), [ai-notebook-integrity.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/ai-notebook-integrity.spec.ts>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>).


- [ ] **VERTEX:06.14 · IMPLEMENTED_LOCAL** — Let students edit or reject generated cards and questions.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [notebook-print-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/notebook-print-checkpoint.json>), [ai-notebook-integrity.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/ai-notebook-integrity.spec.ts>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [editableQuiz.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/editableQuiz.mjs>), [notebook.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/notebook.ts>).


- [ ] **VERTEX:06.15 · PARTIAL_LOCAL** — Save generated outputs as discoverable study artifacts.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [ai-notebook-integrity.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/ai-notebook-integrity.spec.ts>), [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>).


- [ ] **VERTEX:06.16 · PARTIAL_LOCAL** — Verify export formatting for maths, headings and lists.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [notebook-print-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/notebook-print-checkpoint.json>), [ai-notebook-integrity.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/ai-notebook-integrity.spec.ts>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [PrintPreview.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/PrintPreview.tsx>).


- [x] **VERTEX:06.17 · VERIFIED_LOCAL** — Confirm deleting a source has explicit, understandable effects on derived work.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [notebook-print-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/notebook-print-checkpoint.json>), [ai-notebook-integrity.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/ai-notebook-integrity.spec.ts>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [notebook.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/notebook.test.mjs>), [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>).


- [ ] **VERTEX:06.18 · UNAVAILABLE_BETA** — Test transcription separately from text import.
  Priority: Unassigned; owner: Later scope.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [NotetakerQuiz.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/NotetakerQuiz.tsx>).


- [ ] **VERTEX:06.19 · UNAVAILABLE_BETA** — Clarify whether audio is retained and how it can be removed.
  Priority: Unassigned; owner: Later scope.
  Source note / next action: Test representative student imports, simultaneous edits and cloud acknowledgement/recovery; inspect exported Word/PDF content and layout.
  Source/evidence: [NotetakerQuiz.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/NotetakerQuiz.tsx>), [launchScope.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/launchScope.mjs>).


## VertexED — Flashcards and Remember

- [ ] **VERTEX:07.01 · PARTIAL_LOCAL** — Support card creation and editing.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify real account ownership, review idempotency, cross-device due counts and offline reconciliation; inspect physical mobile keyboards.
  Source/evidence: [NotetakerQuiz.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/NotetakerQuiz.tsx>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [ReviewDeck.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/ReviewDeck.tsx>), [review-card-change.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/review-card-change.test.mjs>), [drafts-review-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/drafts-review-checkpoint.json>).


- [ ] **VERTEX:07.02 · PARTIAL_LOCAL** — Make front/back formatting readable on mobile.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify real account ownership, review idempotency, cross-device due counts and offline reconciliation; inspect physical mobile keyboards.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [beta-access.css](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/styles/beta-access.css>).


- [ ] **VERTEX:07.03 · PARTIAL_LOCAL** — Keep generated cards editable before entering review.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify real account ownership, review idempotency, cross-device due counts and offline reconciliation; inspect physical mobile keyboards.
  Source/evidence: [NotetakerQuiz.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/NotetakerQuiz.tsx>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>).


- [ ] **VERTEX:07.04 · PARTIAL_LOCAL** — Allow cards to be suspended or removed.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify real account ownership, review idempotency, cross-device due counts and offline reconciliation; inspect physical mobile keyboards.
  Source/evidence: [NotetakerQuiz.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/NotetakerQuiz.tsx>), [ReviewDeck.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/ReviewDeck.tsx>), [review-card-change.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/review-card-change.test.mjs>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [drafts-review-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/drafts-review-checkpoint.json>).


- [ ] **VERTEX:07.05 · PARTIAL_LOCAL** — Explain review-rating choices plainly.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify real account ownership, review idempotency, cross-device due counts and offline reconciliation; inspect physical mobile keyboards.
  Source/evidence: [ReviewDeck.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/ReviewDeck.tsx>), [review-card-change.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/review-card-change.test.mjs>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [drafts-review-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/drafts-review-checkpoint.json>).


- [ ] **VERTEX:07.06 · PARTIAL_LOCAL** — Schedule reviews from actual recorded responses.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify real account ownership, review idempotency, cross-device due counts and offline reconciliation; inspect physical mobile keyboards.
  Source/evidence: [spacedRepetition.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/spacedRepetition.ts>), [spacedRepetition.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/spacedRepetition.test.mjs>), [ReviewDeck.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/ReviewDeck.tsx>), [review-card-change.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/review-card-change.test.mjs>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [drafts-review-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/drafts-review-checkpoint.json>).


- [ ] **VERTEX:07.07 · PARTIAL_LOCAL** — Handle missed days without overwhelming the student.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify real account ownership, review idempotency, cross-device due counts and offline reconciliation; inspect physical mobile keyboards.
  Source/evidence: [ReviewDeck.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/ReviewDeck.tsx>), [review-card-change.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/review-card-change.test.mjs>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [drafts-review-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/drafts-review-checkpoint.json>).


- [ ] **VERTEX:07.08 · PARTIAL_LOCAL** — Keep due counts consistent across dashboard and deck.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify real account ownership, review idempotency, cross-device due counts and offline reconciliation; inspect physical mobile keyboards.
  Source/evidence: [srDeck.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/srDeck.ts>), [reviewDeckStorage.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/reviewDeckStorage.mjs>), [MemberPortalHeader.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/portal/MemberPortalHeader.tsx>).


- [ ] **VERTEX:07.09 · PARTIAL_LOCAL** — Save review progress reliably.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify real account ownership, review idempotency, cross-device due counts and offline reconciliation; inspect physical mobile keyboards.
  Source/evidence: [reviewDeckStorage.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/reviewDeckStorage.mjs>), [review-deck-storage.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/review-deck-storage.test.mjs>), [ReviewDeck.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/ReviewDeck.tsx>).


- [ ] **VERTEX:07.10 · PARTIAL_LOCAL** — Prevent duplicate reviews from refresh or retries.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify real account ownership, review idempotency, cross-device due counts and offline reconciliation; inspect physical mobile keyboards.
  Source/evidence: [ReviewDeck.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/ReviewDeck.tsx>), [review-card-change.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/review-card-change.test.mjs>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [drafts-review-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/drafts-review-checkpoint.json>).


- [ ] **VERTEX:07.11 · PARTIAL_LOCAL** — Keep deck ownership isolated across accounts.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify real account ownership, review idempotency, cross-device due counts and offline reconciliation; inspect physical mobile keyboards.
  Source/evidence: [ReviewDeck.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/ReviewDeck.tsx>), [review-card-change.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/review-card-change.test.mjs>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [drafts-review-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/drafts-review-checkpoint.json>).


- [ ] **VERTEX:07.12 · PARTIAL_LOCAL** — Distinguish practice with revealed answers from independent recall.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify real account ownership, review idempotency, cross-device due counts and offline reconciliation; inspect physical mobile keyboards.
  Source/evidence: [ReviewDeck.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/ReviewDeck.tsx>), [review-card-change.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/review-card-change.test.mjs>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [drafts-review-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/drafts-review-checkpoint.json>).


- [ ] **VERTEX:07.13 · PARTIAL_LOCAL** — Provide a meaningful session summary.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify real account ownership, review idempotency, cross-device due counts and offline reconciliation; inspect physical mobile keyboards.
  Source/evidence: [ReviewDeck.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/ReviewDeck.tsx>), [review-card-change.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/review-card-change.test.mjs>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [drafts-review-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/drafts-review-checkpoint.json>).


- [ ] **VERTEX:07.14 · PARTIAL_LOCAL** — Verify offline review behavior and later synchronization where supported.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify real account ownership, review idempotency, cross-device due counts and offline reconciliation; inspect physical mobile keyboards.
  Source/evidence: [ReviewDeck.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/ReviewDeck.tsx>), [review-card-change.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/review-card-change.test.mjs>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [drafts-review-checkpoint.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/drafts-review-checkpoint.json>).


## VertexED — Practice, adaptive learning and Revision Lab

- [ ] **VERTEX:08.01 · PARTIAL_LOCAL** — Use only currently available, approved questions for published course practice.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.
  Source/evidence: [learning-publication-recovery.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/learning-publication-recovery.spec.ts>), [publication-final.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/publication-final.json>).


- [ ] **VERTEX:08.02 · PARTIAL_LOCAL** — Keep user-authored practice clearly identified.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.
  Source/evidence: [revision-lab.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/revision-lab.test.mjs>).


- [ ] **VERTEX:08.03 · PARTIAL_LOCAL** — Show course, topic, difficulty and question provenance where appropriate.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.
  Source/evidence: [LearningWorkspace.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/LearningWorkspace.tsx>), [adaptive-history-publication.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/adaptive-history-publication.test.mjs>).


- [ ] **VERTEX:08.04 · PARTIAL_LOCAL** — Preserve typed answers and working.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.
  Source/evidence: [learning-publication-recovery.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/learning-publication-recovery.spec.ts>), [publication-final.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/publication-final.json>).


- [ ] **VERTEX:08.05 · OPEN** — Support appropriate mathematical input.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.


- [ ] **VERTEX:08.06 · PARTIAL_LOCAL** — Validate answer formats without rejecting legitimate equivalents.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.
  Source/evidence: [numericAnswer.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/numericAnswer.mjs>), [adaptivePractice.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/adaptivePractice.mjs>), [numeric-answer.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/numeric-answer.test.mjs>).


- [ ] **VERTEX:08.07 · OPEN** — Verify answer keys independently.
  Priority: Unassigned; owner: Independent reviewer / owner.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.


- [ ] **VERTEX:08.08 · PARTIAL_LOCAL** — Record the exact question revision used.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.
  Source/evidence: [adaptive-history-publication.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/adaptive-history-publication.test.mjs>), [practice-session.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/practice-session.test.mjs>).


- [ ] **VERTEX:08.09 · PARTIAL_LOCAL** — Record hints and revealed explanations as assistance.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.
  Source/evidence: [learning-journey.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/learning-journey.test.mjs>), [durable-learning-store.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-store.test.mjs>).


- [ ] **VERTEX:08.10 · PARTIAL_LOCAL** — Keep first attempts distinguishable from retries.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.
  Source/evidence: [revision-lab.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/revision-lab.test.mjs>).


- [ ] **VERTEX:08.11 · PARTIAL_LOCAL** — Derive correctness on the trusted server where required.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.
  Source/evidence: [learning-model.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/learning-model.test.mjs>), [durable-learning-store.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-store.test.mjs>).


- [ ] **VERTEX:08.12 · OPEN** — Explain why the next question was selected.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.


- [ ] **VERTEX:08.13 · PARTIAL_LOCAL** — Avoid adapting from forged, stale or unsupported score records.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.
  Source/evidence: [adaptive-history-publication.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/adaptive-history-publication.test.mjs>), [learning-model.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/learning-model.test.mjs>).


- [ ] **VERTEX:08.14 · PARTIAL_LOCAL** — Give targeted follow-up only when the evidence supports it.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.
  Source/evidence: [durable-learning-loop.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-loop.test.mjs>).


- [ ] **VERTEX:08.15 · PARTIAL_LOCAL** — Offer a useful alternative when no suitable follow-up exists.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.
  Source/evidence: [learning-journey.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/learning-journey.test.mjs>), [adaptive-history-publication.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/adaptive-history-publication.test.mjs>).


- [ ] **VERTEX:08.16 · PARTIAL_LOCAL** — Keep reserved delayed forms out of ordinary practice.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.
  Source/evidence: [learning-publication-recovery.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/learning-publication-recovery.spec.ts>), [publication-final.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/publication-final.json>).


- [ ] **VERTEX:08.17 · PARTIAL_LOCAL** — Handle interruption and resume without changing the question unexpectedly.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.
  Source/evidence: [learning-publication-recovery.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/learning-publication-recovery.spec.ts>), [publication-final.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/publication-final.json>).


- [ ] **VERTEX:08.18 · PARTIAL_LOCAL** — Provide a clear end-of-session summary.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Obtain exact reviewed question revisions, then exercise provenance, input, assistance, selection reasons, interruptions and summaries end to end.
  Source/evidence: [LearningWorkspace.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/LearningWorkspace.tsx>), [learning-journey.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/learning-journey.test.mjs>).


## VertexED — Delayed learning loop

- [ ] **VERTEX:09.01 · BLOCKED_HOSTED** — Verify the hosted account-journal migration.
  Priority: Unassigned; owner: Deployment / data owner plus engineering.
  Source note / next action: Replay and apply the account-journal migration on the intended isolated environment, approve complete sequences, then run controlled-device lifecycle acceptance.


- [ ] **VERTEX:09.02 · OPEN** — Approve complete question sequences, not isolated questions alone.
  Priority: Unassigned; owner: Independent reviewer / owner.
  Source note / next action: Replay and apply the account-journal migration on the intended isolated environment, approve complete sequences, then run controlled-device lifecycle acceptance.


- [ ] **VERTEX:09.03 · PARTIAL_LOCAL** — Verify diagnosis → targeted practice → delayed retry → transfer → later retry.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Replay and apply the account-journal migration on the intended isolated environment, approve complete sequences, then run controlled-device lifecycle acceptance.
  Source/evidence: [durableLearningLoop.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/durableLearningLoop.mjs>), [durable-learning-loop.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-loop.test.mjs>), [ci-context-filters.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-context-filters.log>).


- [ ] **VERTEX:09.04 · PARTIAL_LOCAL** — Use server time for stage availability.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Replay and apply the account-journal migration on the intended isolated environment, approve complete sequences, then run controlled-device lifecycle acceptance.
  Source/evidence: [durable-learning.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_handlers/durable-learning.js>), [durableLearningStore.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_lib/durableLearningStore.js>), [durable-learning-store.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-store.test.mjs>), [ci-context-filters.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-context-filters.log>).


- [ ] **VERTEX:09.05 · OPEN** — Explain when a stage is available and why.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Replay and apply the account-journal migration on the intended isolated environment, approve complete sequences, then run controlled-device lifecycle acceptance.


- [ ] **VERTEX:09.06 · PARTIAL_LOCAL** — Prevent future question bodies or answers from reaching the browser early.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Replay and apply the account-journal migration on the intended isolated environment, approve complete sequences, then run controlled-device lifecycle acceptance.
  Source/evidence: [durable-learning.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_handlers/durable-learning.js>), [durableLearningStore.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_lib/durableLearningStore.js>), [durable-learning-store.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-store.test.mjs>), [ci-context-filters.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-context-filters.log>).


- [ ] **VERTEX:09.07 · PARTIAL_LOCAL** — Record question exposure before displaying protected material.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Replay and apply the account-journal migration on the intended isolated environment, approve complete sequences, then run controlled-device lifecycle acceptance.
  Source/evidence: [durable-learning.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_handlers/durable-learning.js>), [durableLearningStore.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_lib/durableLearningStore.js>), [durable-learning-store.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-store.test.mjs>), [practice-exposure-client.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/practice-exposure-client.test.mjs>), [ci-context-filters.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-context-filters.log>).


- [ ] **VERTEX:09.08 · PARTIAL_LOCAL** — Preserve uncertain commands and retry with the same operation identity.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Replay and apply the account-journal migration on the intended isolated environment, approve complete sequences, then run controlled-device lifecycle acceptance.
  Source/evidence: [durableLearningClient.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/durableLearningClient.mjs>), [durable-learning-client.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-client.test.mjs>), [ci-context-filters.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-context-filters.log>).


- [ ] **VERTEX:09.09 · PARTIAL_LOCAL** — Confirm saves only after matching server acknowledgement.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Replay and apply the account-journal migration on the intended isolated environment, approve complete sequences, then run controlled-device lifecycle acceptance.
  Source/evidence: [durableLearningClient.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/durableLearningClient.mjs>), [durable-learning-client.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-client.test.mjs>), [durable-learning-store.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-store.test.mjs>), [ci-context-filters.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-context-filters.log>).


- [ ] **VERTEX:09.10 · PARTIAL_LOCAL** — Handle concurrent devices and version conflicts.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Replay and apply the account-journal migration on the intended isolated environment, approve complete sequences, then run controlled-device lifecycle acceptance.
  Source/evidence: [durable-learning.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_handlers/durable-learning.js>), [durableLearningStore.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_lib/durableLearningStore.js>), [durable-learning-store.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-store.test.mjs>), [durableLearningClient.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/durableLearningClient.mjs>), [durable-learning-client.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-client.test.mjs>), [ci-context-filters.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-context-filters.log>).


- [ ] **VERTEX:09.11 · PARTIAL_LOCAL** — Preserve drafts when access or connectivity changes.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Replay and apply the account-journal migration on the intended isolated environment, approve complete sequences, then run controlled-device lifecycle acceptance.
  Source/evidence: [durableLearningClient.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/durableLearningClient.mjs>), [durable-learning-client.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-client.test.mjs>), [ci-context-filters.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-context-filters.log>).


- [ ] **VERTEX:09.12 · PARTIAL_LOCAL** — Account for prior exposure and assistance.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Replay and apply the account-journal migration on the intended isolated environment, approve complete sequences, then run controlled-device lifecycle acceptance.
  Source/evidence: [durableLearningLoop.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/durableLearningLoop.mjs>), [durable-learning-loop.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-loop.test.mjs>), [durable-learning.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_handlers/durable-learning.js>), [durableLearningStore.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_lib/durableLearningStore.js>), [durable-learning-store.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-store.test.mjs>), [ci-context-filters.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-context-filters.log>).


- [ ] **VERTEX:09.13 · PARTIAL_LOCAL** — Keep excluded assessments distinct from failures or successes.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Replay and apply the account-journal migration on the intended isolated environment, approve complete sequences, then run controlled-device lifecycle acceptance.
  Source/evidence: [durableLearningLoop.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/durableLearningLoop.mjs>), [durable-learning-loop.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-loop.test.mjs>), [ci-context-filters.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-context-filters.log>).


- [ ] **VERTEX:09.14 · PARTIAL_LOCAL** — Verify approval withdrawal does not erase historical records.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Replay and apply the account-journal migration on the intended isolated environment, approve complete sequences, then run controlled-device lifecycle acceptance.
  Source/evidence: [durableLearningLoop.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/durableLearningLoop.mjs>), [durable-learning-loop.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-loop.test.mjs>), [ci-context-filters.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-context-filters.log>).


- [ ] **VERTEX:09.15 · OPEN** — Evaluate actual learner outcomes before claiming improved retention.
  Priority: Unassigned; owner: Independent reviewer / owner.
  Source note / next action: Replay and apply the account-journal migration on the intended isolated environment, approve complete sequences, then run controlled-device lifecycle acceptance.


## VertexED — Answer Reviewer and mistake notebook

- [ ] **VERTEX:10.01 · OPEN** — Support the intended answer input types through the real backend.
  Priority: Unassigned; owner: Deployment / data owner plus engineering.
  Source note / next action: Verify evidence-linked criteria and original/revised answers; finish feedback contest/dismiss, unified mistake links and planned follow-up acceptance.


- [ ] **VERTEX:10.02 · PARTIAL_LOCAL** — Preserve the original question, answer and marking context.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify evidence-linked criteria and original/revised answers; finish feedback contest/dismiss, unified mistake links and planned follow-up acceptance.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [persistence-recovery.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/persistence-recovery.spec.ts>).


- [ ] **VERTEX:10.03 · PARTIAL_LOCAL** — Attach feedback to the relevant passage or step.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify evidence-linked criteria and original/revised answers; finish feedback contest/dismiss, unified mistake links and planned follow-up acceptance.
  Source/evidence: [AnswerReviewer.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/AnswerReviewer.tsx>), [answer-review-contract.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/answer-review-contract.test.mjs>).


- [ ] **VERTEX:10.04 · OPEN** — Separate factual corrections, reasoning gaps and presentation suggestions.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify evidence-linked criteria and original/revised answers; finish feedback contest/dismiss, unified mistake links and planned follow-up acceptance.


- [ ] **VERTEX:10.05 · PARTIAL_LOCAL** — Explain suggested marks against visible criteria.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify evidence-linked criteria and original/revised answers; finish feedback contest/dismiss, unified mistake links and planned follow-up acceptance.
  Source/evidence: [AnswerReviewer.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/AnswerReviewer.tsx>), [answer-review-contract.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/answer-review-contract.test.mjs>).


- [ ] **VERTEX:10.06 · PARTIAL_LOCAL** — Keep AI marks distinct from verified marks.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify evidence-linked criteria and original/revised answers; finish feedback contest/dismiss, unified mistake links and planned follow-up acceptance.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [persistence-recovery.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/persistence-recovery.spec.ts>).


- [ ] **VERTEX:10.07 · PARTIAL_LOCAL** — Let students revise while retaining the original attempt.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify evidence-linked criteria and original/revised answers; finish feedback contest/dismiss, unified mistake links and planned follow-up acceptance.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [persistence-recovery.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/persistence-recovery.spec.ts>).


- [ ] **VERTEX:10.08 · OPEN** — Compare revisions without implying that wording changes prove understanding.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify evidence-linked criteria and original/revised answers; finish feedback contest/dismiss, unified mistake links and planned follow-up acceptance.


- [ ] **VERTEX:10.09 · OPEN** — Offer targeted practice from supported error categories.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify evidence-linked criteria and original/revised answers; finish feedback contest/dismiss, unified mistake links and planned follow-up acceptance.


- [ ] **VERTEX:10.10 · OPEN** — Save useful mistakes into a unified review collection.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify evidence-linked criteria and original/revised answers; finish feedback contest/dismiss, unified mistake links and planned follow-up acceptance.


- [ ] **VERTEX:10.11 · OPEN** — Store the correction, source, related attempts and next review date.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify evidence-linked criteria and original/revised answers; finish feedback contest/dismiss, unified mistake links and planned follow-up acceptance.


- [ ] **VERTEX:10.12 · OPEN** — Allow students to contest or dismiss inaccurate feedback.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify evidence-linked criteria and original/revised answers; finish feedback contest/dismiss, unified mistake links and planned follow-up acceptance.


- [ ] **VERTEX:10.13 · PARTIAL_LOCAL** — Avoid treating an AI-inferred misconception as a confirmed diagnosis.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify evidence-linked criteria and original/revised answers; finish feedback contest/dismiss, unified mistake links and planned follow-up acceptance.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [persistence-recovery.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/persistence-recovery.spec.ts>).


- [ ] **VERTEX:10.14 · PARTIAL_LOCAL** — Connect resolved mistakes to later independent attempts.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify evidence-linked criteria and original/revised answers; finish feedback contest/dismiss, unified mistake links and planned follow-up acceptance.
  Source/evidence: [learning-journey.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/learning-journey.test.mjs>).


- [ ] **VERTEX:10.15 · PARTIAL_LOCAL** — Verify history and exports preserve the distinction between suggestion and confirmation.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify evidence-linked criteria and original/revised answers; finish feedback contest/dismiss, unified mistake links and planned follow-up acceptance.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [persistence-recovery.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/persistence-recovery.spec.ts>).


## VertexED — Paper Maker and Exam Prep

- [ ] **VERTEX:11.01 · PARTIAL_LOCAL** — Capture board, qualification, level, subject and component accurately.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Make syllabus scope explicit; independently check generated solutions and mark schemes; verify review-to-topic/planner handoffs and export layouts.
  Source/evidence: [paperLinkContext.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/paperLinkContext.mjs>), [paper-link-context.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/paper-link-context.test.mjs>), [PaperMaker.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/PaperMaker.tsx>).


- [ ] **VERTEX:11.02 · OPEN** — Make syllabus scope explicit.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Make syllabus scope explicit; independently check generated solutions and mark schemes; verify review-to-topic/planner handoffs and export layouts.


- [ ] **VERTEX:11.03 · PARTIAL_LOCAL** — Distinguish generated practice from official past papers.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Make syllabus scope explicit; independently check generated solutions and mark schemes; verify review-to-topic/planner handoffs and export layouts.
  Source/evidence: [PaperMaker.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/PaperMaker.tsx>), [features.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/content/features.ts>).


- [ ] **VERTEX:11.04 · PARTIAL_LOCAL** — Validate total marks, timing and question numbering.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Make syllabus scope explicit; independently check generated solutions and mark schemes; verify review-to-topic/planner handoffs and export layouts.
  Source/evidence: [paperValidation.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_lib/paperValidation.js>), [learningArtifactFallbacks.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_lib/learningArtifactFallbacks.js>), [PaperMaker.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/PaperMaker.tsx>), [paper-validation.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/paper-validation.test.mjs>), [focused-browser.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261118/focused-browser.json>).


- [ ] **VERTEX:11.05 · PARTIAL_LOCAL** — Check question variety and duplication.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Make syllabus scope explicit; independently check generated solutions and mark schemes; verify review-to-topic/planner handoffs and export layouts.
  Source/evidence: [learningArtifactFallbacks.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_lib/learningArtifactFallbacks.js>), [paper-validation.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/paper-validation.test.mjs>).


- [ ] **VERTEX:11.06 · PARTIAL_LOCAL** — Verify diagrams, units, assumptions and numerical solutions.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Make syllabus scope explicit; independently check generated solutions and mark schemes; verify review-to-topic/planner handoffs and export layouts.
  Source/evidence: [learningArtifactFallbacks.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_lib/learningArtifactFallbacks.js>), [paper-validation.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/paper-validation.test.mjs>).


- [ ] **VERTEX:11.07 · OPEN** — Review mark schemes independently.
  Priority: Unassigned; owner: Independent reviewer / owner.
  Source note / next action: Make syllabus scope explicit; independently check generated solutions and mark schemes; verify review-to-topic/planner handoffs and export layouts.


- [ ] **VERTEX:11.08 · IMPLEMENTED_LOCAL** — Avoid claiming full-paper fidelity without evidence.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Make syllabus scope explicit; independently check generated solutions and mark schemes; verify review-to-topic/planner handoffs and export layouts.
  Source/evidence: [PaperMaker.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/PaperMaker.tsx>), [paper-visual-accepted.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261118/paper-visual-accepted.json>).


- [ ] **VERTEX:11.09 · PARTIAL_LOCAL** — Save paper configuration and exact generated version.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Make syllabus scope explicit; independently check generated solutions and mark schemes; verify review-to-topic/planner handoffs and export layouts.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [persistence-recovery.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/persistence-recovery.spec.ts>).


- [ ] **VERTEX:11.10 · PARTIAL_LOCAL** — Support timed attempts with reliable interruption handling.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Make syllabus scope explicit; independently check generated solutions and mark schemes; verify review-to-topic/planner handoffs and export layouts.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [persistence-recovery.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/persistence-recovery.spec.ts>).


- [ ] **VERTEX:11.11 · PARTIAL_LOCAL** — Keep answers hidden until the appropriate review stage.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Make syllabus scope explicit; independently check generated solutions and mark schemes; verify review-to-topic/planner handoffs and export layouts.
  Source/evidence: [PaperMaker.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/PaperMaker.tsx>), [paper-maker-answer-boundary.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/paper-maker-answer-boundary.test.mjs>).


- [ ] **VERTEX:11.12 · PARTIAL_LOCAL** — Save responses and working throughout the attempt.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Make syllabus scope explicit; independently check generated solutions and mark schemes; verify review-to-topic/planner handoffs and export layouts.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [persistence-recovery.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/persistence-recovery.spec.ts>).


- [ ] **VERTEX:11.13 · PARTIAL_LOCAL** — Provide an accessible print/export layout.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Make syllabus scope explicit; independently check generated solutions and mark schemes; verify review-to-topic/planner handoffs and export layouts.
  Source/evidence: [PaperMaker.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/PaperMaker.tsx>), [pdfTextExport.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/pdfTextExport.ts>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>).


- [ ] **VERTEX:11.14 · OPEN** — Connect review results to relevant topics and planned follow-up.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Make syllabus scope explicit; independently check generated solutions and mark schemes; verify review-to-topic/planner handoffs and export layouts.


- [ ] **VERTEX:11.15 · IMPLEMENTED_LOCAL** — Distinguish practice scores from predicted exam grades.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Make syllabus scope explicit; independently check generated solutions and mark schemes; verify review-to-topic/planner handoffs and export layouts.
  Source/evidence: [PaperMaker.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/PaperMaker.tsx>), [MockExamMode.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/MockExamMode.tsx>).


- [ ] **VERTEX:11.16 · PARTIAL_LOCAL** — Verify the whole setup → attempt → review → retry journey.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Make syllabus scope explicit; independently check generated solutions and mark schemes; verify review-to-topic/planner handoffs and export layouts.
  Source/evidence: [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [persistence-recovery.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/persistence-recovery.spec.ts>).


## VertexED — Planner and Study Zone

- [ ] **VERTEX:12.01 · PARTIAL_LOCAL** — Keep manual task creation fully functional without AI.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [PlannerView.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/features/study-calendar/PlannerView.tsx>), [planner-tasks.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/planner-tasks.test.mjs>), [auth-return.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/auth-return.spec.ts>).


- [ ] **VERTEX:12.02 · PARTIAL_LOCAL** — Make date, start time and duration clear.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [planner-tasks.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/planner-tasks.test.mjs>), [starter-plan-schedule.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/starter-plan-schedule.test.mjs>).


- [ ] **VERTEX:12.03 · PARTIAL_LOCAL** — Detect overlaps and explain available choices.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [planner-tasks.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/planner-tasks.test.mjs>), [calendar-import.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/calendar-import.test.mjs>).


- [ ] **VERTEX:12.04 · PARTIAL_LOCAL** — Support editing, completion, deletion and rescheduling.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [PlannerView.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/features/study-calendar/PlannerView.tsx>), [planner-tasks.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/planner-tasks.test.mjs>).


- [ ] **VERTEX:12.05 · PARTIAL_LOCAL** — Preserve task identity across edits.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [planner-tasks.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/planner-tasks.test.mjs>).


- [ ] **VERTEX:12.06 · PARTIAL_LOCAL** — Link tasks to actual notes, topics, papers or reviews.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [PlannerView.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/features/study-calendar/PlannerView.tsx>).


- [ ] **VERTEX:12.07 · IMPLEMENTED_LOCAL** — Let students preview AI suggestions before applying them.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [PlannerView.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/features/study-calendar/PlannerView.tsx>), [auth-return.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/auth-return.spec.ts>), [browser-context-filters-corrected.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/browser-context-filters-corrected.json>).


- [ ] **VERTEX:12.08 · PARTIAL_LOCAL** — Avoid silently replacing manually planned work.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [PlannerView.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/features/study-calendar/PlannerView.tsx>), [planner-replace-integrity.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/planner-replace-integrity.test.mjs>).


- [ ] **VERTEX:12.09 · PARTIAL_LOCAL** — Handle missed sessions with editable recovery suggestions.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [PlannerView.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/features/study-calendar/PlannerView.tsx>), [planner-tasks.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/planner-tasks.test.mjs>).


- [ ] **VERTEX:12.10 · PARTIAL_LOCAL** — Verify timezone and daylight-saving behavior.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [starterPlanSchedule.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/starterPlanSchedule.mjs>), [starter-plan-schedule.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/starter-plan-schedule.test.mjs>).


- [ ] **VERTEX:12.11 · PARTIAL_LOCAL** — Review calendar imports before committing them.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [CalendarImport.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/features/study-calendar/components/CalendarImport.tsx>), [learning-os.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/learning-os.spec.ts>).


- [ ] **VERTEX:12.12 · PARTIAL_LOCAL** — Show actual imported, duplicate and conflicting event counts.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [calendar-import.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/calendar-import.test.mjs>).


- [ ] **VERTEX:12.13 · IMPLEMENTED_LOCAL** — Keep Google sign-in separate from calendar-connection claims.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [CalendarImport.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/features/study-calendar/components/CalendarImport.tsx>), [CalendarExport.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/features/study-calendar/components/CalendarExport.tsx>).


- [ ] **VERTEX:12.14 · PARTIAL_LOCAL** — Tie focus timers to a chosen task.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [focus-session.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/focus-session.spec.ts>).


- [ ] **VERTEX:12.15 · PARTIAL_LOCAL** — Verify pause, resume, refresh, background and sleep behavior.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [focus-session.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/focus-session.spec.ts>).


- [ ] **VERTEX:12.16 · PARTIAL_LOCAL** — Avoid counting idle or interrupted time as completed study without qualification.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [focus-session.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/focus-session.spec.ts>).


- [ ] **VERTEX:12.17 · PARTIAL_LOCAL** — Finish sessions with a brief outcome and next action.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [focus-session.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/focus-session.spec.ts>).


- [ ] **VERTEX:12.18 · PARTIAL_LOCAL** — Reflect confirmed completion in the planner and dashboard.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Verify calendar conflict/import counts, timezone/device sleep, task completion and actual cloud reconciliation without silently completing tasks.
  Source/evidence: [today-plan-dashboard-runtime.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/today-plan-dashboard-runtime.test.mjs>).


## VertexED — Content, Hive and course coverage

- [x] **VERTEX:13.01 · DECIDED** — Choose a narrow, useful launch curriculum.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Retain the recorded owner decision; reassess only if scope changes.


- [ ] **VERTEX:13.02 · OPEN** — Create versioned syllabus maps for it.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.


- [ ] **VERTEX:13.03 · OPEN** — Define the denominator before displaying coverage percentages.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.


- [ ] **VERTEX:13.04 · OPEN** — Map lessons and questions to specific syllabus objectives.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.


- [ ] **VERTEX:13.05 · OPEN** — Distinguish qualification, board, tier and component.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.


- [ ] **VERTEX:13.06 · OPEN** — Identify missing prerequisites and teaching gaps.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.


- [ ] **VERTEX:13.07 · OPEN** — Complete worked examples and independent practice for launch topics.
  Priority: Unassigned; owner: Independent reviewer / owner.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.


- [ ] **VERTEX:13.08 · OPEN** — Independently review answers, explanations and misconceptions.
  Priority: Unassigned; owner: Independent reviewer / owner.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.


- [ ] **VERTEX:13.09 · OPEN** — Review diagrams and mathematical accessibility.
  Priority: Unassigned; owner: Independent reviewer / owner.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.


- [ ] **VERTEX:13.10 · OPEN** — Record sources, licences and permitted uses.
  Priority: Unassigned; owner: Independent reviewer / owner.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.


- [ ] **VERTEX:13.11 · OPEN** — Approve exact content hashes.
  Priority: Unassigned; owner: Independent reviewer / owner.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.


- [ ] **VERTEX:13.12 · PARTIAL_LOCAL** — Keep held content out of public assets, retrieval and offline downloads.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.
  Source/evidence: [publication-final.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/publication-final.json>), [content-review-boundary.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/content-review-boundary.spec.ts>), [offline-publication.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/offline-publication.spec.ts>).


- [ ] **VERTEX:13.13 · PARTIAL_LOCAL** — Verify edits or revoked approvals remove publication eligibility.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.
  Source/evidence: [content-publication-boundary.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/content-publication-boundary.test.mjs>), [study-guide-publication.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/study-guide-publication.test.mjs>).


- [ ] **VERTEX:13.14 · PARTIAL_LOCAL** — Show useful availability states in course navigation.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.
  Source/evidence: [publication-final.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/publication-final.json>), [content-review-boundary.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/content-review-boundary.spec.ts>), [offline-publication.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/offline-publication.spec.ts>).


- [ ] **VERTEX:13.15 · PARTIAL_LOCAL** — Make Hive relationships educationally meaningful and navigable.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.
  Source/evidence: [hive-shortlist.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/hive-shortlist.spec.ts>).


- [ ] **VERTEX:13.16 · OPEN** — Provide a readable alternative to graph navigation.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.


- [ ] **VERTEX:13.17 · OPEN** — Resolve legacy review flags individually rather than hiding them.
  Priority: Unassigned; owner: Independent reviewer / owner.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.


- [ ] **VERTEX:13.18 · PARTIAL_LOCAL** — Build or improve the reviewer workflow for approving and returning content.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Choose one bounded rights-cleared slice; resolve 53 held-guide flags and 40 course gaps individually, then approve exact hashes independently.
  Source/evidence: [INDEPENDENT_QUESTION_REVIEW.md](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/INDEPENDENT_QUESTION_REVIEW.md>).


## VertexED — Saved work, search and cross-tool handoffs

- [ ] **VERTEX:14.01 · PARTIAL_LOCAL** — Use consistent artifact titles, types and timestamps.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise all artifact types, account switches, removal and duplicate handoffs; verify course/topic/source context and unfinished-state labels.
  Source/evidence: [SavedWorkList.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/SavedWorkList.tsx>).


- [ ] **VERTEX:14.02 · PARTIAL_LOCAL** — Make unfinished work easy to identify.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise all artifact types, account switches, removal and duplicate handoffs; verify course/topic/source context and unfinished-state labels.
  Source/evidence: [savedWorkMetadata.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/savedWorkMetadata.mjs>), [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>), [browser-context-filters-corrected.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/browser-context-filters-corrected.json>).


- [ ] **VERTEX:14.03 · PARTIAL_LOCAL** — Search across supported saved artifacts with clear scope.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise all artifact types, account switches, removal and duplicate handoffs; verify course/topic/source context and unfinished-state labels.
  Source/evidence: [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>).


- [ ] **VERTEX:14.04 · PARTIAL_LOCAL** — Filter by course, topic, artifact type and completion state.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise all artifact types, account switches, removal and duplicate handoffs; verify course/topic/source context and unfinished-state labels.
  Source/evidence: [savedWorkMetadata.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/savedWorkMetadata.mjs>), [SavedWork.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/SavedWork.tsx>), [filter-saved-work.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/filter-saved-work.test.mjs>), [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>), [browser-context-filters-corrected.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/browser-context-filters-corrected.json>).


- [ ] **VERTEX:14.05 · PARTIAL_LOCAL** — Distinguish no results from failed loading.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise all artifact types, account switches, removal and duplicate handoffs; verify course/topic/source context and unfinished-state labels.
  Source/evidence: [SavedWork.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/SavedWork.tsx>), [useStudyArtifactCollection.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/hooks/useStudyArtifactCollection.ts>).


- [ ] **VERTEX:14.06 · IMPLEMENTED_LOCAL** — Preserve search and filter state on return.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise all artifact types, account switches, removal and duplicate handoffs; verify course/topic/source context and unfinished-state labels.
  Source/evidence: [SavedWork.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/SavedWork.tsx>), [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>), [browser-context-filters-corrected.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/browser-context-filters-corrected.json>).


- [ ] **VERTEX:14.07 · PARTIAL_LOCAL** — Open the exact saved attempt or document.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise all artifact types, account switches, removal and duplicate handoffs; verify course/topic/source context and unfinished-state labels.
  Source/evidence: [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>).


- [ ] **VERTEX:14.08 · PARTIAL_LOCAL** — Carry topic/source context when switching tools.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise all artifact types, account switches, removal and duplicate handoffs; verify course/topic/source context and unfinished-state labels.
  Source/evidence: [paper-link-context.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/paper-link-context.test.mjs>), [chat-handoff-storage.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/chat-handoff-storage.test.mjs>).


- [ ] **VERTEX:14.09 · PARTIAL_LOCAL** — Link derived artifacts to their originals.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise all artifact types, account switches, removal and duplicate handoffs; verify course/topic/source context and unfinished-state labels.
  Source/evidence: [notebook.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/notebook.ts>), [editableQuiz.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/editableQuiz.mjs>).


- [ ] **VERTEX:14.10 · PARTIAL_LOCAL** — Prevent handoffs from generating duplicate saved copies.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise all artifact types, account switches, removal and duplicate handoffs; verify course/topic/source context and unfinished-state labels.
  Source/evidence: [chat-handoff-storage.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/chat-handoff-storage.test.mjs>), [first-session-handoff.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/first-session-handoff.test.mjs>).


- [ ] **VERTEX:14.11 · PARTIAL_LOCAL** — Make deletion and restoration behavior explicit.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise all artifact types, account switches, removal and duplicate handoffs; verify course/topic/source context and unfinished-state labels.
  Source/evidence: [SavedWorkList.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/SavedWorkList.tsx>), [StudyNotebook.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/StudyNotebook.tsx>).


- [ ] **VERTEX:14.12 · PARTIAL_LOCAL** — Handle missing or deleted linked artifacts gracefully.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise all artifact types, account switches, removal and duplicate handoffs; verify course/topic/source context and unfinished-state labels.
  Source/evidence: [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>).


- [ ] **VERTEX:14.13 · PARTIAL_LOCAL** — Verify account changes clear private search results and caches.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Exercise all artifact types, account switches, removal and duplicate handoffs; verify course/topic/source context and unfinished-state labels.
  Source/evidence: [useStudyArtifactCollection.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/hooks/useStudyArtifactCollection.ts>), [SavedWork.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/SavedWork.tsx>), [saved-material-search.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/saved-material-search.test.mjs>).


## VertexED — Shared UI and accessibility

- [ ] **VERTEX:15.01 · PARTIAL_LOCAL** — Keep white paper, deep blue ink and cobalt actions.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [DESIGN.md](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/brand/DESIGN.md>), [visual-checklist-20261117.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/evidence/visual-checklist-20261117.json>).


- [ ] **VERTEX:15.02 · PARTIAL_LOCAL** — Preserve the existing logo and revision trace.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [DESIGN.md](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/brand/DESIGN.md>), [SiteLayout.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/layout/SiteLayout.tsx>), [visual-checklist-20261117.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/evidence/visual-checklist-20261117.json>).


- [ ] **VERTEX:15.03 · PARTIAL_LOCAL** — Use opaque reading/editing surfaces.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [beta-access.css](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/styles/beta-access.css>), [visual-checklist-20261117.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/evidence/visual-checklist-20261117.json>).


- [ ] **VERTEX:15.04 · PARTIAL_LOCAL** — Limit glass to suitable navigation and bounded panels.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [DESIGN.md](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/brand/DESIGN.md>), [beta-access.css](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/styles/beta-access.css>), [visual-checklist-20261117.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/evidence/visual-checklist-20261117.json>).


- [ ] **VERTEX:15.05 · PARTIAL_LOCAL** — Consolidate inconsistent spacing, radii and button variants.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [UI_COMPLETION_2026-11-18.md](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/UI_COMPLETION_2026-11-18.md>), [DESIGN.md](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/brand/DESIGN.md>).


- [ ] **VERTEX:15.06 · PARTIAL_LOCAL** — Give each screen a clear primary action.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [UI_REFINEMENT_2026-11-18.md](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/UI_REFINEMENT_2026-11-18.md>), [UI_COMPLETION_2026-11-18.md](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/UI_COMPLETION_2026-11-18.md>).


- [ ] **VERTEX:15.07 · PARTIAL_LOCAL** — Reduce unnecessary cards and competing dashboard widgets.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [UI_REFINEMENT_2026-11-18.md](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/UI_REFINEMENT_2026-11-18.md>).


- [ ] **VERTEX:15.08 · OPEN** — Standardize loading, empty, error, denied and recovery states.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.


- [ ] **VERTEX:15.09 · OPEN** — Standardize saved/local/pending/conflict messages.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.


- [ ] **VERTEX:15.10 · PARTIAL_LOCAL** — Keep labels visible rather than relying on placeholders.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [SavedWork.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/SavedWork.tsx>), [TutorContextControls.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/components/chat/TutorContextControls.tsx>), [PaperMaker.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/PaperMaker.tsx>), [AnswerReviewer.tsx](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/pages/AnswerReviewer.tsx>).


- [ ] **VERTEX:15.11 · PARTIAL_LOCAL** — Make long equations, tables and source excerpts usable on narrow screens.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [math-rendering.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/math-rendering.spec.ts>), [ai-notebook-integrity.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/ai-notebook-integrity.spec.ts>).


- [ ] **VERTEX:15.12 · PARTIAL_LOCAL** — Ensure fixed navigation and Apex do not obscure content.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [local-accessibility.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/local-accessibility.spec.ts>), [modal-focus.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/modal-focus.spec.ts>), [focus-session.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/focus-session.spec.ts>), [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>).


- [ ] **VERTEX:15.13 · OPEN** — Verify mobile keyboard behavior for answer and note editors.
  Priority: Unassigned; owner: Independent reviewer / owner.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.


- [ ] **VERTEX:15.14 · PARTIAL_LOCAL** — Support keyboard-only navigation and visible focus.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [local-accessibility.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/local-accessibility.spec.ts>), [modal-focus.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/modal-focus.spec.ts>), [focus-session.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/focus-session.spec.ts>), [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>).


- [ ] **VERTEX:15.15 · PARTIAL_LOCAL** — Verify modal focus trapping and restoration.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [local-accessibility.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/local-accessibility.spec.ts>), [modal-focus.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/modal-focus.spec.ts>), [focus-session.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/focus-session.spec.ts>), [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>).


- [ ] **VERTEX:15.16 · OPEN** — Announce important asynchronous results accessibly.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.


- [ ] **VERTEX:15.17 · PARTIAL_LOCAL** — Check text zoom, contrast and touch targets.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [local-accessibility.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/local-accessibility.spec.ts>), [modal-focus.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/modal-focus.spec.ts>), [focus-session.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/focus-session.spec.ts>), [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>).


- [ ] **VERTEX:15.18 · PARTIAL_LOCAL** — Respect reduced motion and provide transparency fallbacks.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [local-accessibility.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/local-accessibility.spec.ts>), [modal-focus.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/modal-focus.spec.ts>), [focus-session.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/focus-session.spec.ts>), [saved-work-search.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/saved-work-search.spec.ts>).


- [ ] **VERTEX:15.19 · PARTIAL_LOCAL** — Verify Blue and Midnight themes.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [visual-checklist-20261117.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/evidence/visual-checklist-20261117.json>).


- [ ] **VERTEX:15.20 · PARTIAL_LOCAL** — Capture and inspect 1440px, 1024px and 390px layouts.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [visual-checklist-20261117.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/evidence/visual-checklist-20261117.json>).


- [x] **VERTEX:15.21 · VERIFIED_LOCAL** — Perform a correction pass after visual inspection.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [visual-checklist-20261117.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/evidence/visual-checklist-20261117.json>).


- [x] **VERTEX:15.22 · VERIFIED_LOCAL** — Run copy lint and report unresolved legacy findings honestly.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete state/label/live-announcement consistency and physical-device keyboard, screen-reader, zoom and contrast acceptance across routes.
  Source/evidence: [ci-final.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-final.log>).


## VertexED — Reliability, privacy and operations

- [ ] **VERTEX:16.01 · PARTIAL_LOCAL** — Verify signup, confirmation, login, logout and password recovery.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.
  Source/evidence: [beta-access.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/beta-access.spec.ts>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [focus-session.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/focus-session.spec.ts>).


- [ ] **VERTEX:16.02 · PARTIAL_LOCAL** — Verify approved, pending, rejected and revoked accounts.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.
  Source/evidence: [beta-access.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/beta-access.spec.ts>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [focus-session.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/focus-session.spec.ts>).


- [ ] **VERTEX:16.03 · OPEN** — Verify Google OAuth and account linking.
  Priority: Unassigned; owner: Deployment / data owner plus engineering.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.


- [ ] **VERTEX:16.04 · OPEN** — Confirm hosted callback configuration.
  Priority: Unassigned; owner: Deployment / data owner plus engineering.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.


- [ ] **VERTEX:16.05 · PARTIAL_LOCAL** — Verify server-side authorization for every private API.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.
  Source/evidence: [routes.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_lib/routes.js>), [api-membership-boundary.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/api-membership-boundary.test.mjs>), [api-access-inventory.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261118/api-access-inventory.json>), [ci-accepted.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261118/ci-accepted.log>).


- [ ] **VERTEX:16.06 · PARTIAL_LOCAL** — Test cross-account data isolation.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.
  Source/evidence: [database-metadata-final.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/database-metadata-final.json>), [ci-final.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-final.log>).


- [ ] **VERTEX:16.07 · PARTIAL_LOCAL** — Confirm local data does not leak after logout or account switching.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.
  Source/evidence: [beta-access.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/beta-access.spec.ts>), [authenticated-student-golden.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/authenticated-student-golden.spec.ts>), [focus-session.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/focus-session.spec.ts>).


- [ ] **VERTEX:16.08 · PARTIAL_LOCAL** — Exercise account export and deletion end to end.
  Priority: Unassigned; owner: Deployment / data owner plus engineering.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.
  Source/evidence: [accountExport.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/api/_lib/accountExport.js>), [account-export-runtime.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/account-export-runtime.test.mjs>), [account-deletion-runtime.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/account-deletion-runtime.test.mjs>).


- [ ] **VERTEX:16.09 · OPEN** — Make retention and deletion behavior match the privacy copy.
  Priority: Unassigned; owner: Deployment / data owner plus engineering.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.


- [ ] **VERTEX:16.10 · PARTIAL_LOCAL** — Test offline scope and reconnection.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.
  Source/evidence: [offline-publication.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/offline-publication.spec.ts>).


- [ ] **VERTEX:16.11 · PARTIAL_LOCAL** — Confirm service-worker updates do not strand students on stale builds.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.
  Source/evidence: [offline-update.spec.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/e2e/offline-update.spec.ts>), [WORK_EXECUTION_2026-11-18.md](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/WORK_EXECUTION_2026-11-18.md>).


- [ ] **VERTEX:16.12 · PARTIAL_LOCAL** — Exercise lost responses, duplicate requests and concurrent writes.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.
  Source/evidence: [durable-learning-client.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-client.test.mjs>), [durable-learning-store.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/durable-learning-store.test.mjs>), [ci-final.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-final.log>).


- [ ] **VERTEX:16.13 · PARTIAL_LOCAL** — Verify rate limits, spending limits and provider failures.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.
  Source/evidence: [ai-usage-api.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/ai-usage-api.test.mjs>), [ai-usage-runtime.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/ai-usage-runtime.test.mjs>), [ai-usage-policy.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/ai-usage-policy.test.mjs>), [ci-final.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-final.log>).


- [ ] **VERTEX:16.14 · PARTIAL_LOCAL** — Keep private content and credentials out of logs.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.
  Source/evidence: [telemetryFields.js](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/contracts/telemetryFields.js>), [monitoring.ts](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/monitoring.ts>), [vendorTelemetryPrivacy.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/src/lib/vendorTelemetryPrivacy.mjs>), [telemetry-privacy.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/telemetry-privacy.test.mjs>), [vendor-telemetry-privacy.test.mjs](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/tests/vendor-telemetry-privacy.test.mjs>), [focused-browser.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261118/focused-browser.json>).


- [ ] **VERTEX:16.15 · OPEN** — Establish useful alerts and an operational owner.
  Priority: Unassigned; owner: Deployment / data owner plus engineering.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.


- [ ] **VERTEX:16.16 · OPEN** — Verify database backup restoration.
  Priority: Unassigned; owner: Deployment / data owner plus engineering.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.


- [ ] **VERTEX:16.17 · OPEN** — Rehearse deployment rollback.
  Priority: Unassigned; owner: Deployment / data owner plus engineering.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.


- [ ] **VERTEX:16.18 · PARTIAL_LOCAL** — Measure actual route performance and slow-network behavior.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.
  Source/evidence: [ci-final.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-final.log>).


- [ ] **VERTEX:16.19 · PARTIAL_LOCAL** — Run required tests against the exact release candidate.
  Priority: Unassigned; owner: Engineering acceptance.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.
  Source/evidence: [ci-final.log](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/ci-final.log>), [candidate-before-build.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/candidate-before-build.json>), [build-manifest.json](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/.tmp/checklist-20261117/build-manifest.json>), [WORK_EXECUTION_2026-11-18.md](</Volumes/PRO-BLADE/Vertex AI/Current Working Checkout/docs/WORK_EXECUTION_2026-11-18.md>).


- [ ] **VERTEX:16.20 · OPEN** — Verify the deployed revision after release.
  Priority: Unassigned; owner: Deployment / data owner plus engineering.
  Source note / next action: Complete real auth/account lifecycle, log/retention, backup restore, rollback, ownership/alerts and exact deployed-revision gates; measure route latency.


## VertexED — Later extensions

- [ ] **VERTEX:17.01 · DEFERRED_LATER** — Optional review reminders with quiet hours and clear preferences.
  Priority: Unassigned; owner: Later scope.
  Source note / next action: Remain outside the selected initial beta until explicitly brought into scope.


- [ ] **VERTEX:17.02 · DEFERRED_LATER** — Teacher feedback with explicit student/teacher permissions.
  Priority: Unassigned; owner: Later scope.
  Source note / next action: Remain outside the selected initial beta until explicitly brought into scope.


- [ ] **VERTEX:17.03 · DEFERRED_LATER** — Revocable sharing with expiry and access visibility.
  Priority: Unassigned; owner: Later scope.
  Source note / next action: Remain outside the selected initial beta until explicitly brought into scope.


- [ ] **VERTEX:17.04 · DEFERRED_LATER** — Collaborative work with defined ownership and conflict handling.
  Priority: Unassigned; owner: Later scope.
  Source note / next action: Remain outside the selected initial beta until explicitly brought into scope.


- [ ] **VERTEX:17.05 · DEFERRED_LATER** — Background calendar sync with narrowly scoped permissions.
  Priority: Unassigned; owner: Later scope.
  Source note / next action: Remain outside the selected initial beta until explicitly brought into scope.


- [ ] **VERTEX:17.06 · DEFERRED_LATER** — Notification deduplication and unsubscribe controls.
  Priority: Unassigned; owner: Later scope.
  Source note / next action: Remain outside the selected initial beta until explicitly brought into scope.


- [ ] **VERTEX:17.07 · DEFERRED_LATER** — Evidence-based progress summaries once sufficient real activity exists.
  Priority: Unassigned; owner: Later scope.
  Source note / next action: Remain outside the selected initial beta until explicitly brought into scope.

