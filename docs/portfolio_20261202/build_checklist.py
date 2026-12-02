"""Build a read-only portfolio consolidation from dated local registries."""
from __future__ import annotations

from collections import Counter
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
VOLUME = Path('/Volumes/PRO-BLADE')
AS_OF = '2026-12-02'
SOURCES = {
    'ca': ROOT / 'docs/PROJECT_MEGACHECKLIST_20261201.json',
    'research': VOLUME / 'Research-2026/management/MEGA_CHECKLIST.json',
    'research_matrix': VOLUME / 'Research-2026/campaigns/20261201/mega-execution/CURRENT_PROJECT_MATRIX.json',
    'world': VOLUME / 'Worldcaster/ALL_PROJECTS_MEGA_CHECKLIST_20261201.json',
    'world_legacy': VOLUME / 'Worldcaster/all_projects_20261201/LEGACY_REQUIREMENTS_1614.json',
    'personal': VOLUME / 'Personal Research/MEGA_RESEARCH_CHECKLIST.json',
    'build': VOLUME / 'Build/research_followthrough_20261119_continued/PROJECT_PROGRESS.json',
    'phoenix': VOLUME / 'PROJECT_PHOENIX/2026-11-15/PROJECT_REGISTRY.json',
    'vertex': VOLUME / 'Vertex AI/Current Working Checkout/docs/CHECKLIST_STATUS_2026-11-18_CONTINUATION.json',
    'finance': VOLUME / 'Finance4all/execution_20261118/WORK_LEDGER.json',
    'apps': OUT / 'app_projects.json',
}
SUPPLEMENTS = {
    'ca_current': ROOT / 'results/framework_execution_20261201/TAKEAWAYS.txt',
    'ca_verification': ROOT / 'results/framework_execution_20261201/verification.json',
    'research_current': VOLUME / 'Research-2026/management/STATUS.md',
    'world_current': VOLUME / 'Worldcaster/framework_20261201/HANDOFF.txt',
    'vertex_current': VOLUME / 'Vertex AI/START_HERE.txt',
    'finance_current': VOLUME / 'Finance4all/FOLLOWTHROUGH_REPORT_20261118.md',
    'obscured_current': VOLUME / 'Obscured Records/Website/docs/WORK_COMPLETION_2026-11-18.md',
    'circuit_current': VOLUME / 'seville_circuit/README.md',
    'neurocad_current': VOLUME / 'NeuroCAD/PROJECT_FINISH_CHECKLIST.md',
}

def read(path):
    return json.loads(path.read_text())

def link(path, title=None):
    path = str(path)
    return f'[{title or Path(path).name}](<{path}>)'

def cell(value):
    return str(value if value is not None else 'Unassigned').replace('|', '\\|').replace('\n', ' ')

def as_list(value):
    if value is None or value == '':
        return []
    return value if isinstance(value, list) else [value]

def evidence_paths(value, base):
    result = []
    for item in as_list(value):
        p = item.get('path') if isinstance(item, dict) else item
        if not p:
            continue
        if str(p).startswith(('https://', 'http://')):
            result.append({'path': p, 'exists': None, 'verification': 'not fetched'})
        else:
            full = Path(p) if Path(p).is_absolute() else base / p
            result.append({'path': str(full), 'exists': full.exists(), 'verification': 'path existence only'})
    return result

def save_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')

data = {k: read(v) for k, v in SOURCES.items()}
sources = []
for key, path in {**SOURCES, **SUPPLEMENTS}.items():
    raw = path.read_bytes()
    sources.append({'key': key, 'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest(),
                    'observed_date_local': AS_OF, 'verification': 'source read and hashed; underlying scientific claims not re-executed'})

tasks = []

def add(collection, source_id, title, status, *, project=None, section=None, criterion=None,
        priority=None, owner=None, next_action=None, blocker=None, depends=None, evidence=None,
        base=None, original=None, date=None):
    tasks.append({'id': f'{collection}:{source_id}', 'collection': collection, 'source_id': str(source_id),
                  'project': project, 'section': section, 'task': title, 'source_status': status,
                  'source_date': date, 'priority': priority, 'owner': owner,
                  'completion_criterion': criterion, 'next_action': next_action,
                  'blocker': blocker, 'dependencies': as_list(depends),
                  'evidence': evidence_paths(evidence, base or ROOT),
                  'status_basis': 'inherited source report; not fresh acceptance certification',
                  'original': original})

for t in data['ca']['items']:
    add('CA', t['id'], t['task'], t['status'], project='CA-JEPA', section=t['section'],
        criterion=t.get('completion_criterion'), priority=t.get('priority'), owner=t.get('owner_role'),
        next_action=t.get('next_action'), blocker=t.get('blocked_by'), depends=t.get('depends_on'),
        evidence=t.get('evidence'), original=t, date=data['ca']['date'])

projects = {p['project_id']: p for p in data['research_matrix']['projects']}
for t in data['research']['tasks']:
    p = projects.get(t.get('project_id'))
    add('R32', t['id'], t['title'], t['status'], project=p['name'] if p else 'Shared Research-2026',
        section=t.get('scope'), criterion=t.get('acceptance'), priority=t.get('priority'),
        blocker=t.get('blocker'), depends=t.get('depends_on'), evidence=t.get('evidence'),
        base=VOLUME / 'Research-2026', original=t, date=data['research']['date_local'])

for t in data['world']['items']:
    add('WC', t['id'], t['task'], t['status'], project='WorldCastr', section=t.get('section'),
        criterion=t.get('completion_criterion'), next_action=t.get('assessment'), depends=t.get('depends_on'),
        evidence=t.get('evidence'), base=VOLUME / 'Worldcaster', original=t, date='2026-12-01')

for i, t in enumerate(data['world_legacy']['requirements'], 1):
    add('WC-HIST', f'{i:04d}', t.get('implementation') or t.get('text') or t.get('task') or t.get('requirement') or t.get('title') or str(t),
        t.get('status', 'UNVERIFIED'), project='WorldCastr historical obligations',
        criterion=t.get('acceptance'), evidence=t.get('source'), original=t, date='2026-11-18')

for w in data['personal']['workstreams']:
    for t in w['tasks']:
        add('PR', t['id'], t['action'], t['status'], project=w['title'], section=w['code'],
            criterion=t.get('completion_evidence'), priority=t.get('priority'), owner=t.get('owner'),
            evidence=w.get('source'), original={'workstream_baseline': w['baseline'], **t}, date='2026-12-01')

for i, t in enumerate(data['build']['queue'], 1):
    add('BUILD', f'{i:04d}', t.get('current_next_action') or t.get('next_action') or 'Resolve current project scope',
        t['queue_state'], project=t['title'], section=t['group'], next_action=t.get('current_next_action'),
        evidence=t.get('source_evidence'), original=t, date='2026-11-19')

for i, t in enumerate(data['phoenix']['projects'], 1):
    add('PHOENIX', f'{i:04d}', t.get('next_action') or 'Verify identity and current evidence', t['status'],
        project=t['canonical_name'], section=t.get('record_kind'), priority=t.get('priority'), owner=t.get('owner'),
        blocker=t.get('blockers'), depends=t.get('dependencies'), evidence=t.get('source_links'), original=t, date='2026-11-15')

for s in data['vertex']['sections']:
    for t in s['items']:
        add('VERTEX', t['id'], t['requirement'], t['status'], project='VertexED', section=s['title'],
            owner=t.get('remainingWorkOwner'), next_action=t.get('nextAction'),
            evidence=t.get('evidence'), base=VOLUME / 'Vertex AI/Current Working Checkout', original=t, date='2026-11-18')

for i, area in enumerate(data['finance']['areas'], 1):
    for j, need in enumerate(area.get('needs', []), 1):
        add('FINANCE', f'{i:02d}.{j:02d}', need, 'OPEN', project='Finance4all — ' + area['area'],
            section=area['area'], criterion='Dated acceptance evidence resolves this named requirement.',
            evidence=area.get('report'), base=VOLUME / 'Finance4all', original=area, date='2026-11-18')

apps = data['apps']['projects']
for i, p in enumerate(apps, 1):
    add('APP', f'{i:03d}', 'Bind this app project to its owning source and current task checklist; record aliases or a separate scope.',
        'IDENTITY_REVIEW', project=p['label'], section=p['projectKind'],
        criterion='Canonical source and dated status linked, or explicit collection/archive disposition recorded.',
        evidence=p.get('path'), original=p, date=AS_OF)

folders = []
for p in sorted(VOLUME.iterdir()):
    if p.is_dir() and not p.name.startswith('.'):
        folders.append({'name': p.name, 'path': str(p), 'resolved_path': str(p.resolve()),
                        'is_symlink': p.is_symlink(), 'classification': 'top-level folder; project/collection identity not inferred'})
for i, p in enumerate(folders, 1):
    add('FOLDER', f'{i:03d}', 'Map this folder to the canonical register or classify it as a collection, alias, archive or non-project.',
        'IDENTITY_REVIEW', project=p['name'], criterion='Recorded identity/disposition and current owner/source where applicable.',
        evidence=p['path'], original=p, date=AS_OF)

priority_rows = [
    ('P0-01', 'Resolve the canonical roster and aliases', 'Portfolio owner', 'Explicit project-to-source mapping; the 512 set, top-24 ranking, APEM and FIM authorities are resolved or remain individually flagged.'),
    ('P0-02', 'Preserve and reconcile newer receipts', 'Project maintainers', 'Current state links December 1 updates; old failures, source snapshots and negative results remain retrievable.'),
    ('P0-03', 'Assign owners and bounded next actions', 'Portfolio owner', 'Each active canonical project has a named owner, next deliverable, dependency and justified priority; no invented deadlines.'),
    ('P0-04', 'Establish durable artifact custody', 'Project maintainers', 'Required code, data, raw outputs and checkpoints have verified manifests and adequate authorized storage; missing artifacts are explicit.'),
    ('P0-05', 'Refresh resource admission before launches', 'Execution owner', 'Actual environment, storage, memory, costs and applicable existing authorization are checked for each exact job.'),
    ('P0-06', 'Resolve CA-JEPA assay and input contract', 'Study lead', 'Cell type, treatments, lab, clocks, reviewed/automatic masks, area source and failure policy fixed; comparator and margin-aware power plan justified.'),
    ('P0-07', 'Complete Research-2026 blocked qualification and raw custody', 'Research-2026 maintainer', 'Eight neural bindings have actual numerical checks; full PDE raw/replay coverage and missing Lean environment are resolved with admitted resources.'),
    ('P1-01', 'Diagnose WorldCastr undercoverage and fair comparisons', 'WorldCastr study lead', 'Registered convergence, family-budget, optional-branch and calibration studies report every cell; severe undercoverage remains visible until resolved.'),
    ('P1-02', 'Admit independent scientific data', 'Study lead and data custodian', 'Rights, availability clocks, parent/system grouping, overlap checks, untouched outcomes and custody match the exact claim.'),
    ('P1-03', 'Integrate and freeze complete project studies', 'Project maintainers', 'Actual end-to-end methods, strong controls, exclusions, budgets, stopping rules and analysis are fixed before protected outcomes.'),
    ('P2-01', 'Execute each admitted study and audit terminal results', 'Execution owner and reviewer', 'Full declared matrix/proof obligations have valid terminal dispositions, independent arithmetic/replay and retained adverse outcomes.'),
    ('P2-02', 'Settle eligible WorldCastr forecasts when outcomes mature', 'Forecast owner', 'Matching actual released outcomes settle all eligible issues; recorded earliest bounds December 7 and 15 are rechecked against source availability.'),
    ('P2-03', 'Finish product acceptance within the selected scope', 'Product and deployment owners', 'Exact revision passes applicable local/hosted identity, isolation, restore, accessibility and content acceptance; deferred hosted work stays deferred.'),
    ('P3-01', 'Reconcile manuscripts and release packages', 'Authors and reviewers', 'Every claim has evidence; exact source/build package, authorship, rights and applicable release requirements are complete.'),
    ('P3-02', 'Record scoped closeout and actual delivery', 'Project owner', 'Positive, negative, null, merged or stopped disposition is justified; release/submission/delivery is claimed only with its own receipt.'),
]
for ident, title, owner, criterion in priority_rows:
    add('MASTER', ident, title, 'OPEN', project='Portfolio coordination', priority=ident.split('-')[0], owner=owner,
        criterion=criterion, date=AS_OF)

def task_md(t):
    checked = t['source_status'] in {'DONE', 'VERIFIED', 'VERIFIED_LOCAL', 'DECIDED'} and t['collection'] not in {'WC-HIST', 'BUILD', 'PHOENIX'}
    lines = [f"- [{'x' if checked else ' '}] **{t['id']} · {t['source_status']}** — {t['task']}"]
    if t.get('priority') or t.get('owner'):
        lines.append(f"  Priority: {t.get('priority') or 'Unassigned'}; owner: {t.get('owner') or 'Unassigned'}.")
    if t.get('completion_criterion'):
        lines.append(f"  Done when: {t['completion_criterion']}")
    if t.get('next_action') and t['next_action'] != t['task']:
        lines.append(f"  Source note / next action: {t['next_action']}")
    if t.get('blocker'):
        lines.append(f"  Blocker: {t['blocker']}")
    if t['dependencies']:
        lines.append('  Dependencies (source IDs): ' + '; '.join(map(str, t['dependencies'])) + '.')
    if t['evidence']:
        lines.append('  Source/evidence: ' + ', '.join(link(e['path']) + (' **[missing local path]**' if e['exists'] is False else '') for e in t['evidence']) + '.')
    return '\n'.join(lines) + '\n'

groups = {
    'CA': ('01_CA_JEPA.md', 'CA-JEPA'),
    'R32': ('02_RESEARCH_2026.md', 'Research-2026'),
    'WC': ('03_WORLDCASTR.md', 'WorldCastr current workstreams'),
    'PR': ('04_PERSONAL_RESEARCH.md', 'Personal Research workstreams'),
    'BUILD': ('05_BUILD_REGISTRY.md', 'Build historical project records'),
    'PHOENIX': ('06_PHOENIX_REGISTRY.md', 'Phoenix historical catalog'),
    'VERTEX': ('07_VERTEXED.md', 'VertexED'),
    'FINANCE': ('08_FINANCE4ALL.md', 'Finance4all'),
    'WC-HIST': ('09_WORLDCASTR_HISTORICAL.md', 'WorldCastr historical requirements'),
    'APP': ('10_APP_PROJECTS.md', 'App project inventory'),
    'FOLDER': ('11_FOLDER_COVERAGE.md', 'Local folder coverage'),
}
summary = {}
for key, (filename, title) in groups.items():
    selected = [t for t in tasks if t['collection'] == key]
    counts = dict(sorted(Counter(t['source_status'] for t in selected).items()))
    source_dates = sorted({t['source_date'] for t in selected if t['source_date']})
    summary[key] = {'title': title, 'records': len(selected), 'source_status_counts': counts, 'source_dates': source_dates, 'checklist': str(OUT / filename)}
    lines = [f'# {title}', '', f'Snapshot: {AS_OF}. **{len(selected)} source records.**', '',
             'Underlying source dates: ' + ', '.join(source_dates) + '. These dates are distinct from the consolidation date.', '',
             'Statuses retain the source wording and date. Checked boxes mean only the stated source-reported acceptance; this consolidation did not rerun tests or scientific studies. Historical/catalog rows are not distinct verified projects. Cross-register overlap is unresolved.', '',
             link(ROOT / 'docs/ALL_PROJECTS_MEGACHECKLIST_20261202.md', 'Return to the master checklist'), '',
             'Source status counts: ' + '; '.join(f'{k}: {v}' for k, v in counts.items()) + '.', '']
    previous = None
    for t in selected:
        heading = str(t['project']) + (' — ' + str(t['section']) if t['section'] else '')
        if heading != previous:
            lines += ['## ' + heading, '']
            previous = heading
        if key in {'BUILD', 'PHOENIX'}:
            orig = t['original']
            lines += [f"Original ID: `{orig.get('id') or orig.get('project_id')}`. Source date: {t['source_date']}. Identity remains as recorded.", '']
        lines += [task_md(t), '']
    (OUT / filename).write_text('\n'.join(lines))

master = [
    '# All projects mega checklist', '',
    '**Prepared 2 December 2026, Asia/Kolkata.** Covers the inspected local portfolio registries and all 59 projects returned by the connected app project inventory. It includes current work, historical queues, aliases, catalog candidates and unresolved identities.', '',
    '**A unique total of all projects is not established.** The 512-project roster and top-24 ordering remain unresolved. Research-2026 has 32 registered projects and reports 0/32 research-complete. Counts below are overlapping records and must not be added as distinct projects or used as a completion percentage.', '',
    'This is a planning and evidence-navigation artifact. It preserves existing decisions, negative/null results, failures and holds. Reading and indexing a receipt does not revalidate its scientific conclusion or establish present hosted behavior.', '',
    '## Start here', '',
    '1. Use the priority queue below to remove shared dependencies.',
    '2. Open the relevant collection for every item, status, evidence link and available owner/dependency.',
    '3. Resolve identity and source conflicts before treating overlapping records as separate projects.',
    '4. Update a status only when its exact acceptance criterion has dated evidence; preserve historical snapshots.', '',
    '## Coverage and source counts', '',
    '| Collection | Scope | Source records | Full checklist |',
    '|---|---|---:|---|',
]
scopes = {
    'CA': 'One CA-JEPA program; 103 DONE, 21 OPEN, 28 EXTERNAL',
    'R32': '32 canonical projects; 1,467 overlapping obligations',
    'WC': 'All current WorldCastr workstreams; 132 DONE and 54 other states',
    'PR': '99 overlapping workstreams including mathematics, Atlas and named research programs',
    'BUILD': '833 historical records including aliases, unresolved identities and references',
    'PHOENIX': '604 partial catalog records; distinct-project identity not established',
    'VERTEX': '271 product requirements; dated release decision NO-GO',
    'FINANCE': 'Seven finance/product areas; each listed need retained',
    'WC-HIST': '1,614 historical requirements overlapping current WorldCastr ledgers',
    'APP': '59 app projects including local and ChatGPT collections; content not assumed inspected',
    'FOLDER': 'Every nonhidden top-level directory currently found on PRO-BLADE',
}
for key, info in summary.items():
    master.append(f"| {info['title']} | {scopes[key]} | {info['records']} | {link(info['checklist'], 'Open')} |")
master += ['', 'The full structured export is ' + link(OUT / 'ALL_PROJECTS_MEGACHECKLIST.json', 'ALL_PROJECTS_MEGACHECKLIST.json') + '. It retains every original source row, source dates, normalized IDs, status wording and evidence paths. ' + link(OUT / 'SOURCE_MANIFEST.json', 'Source hashes') + ' bind this snapshot.', '',
           '## Priority queue', '',
           'These are proposed dependency-based priorities, not a claimed top-24 ranking. Owners below are roles; a named assignment remains open.', '']
for t in tasks:
    if t['collection'] == 'MASTER':
        master += [task_md(t), '']

master += ['## Current project decisions and newer evidence', '',
    '| Project | Evidence-supported position | Immediate next work |', '|---|---|---|',
    '| CA-JEPA | Numerical default retained. Boundary hybrid evidence is development-only; v4 produces all six current cases but automatic area calibration remains weak. December 1 source records 274 passing tests; no independent confirmation. | Fix assay/input contract, comparator and practical-margin plan; resolve area calibration and admit untouched parents/custody. |',
    '| WorldCastr | December 1 compact masked Mega completed three neural fits and full-panel evaluation. All neural mixture weights were zero; calibrated nominal 90% coverage was about 50.40%. No model adopted. | Preserve the cleared memory bottleneck; diagnose poor forecasts, qualify optional branches and matched tuning, then seek independent evidence. |',
    '| Research-2026 | 32 review packages delivered; 0/32 research-complete. PDE score custody covers 450 fits; full raw custody/replay remains partial. FREM replay covers 171 cells. | Finish qualification/integration, raw custody and independent studies; retain mixed/negative wind and other results. |',
    '| VertexED | Invite-only own-notes beta; 271 requirements retained. November 18 local checks do not close hosted or independent-review gates. | Reconcile exact source ownership, remaining acceptance and controlled-account evidence; respect the deferred hosted reconnection decision. |',
    '| Finance4all | Seven-area ledger retains research, manuscript and product work. The bounded November pass did not establish portfolio completion. | Follow each area-specific need, including numerical conformance, methodology/rights evidence and exact deployed-source recovery. |',
    '| Obscured Records | November 18 records private version 32 and subsequent local functionality completion. Hosted sign-in was deferred by user direction; public launch is on hold. | Finish applicable local/editorial checks; keep real-account, hosted restore and human publication decisions separate and deferred where instructed. |',
    '| Seville / COYO | R4 remains unadopted; R5 bounded adjacent-campus searches found no clear placement. Safety, survey and construction readiness are unestablished. | Resolve a viable site and adjacent layout; complete vehicle/trajectory, terrain/drainage and professional acceptance work before any adoption claim. |',
    '| NeuroCAD | Inspected historical checklist reports local compiler/portal verification; public installation, production acceptance and physical fit remain separate. | Refresh current owning state, exact-revision external CI/release, hosted acceptance if in scope, and measured physical validation. |', '',
    'Owning update sources: ' + ', '.join(link(p, k.replace('_current', '').replace('_', ' ')) for k, p in SUPPLEMENTS.items()) + '.', '',
    '### Source precedence and conflicts', '',
    '- WorldCastr: the later framework checkpoint supersedes the earlier claim that full-panel expert fitting never ran. Optional branches, undercoverage and confirmation remain open; historical memory failures stay retained.',
    '- Research-2026: the current STATUS.md and reconciled 1,467-record ledger take precedence over stale November matrices and the earlier 317-open-task planning snapshot for their affected items.',
    '- CA-JEPA: the December 1 framework note reports 274 tests; the older project checklist header still reports 262. The underlying 152-item work ledger remains 103 DONE, 21 OPEN and 28 EXTERNAL.',
    '- FIM: the latest WorldCastr identity audit records conflicting source authorities. Keep Personal-Research and Research-2026 evidence/budgets separate until authority is resolved. APEM is not assumed to mean APEN.',
    '- Personal Research, Build and Phoenix retain their original baseline/status wording. Use later owning-project evidence where linked; no status was silently promoted or merged by name similarity.', '',
    '## All 32 Research-2026 projects', '',
    'Every project below remains research-incomplete in the inspected canonical matrix. A completed scoped study or replay is narrower than complete project closure. The full ' + link(OUT / groups['R32'][0], '1,467-item checklist') + ' retains all shared and project-specific obligations.', '',
    '| ID | Project | Recorded current state | Next successor work |', '|---|---|---|---|']
for pid, p in projects.items():
    master.append(f"| {pid} | {link(VOLUME / 'Research-2026' / p['path'], p['name'])} | {cell(p['current_status'])} | {cell(p.get('successor_remaining') or p.get('historical_remaining'))} |")
master += ['', '### Project-specific execution checklists', '',
           'The following detailed-plan obligations use the reconciled ledger status. Shared prerequisites and historical obligations are in the full appendix.', '']
for pid, p in projects.items():
    master += [f"#### {pid} {p['name']}", '']
    chosen = [t for t in tasks if t['collection'] == 'R32' and t['original'].get('source_id', '').startswith(f'P{pid}.')]
    for t in chosen:
        checked = 'x' if t['source_status'] in {'DONE', 'VERIFIED'} else ' '
        master.append(f"- [{checked}] **{t['source_id']} · {t['source_status']}** — {t['task']}" + (f" Done when: {t['completion_criterion']}" if t['completion_criterion'] else ''))
    master.append('')

master += ['## Personal Research and mathematics coverage', '',
           'All 99 workstreams and 329 tasks are retained in ' + link(OUT / groups['PR'][0], 'the Personal Research checklist') + '. These overlap Research-2026 and the wider registries; they are not 99 additional distinct projects.', '',
           '| Code | Workstream | Tasks |', '|---|---|---:|']
for w in data['personal']['workstreams']:
    master.append(f"| {w['code']} | {cell(w['title'])} | {len(w['tasks'])} |")

master += ['', '## Identity and completeness queue', '',
    '- [ ] Reconcile all 833 Build records and 604 Phoenix catalog records against current owning sources; retain alias and reference dispositions.',
    '- [ ] Establish the exact 512-project manifest and requested priority subset without substituting registry row counts.',
    '- [ ] Resolve APEM, FIM source authority, Project-2424/Project-32000 boundaries and catalog/proposal membership explicitly.',
    '- [ ] Review all 59 app entries: local entries can be linked to paths; ChatGPT project contents still need a source/task inventory where no local binding is established.',
    '- [ ] Classify every discovered top-level folder. Archive, collection, export and compatibility-link names are not automatically project identities.',
    '- [ ] Check records outside the inspected registries and app inventory before claiming an exhaustive all-time census.', '',
    '## Definition of finished', '',
    '- **Engineering:** exact source implements the intended contract; relevant verification, installation and artifact checks pass with a dated receipt.',
    '- **Research:** admitted sources/data, completed scoped experiments or proof obligations, valid analysis and independent checks support the stated conclusion. Negative, null, merged and justified stopped outcomes are valid dispositions.',
    '- **Product:** the selected release scope has actual user-flow, identity/isolation, recovery, accessibility and content acceptance evidence on the intended revision/environment.',
    '- **Release or submission:** exact deliverables, authorship/rights and applicable destination requirements are resolved, followed by a real release/submission receipt when requested.',
    '- **Checklist maintenance:** every change records source date, acceptance evidence, owner and remaining dependency. Historical resource refusal is not a scientific failure; a prepared package is not an executed study.', '',
    '## Verification of this consolidation', '',
    'The ' + link(OUT / 'VALIDATION.json', 'validation receipt') + ' checks input hashes, per-source row counts, unique composite IDs and evidence-path availability. Missing inherited paths are preserved in ' + link(OUT / 'MISSING_EVIDENCE_PATHS.json', 'the missing-path report') + '; they are not interpreted as proof that the underlying project never existed.', '',
    'No experiments, retraining, remote job launches, deployment, publication or messages were performed to make this checklist. Source-reported completed items were not independently rerun.', '',
]
master_text = '\n'.join(master)
execution_dir = ROOT / 'results/portfolio_execution_20261202'
execution_overlay = execution_dir / 'EXECUTION_OVERLAY.json'
execution_notice = execution_dir / 'MASTER_NOTICE.json'
if execution_overlay.is_file() and execution_notice.is_file():
    master_text = master_text.replace('## Start here\n', read(execution_notice)['markdown'] + '## Start here\n', 1)
    master_text = master_text.replace('APEM is not assumed to mean APEN.',
                                     'APEM = APEN is resolved by the later original-message evidence linked in the execution update.')
    master_text = master_text.replace('Resolve APEM, FIM source authority,',
                                     'Retain the resolved APEM = APEN alias; resolve FIM source authority,')
(ROOT / 'docs/ALL_PROJECTS_MEGACHECKLIST_20261202.md').write_text(master_text)

export = {'schema': 'portfolio.megachecklist.v1', 'as_of_local': AS_OF, 'timezone': 'Asia/Kolkata',
          'scope': 'Inspected registries plus connected app inventory and nonhidden volume-root folders; not a deduplicated all-time project census',
          'unique_project_count': None, 'research_2026_complete': 0, 'research_2026_registered': 32,
          'counts_are_overlapping_records': True, 'summary': summary, 'master_priority_tasks': len(priority_rows),
          'sources': sources, 'research_2026_projects': list(projects.values()), 'tasks': tasks}
if execution_overlay.is_file():
    export['execution_overlay'] = str(execution_overlay)
    export['execution_overlay_sha256'] = sha256(execution_overlay.read_bytes()).hexdigest()
    export['snapshot_note'] = 'Source rows retain their own dates; the dated execution overlay adds scoped progress without inferring scientific completion.'
save_json(OUT / 'ALL_PROJECTS_MEGACHECKLIST.json', export)
save_json(OUT / 'SOURCE_MANIFEST.json', sources)
missing = [{'task_id': t['id'], 'source_status': t['source_status'], 'path': e['path']} for t in tasks for e in t['evidence'] if e['exists'] is False]
save_json(OUT / 'MISSING_EVIDENCE_PATHS.json', missing)

ids = [t['id'] for t in tasks]
expected = {'CA': 152, 'R32': 1467, 'WC': 186, 'PR': 329, 'BUILD': 833, 'PHOENIX': 604, 'VERTEX': 271, 'WC-HIST': 1614, 'APP': 59}
checks = {'unique_composite_ids': len(set(ids)) == len(ids),
          'source_row_counts': all(summary[k]['records'] == n for k, n in expected.items()),
          'research_project_count': len(projects) == 32,
          'personal_workstream_count': len(data['personal']['workstreams']) == 99,
          'inputs_unchanged': all(sha256(Path(s['path']).read_bytes()).hexdigest() == s['sha256'] for s in sources),
          'all_appendices_exist': all(Path(s['checklist']).is_file() for s in summary.values()),
          'all_tasks_have_title_and_status': all(bool(t['task']) and bool(t['source_status']) for t in tasks)}
broken_links = []
for path in [ROOT / 'docs/ALL_PROJECTS_MEGACHECKLIST_20261202.md', *OUT.glob('*.md')]:
    for target in re.findall(r'\]\(<([^>]+)>\)', path.read_text()):
        if target.startswith('/') and not Path(target).exists():
            broken_links.append({'document': str(path), 'target': target})
checks['generated_local_links_resolve'] = not broken_links
validation = {'as_of_local': AS_OF, 'status': 'PASS' if all(checks.values()) else 'FAIL', 'checks': checks,
              'total_task_and_inventory_records': len(tasks), 'counts_not_distinct_projects_or_independent_work': True,
              'source_files_hashed': len(sources), 'missing_inherited_evidence_references': len(missing),
              'broken_generated_local_links': broken_links,
              'unique_missing_paths': len({m['path'] for m in missing}),
              'scope': 'Structural completeness and source identity of consolidation only; no scientific revalidation.'}
save_json(OUT / 'VALIDATION.json', validation)
print(json.dumps(validation, indent=2))
if not all(checks.values()):
    raise SystemExit(1)
