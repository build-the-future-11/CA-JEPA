#!/usr/bin/env python3
"""Publish dated execution evidence while preserving the original checklist snapshot."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/portfolio_execution_20261202'
DOCS = ROOT / 'docs'
R32 = ROOT.parent / 'Research-2026'
sys.path.insert(0, str(ROOT / 'src'))


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def main():
    from ca_jepa.work_ledger import audit_ledger

    snapshots = OUT / 'prior_checklist_snapshot'
    snapshots.mkdir(exist_ok=False)
    master = DOCS / 'ALL_PROJECTS_MEGACHECKLIST_20261202.md'
    structured = DOCS / 'portfolio_20261202/ALL_PROJECTS_MEGACHECKLIST.json'
    for path in [master, structured, DOCS / 'portfolio_20261202/build_checklist.py',
                 DOCS / 'portfolio_20261202/SOURCE_MANIFEST.json',
                 DOCS / 'portfolio_20261202/VALIDATION.json']:
        shutil.copy2(path, snapshots / path.name)

    # Small owning-source receipts are retained, not re-executed or silently promoted.
    cross = OUT / 'owning_source_receipts'
    cross.mkdir(exist_ok=False)
    source_names = [
        'campaigns/20261202/private-qualification/REPORT.md',
        'campaigns/20261202/private-qualification/collected/qualification-run01/TERMINAL.json',
        'campaigns/20261202/identity-discovery/USER_ALIAS_EVIDENCE.json',
        'campaigns/20261202/identity-discovery/REPORT.md',
        'campaigns/20261202/checklist-execution/COLLATZ_KERNEL_VERIFICATION.json',
        'campaigns/20261202/checklist-execution/LEAN_RESTORE_VERIFICATION.json',
        'campaigns/20261202/checklist-execution/REMOTE_RUNTIME_REPAIR_PLAN.json',
    ]
    references = []
    for name in source_names:
        source = R32 / name
        destination = cross / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        if sha(source) != sha(destination):
            raise ValueError('Owning source changed during collection: ' + name)
        references.append({'source': str(source), 'snapshot': str(destination.relative_to(ROOT)),
                           'sha256': sha(destination), 'claim_basis': 'Owning receipt, not a rerun in this chat'})

    tests = ET.parse(OUT / 'qualification_tests.xml').getroot()
    testcases = list(tests.iter('testcase'))
    if len(testcases) != 34 or any(list(t.iter(tag)) for t in testcases for tag in ('failure', 'error', 'skipped')):
        raise ValueError('Focused qualification is incomplete or unsuccessful')
    if len({(t.get('classname'), t.get('name')) for t in testcases}) != 34:
        raise ValueError('Duplicate test identities')
    if 'All checks passed!' not in (OUT / 'lint_final.log').read_text():
        raise ValueError('Missing successful lint receipt')
    preflight = read(OUT / 'OFFICIAL_PREFLIGHT_FINAL.json')
    routes = read(OUT / 'PATH_RECONCILIATION.json')
    area = read(OUT / 'CA_AREA_DECOMPOSITION.json')
    forecast = read(OUT / 'WORLDCASTR_COVERAGE_DIAGNOSTIC.json')
    if preflight['errors'] or len(preflight['cells']) != 36 or len(routes['routes']) != 833:
        raise ValueError('Incomplete preflight or identity route audit')

    # Independently recalculate summaries from retained diagnostic rows.
    errors = []
    skov = [r for r in area['rows'] if r['domain'] == 'SKOV3']
    for field, expected in [('automatic_minus_mask_pp', 7.9303741455078125),
                            ('automatic_minus_supplied_pp', 7.93590478515625)]:
        observed = sum(abs(r[field]) for r in skov) / len(skov)
        if abs(observed - expected) > 1e-10:
            errors.append('Area summary mismatch: ' + field)
    if len(area['rows']) != 136 or len(skov) != 12 or len(forecast['rows']) != 29:
        errors.append('Incomplete diagnostic rows')
    if sum(r['calibration_01']['coverage90'] >= 0.9 for r in forecast['rows']) != 0:
        errors.append('Coverage conclusion mismatch')
    if sum(r['calibration_01']['coverage90'] > r['development_01']['coverage90'] for r in forecast['rows']) != 29:
        errors.append('Coverage direction mismatch')
    for receipt in [area, forecast, routes]:
        for path, expected in receipt['source_hashes'].items():
            if sha(path) != expected:
                errors.append('Diagnostic source drift: ' + path)
    if errors:
        raise ValueError('; '.join(errors))

    report = DOCS / 'PORTFOLIO_EXECUTION_20261202.md'
    report.write_text('''# Portfolio execution — 2 December 2026

**The full portfolio remains incomplete. This pass completed engineering repairs, source recovery, path reconciliation and two development diagnostics. No model was promoted, official neural fit launched, protected study opened, product released or paper submitted.**

The [mega checklist](ALL_PROJECTS_MEGACHECKLIST_20261202.md) retains 5,591 overlapping task/inventory records. They are not distinct projects or independent research obligations. This execution report adds evidence; it does not turn source checkboxes into research completion.

## Completed in this chat

| Work | Actual result | Evidence |
|---|---|---|
| Ledger validation repairs | Empty/malformed ledgers, invalid types and unreadable evidence fail with an audit receipt; an empty ledger cannot certify research completion. | [18 ledger checks within the focused suite](../results/portfolio_execution_20261202/qualification_tests.xml) |
| Official benchmark split validation | Exact six-fold roster enforced; missing/duplicate indices, target contamination, group leakage and incorrect group labels rejected. Preparation verifies both cache and case-manifest hashes. | [16 adapter checks within the focused suite](../results/portfolio_execution_20261202/qualification_tests.xml) |
| Official implementation recovery | 113 OpenSTL and 49 PredFormer files recovered from pinned commits; every selected file verified against Git-blob and SHA-256 identities. | [Recovery receipt](../results/portfolio_execution_20261202/official_sources_attempt02/RECOVERY.json) |
| Official benchmark integrity audit | 162 sources, 62 source cases, six transfer cases, six folds and all 36 planned family/fold/seed identities validated. Zero architecture instantiations or fits. | [Preflight](../results/portfolio_execution_20261202/OFFICIAL_PREFLIGHT_FINAL.json) |
| Project route reconciliation | All 833 Build rows joined by exact group and ID: 622 have a retained current local source route; 211 do not. 108 of 242 absent historical path observations resolved through documented relocations; 134 remain unresolved. | [Route audit](../results/portfolio_execution_20261202/PATH_RECONCILIATION.json) |
| CA-JEPA area decomposition | All 68 cached cases / 136 prefix rows checked. SKOV-3 supplied-area versus reference-mask MAE is 0.016 percentage points; automatic-mask versus reference-mask MAE is 7.930 percentage points. | [Rows and summaries](../results/portfolio_execution_20261202/CA_AREA_DECOMPOSITION.json) |
| WorldCastr interval diagnostic | All 29 origins and three retained seeds checked. Calibration improves coverage at 29/29 origins; 0/29 reaches nominal 90%. | [Rows and summaries](../results/portfolio_execution_20261202/WORLDCASTR_COVERAGE_DIAGNOSTIC.json) |
| Data-owner reply check | No emails returned since November 25 from the three known sender addresses. Alternate senders are outside this search; no new access grant established. No messages sent. | [Search scope](../results/portfolio_execution_20261202/OWNER_REPLY_SEARCH.json) |

The focused suite passed **34 tests, zero skipped**, in 1.89 seconds. Scoped Ruff checks passed. This is not a rerun of the historical 274-test suite and adds no claim about whole-repository coverage. The first source-download attempt failed DNS resolution and an initial lint failure was fixed; both remain in the evidence directory. The hardened ledger audit passed with **103 DONE, 21 OPEN and 28 EXTERNAL**, unchanged.

## Scientific consequences

**CA-JEPA:** the small difference between supplied area and reference-mask area does not explain the automatic estimate deficit. Automatic estimates underestimate the reference mask on 11 of 12 SKOV-3 prefix frames, with one exact match. The area-source convention alone is therefore insufficient as an explanation for these retained cases. No calibration was fitted and no causal mechanism established. Repeated prefixes and frames are not independent biological units. Keep the numerical default; automatic or hybrid promotion is unsupported.

**WorldCastr:** calibrated coverage declines across chronological thirds from 66.27% to 47.06% to 37.52%; the best individual origin reaches 79.27%. Full-canvas and neural-off retained scores are identical. This is a descriptive recomputation of exposed scores, not a fresh raw-draw replay, a mechanism diagnosis, or prospective confirmation. The improvement from calibration does not establish nominal coverage or neural value.

**Identity:** path restoration is not scientific validation or proof that similarly named projects are the same. A missing old route is not proof that a project never existed. No current unique-project total or exact 512 roster was manufactured.

## New owning-project receipts reconciled

Research-2026's separate work supplies two updates that supersede stale checklist notes:

- **APEM = APEN** was explicitly resolved by the user's earlier answer. [Retained original-message evidence](../results/portfolio_execution_20261202/owning_source_receipts/campaigns/20261202/identity-discovery/USER_ALIAS_EVIDENCE.json). FIM authority, the 512 membership and current top-24 ordering remain unresolved.
- **115 finite Collatz statements passed the Lean kernel**: 42 new descent statements and 73 retained statements; the false-proposition negative control was rejected. This is not universal Collatz convergence or a novelty result. [Owning verification receipt](../results/portfolio_execution_20261202/owning_source_receipts/campaigns/20261202/checklist-execution/COLLATZ_KERNEL_VERIFICATION.json). This chat did not rerun Lean.
- The private Research-2026 qualification attempt failed before launching any test child because its selected runtime lacked Torch. Thus the 20 planner and 24 neural/decoder checks remain unrun in that attempt. The failed attempt and stopped/private worker state were retained. [Owning report](../results/portfolio_execution_20261202/owning_source_receipts/campaigns/20261202/private-qualification/REPORT.md). This chat observed the worker as stopped/private and did not start it or upload anything.

The Research-2026 chat is handling a concrete runtime-repair plan; its latest receipt records an automatic approval rejection in that chat. No duplicate worker launch or attempt to bypass that decision occurred here. The portfolio remains **0/32 research-complete** in the inspected owning records.

## Work that remains genuinely open

| Dependency | Why it prevents completion | Concrete next action |
|---|---|---|
| Official video benchmark capacity | About 754 MB free was observed at preflight; the SimVP checkpoint lower bound alone is 2.13 GB, excluding other weights, PredFormer, optimizer and environment. Six runtime packages are absent; no architecture resource measurement exists. | Supply an adequate durable destination; construct an isolated compatible environment, qualify the actual architecture and runner, then execute all 36 fits with failures retained. |
| Local neural admission | Free plus speculative memory was below 512 MiB and pageouts increased during the registered check. | Reassess on an admitted worker; do not disable the resource guard. |
| CA-JEPA scientific contract | Exact assay, treatments, laboratory, horizon, input/review contract and empirical parent-level pilot variation are missing. | Resolve the pending assay/input question, then freeze the appropriate comparator and justified power plan before confirmation outcomes. |
| Independent data and custody | No admitted untouched cohort, authoritative parent mappings, independent reviewer or independent outcome custodian has been established. | Obtain actual data-owner access, rights and custody; complete admission and independent review before running confirmation. |
| Research-2026 | Compatible remote runtime and full raw PDE custody/replay remain open; Lean's finite proof pass is narrower than research completion. | Continue the owning repair workflow and artifact recovery, preserving the failed attempt. |
| Portfolio identity and product work | 512 membership, ranking, source authority and many exact release scopes remain unestablished; numerous historical product gates need current owning-source evidence. | Resolve individual authorities and acceptance contracts rather than closing records by title/count alone. |
| Future forecast outcomes | Forecast settlement requires actual outcomes; December 7/15 bounds recorded in the source are later than this report. | Settle only when the corresponding outcomes are actually released; do not invent future scores. |

Storage destination and CA-JEPA assay/input questions remain pending. No independent reviewer, data access, user choice or future observation was fabricated to clear a gate.

## Durable handoff

The [execution overlay](../results/portfolio_execution_20261202/EXECUTION_OVERLAY.json) records completed substeps separately from open parent obligations. The [dated CA-JEPA ledger](PROJECT_MEGACHECKLIST_20261202.json) preserves all 152 IDs and statuses while updating C14, E12 and H01 progress. Historical December 1 files remain intact.

The original consolidated checklist and its source manifest are retained under [prior_checklist_snapshot](../results/portfolio_execution_20261202/prior_checklist_snapshot/). Current source snapshots and the execution manifest bind this pass. A same-volume evidence bundle is a portable local handoff, **not an independent backup or custody service**.
''')

    current = read(DOCS / 'PROJECT_MEGACHECKLIST_20261201.json')
    current.update(date='2026-12-02', predecessor='docs/PROJECT_MEGACHECKLIST_20261201.json',
                   predecessor_sha256=sha(DOCS / 'PROJECT_MEGACHECKLIST_20261201.json'))
    progress = {
        'C14': '162 pinned official files recovered and verified. All six folds and 36 fit identities passed integrity preflight. Zero official fits; dependencies, actual architecture/runner qualification and adequate retained-artifact storage remain open.',
        'E12': '136 prefix rows decomposed across 68 cached cases. SKOV-3 supplied versus reference-mask MAE is 0.015956 pp, versus 7.930374 pp automatic versus reference-mask MAE. Area-source convention does not explain the large retained deficit. No calibration fit, independent validation or acceptable-error gate passed.',
        'H01': 'December 2 search since November 25 returned no emails from the three known sender addresses. Alternate senders remain outside the search; no access grant inferred and no email sent.',
    }
    for row in current['items']:
        if row['id'] in progress:
            row['progress'] = progress[row['id']]
            row['evidence'] = 'docs/PORTFOLIO_EXECUTION_20261202.md'
    if dict(Counter(r['status'] for r in current['items'])) != current['counts']:
        raise ValueError('Status count drift')
    write(DOCS / 'PROJECT_MEGACHECKLIST_20261202.json', current)
    audit = audit_ledger(current, ROOT)
    write(OUT / 'CURRENT_CA_LEDGER_AUDIT.json', audit)
    if audit['status'] != 'passed':
        raise ValueError('Current work ledger failed audit')

    completed = [
        ('EXEC-01', 'Harden ledger validation', ['CA:I01'], 'qualification_tests.xml'),
        ('EXEC-02', 'Enforce complete benchmark folds and case identity hashes', ['CA:C14'], 'qualification_tests.xml'),
        ('EXEC-03', 'Recover pinned official runtime source subset', ['CA:C14'], 'official_sources_attempt02/RECOVERY.json'),
        ('EXEC-04', 'Verify official source/input/36-cell roster integrity', ['CA:C14'], 'OFFICIAL_PREFLIGHT_FINAL.json'),
        ('EXEC-05', 'Reconcile 833 exact Build identities and documented relocations', ['MASTER:P0-01'], 'PATH_RECONCILIATION.json'),
        ('EXEC-06', 'Decompose retained CA-JEPA area errors', ['CA:E12'], 'CA_AREA_DECOMPOSITION.json'),
        ('EXEC-07', 'Diagnose retained WorldCastr coverage by origin', ['MASTER:P1-01'], 'WORLDCASTR_COVERAGE_DIAGNOSTIC.json'),
        ('EXEC-08', 'Check known data-owner reply routes', ['CA:H01'], 'OWNER_REPLY_SEARCH.json'),
        ('EXEC-09', 'Reconcile current owning receipts without promoting parent tasks', ['MASTER:P0-02'], 'OWNING_SOURCE_MANIFEST.json'),
    ]
    write(OUT / 'OWNING_SOURCE_MANIFEST.json', references)
    overlay = {
        'schema': 'portfolio.execution.v1', 'date_local': '2026-12-02',
        'created_utc': datetime.now(timezone.utc).isoformat(), 'full_request_complete': False,
        'research_2026_complete': 0, 'research_2026_registered': 32,
        'parent_scientific_statuses_promoted': 0, 'ca_status_counts': current['counts'],
        'focused_tests_passed': 34, 'focused_tests_skipped': 0, 'full_suite_rerun': False,
        'official_fits': 0, 'protected_studies': 0, 'releases': 0, 'messages_sent': 0,
        'current_ca_ledger': str(DOCS / 'PROJECT_MEGACHECKLIST_20261202.json'),
        'report': str(report), 'substeps': [
            {'id': ident, 'task': task, 'status': 'DONE_IN_STATED_SCOPE', 'parent_ids': parents,
             'parent_completion_inferred': False, 'evidence': str(OUT / receipt),
             'evidence_sha256': sha(OUT / receipt)} for ident, task, parents, receipt in completed],
        'resolved_aliases': [{'alias': 'APEM', 'canonical': 'APEN',
            'evidence': str(cross / 'campaigns/20261202/identity-discovery/USER_ALIAS_EVIDENCE.json')}],
        'independent_research_confirmation': False,
        'pending_user_inputs': ['Durable artifact storage destination', 'CA-JEPA assay and input/review contract'],
        'owning_source_receipts': references,
    }
    write(OUT / 'EXECUTION_OVERLAY.json', overlay)

    notice = '''## Execution update — 2 December 2026

**Execution advanced; full completion remains open.** [Read the execution report](PORTFOLIO_EXECUTION_20261202.md) and [dated CA-JEPA ledger](PROJECT_MEGACHECKLIST_20261202.json).

34 focused tests passed; 162 official source files and all 36 planned fit identities were verified; 108 historical path observations were resolved through documented relocations. Official fits remain zero. The CA-JEPA and WorldCastr diagnostics preserve adverse results.

APEM = APEN is now resolved from the user's original reply. Research-2026's owning receipt reports 115 finite Lean statements checked; its remote qualification failed before tests launched because Torch was missing. The 512 roster, FIM authority, current ranking, storage, independent data and release gates remain open.

The source-count tables below remain the original consolidation snapshot. Completed substeps and updated evidence live in the [execution overlay](../results/portfolio_execution_20261202/EXECUTION_OVERLAY.json); original parent statuses are preserved. The original snapshot is [retained](../results/portfolio_execution_20261202/prior_checklist_snapshot/ALL_PROJECTS_MEGACHECKLIST_20261202.md).

'''
    write(OUT / 'MASTER_NOTICE.json', {'markdown': notice})
    text = master.read_text().replace('## Start here\n', notice + '## Start here\n', 1)
    text = text.replace('APEM is not assumed to mean APEN.', 'APEM = APEN is resolved by the later original-message evidence linked in the execution update.')
    text = text.replace('Resolve APEM, FIM source authority,', 'Retain the resolved APEM = APEN alias; resolve FIM source authority,')
    master.write_text(text)
    data = read(structured)
    data['execution_overlay'] = str(OUT / 'EXECUTION_OVERLAY.json')
    data['execution_overlay_sha256'] = sha(OUT / 'EXECUTION_OVERLAY.json')
    data['snapshot_note'] = 'Original source rows retained; dated execution overlay supersedes affected progress/alias statements without inferring scientific completion.'
    structured.write_text(json.dumps(data, indent=2) + '\n')

    write(OUT / 'PUBLICATION_CHECKS.json', {
        'status': 'PASS', 'unique_focused_tests': len(testcases), 'no_skips_errors_failures': True,
        'diagnostic_summary_recalculation': 'PASS', 'diagnostic_source_hashes': 'PASS',
        'new_ca_ledger_audit': audit['status'], 'ca_counts_unchanged': True,
        'source_snapshots_preserved': True, 'full_request_complete': False,
    })
    print(json.dumps({'status': 'EVIDENCE_PUBLISHED', 'report': str(report),
                      'completed_scoped_substeps': len(completed), 'full_request_complete': False}, indent=2))


if __name__ == '__main__':
    main()
