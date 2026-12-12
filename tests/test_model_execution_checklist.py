import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "scripts" / "build_model_execution_checklist.py"
SPEC = importlib.util.spec_from_file_location("build_model_execution_checklist", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_model_checklist_contains_every_canonical_task():
    ledger = json.loads((ROOT / MODULE.DEFAULT_LEDGER).read_text())
    rendered = MODULE.render(ledger)

    assert len(ledger["tasks"]) == 85
    assert rendered.count("- [x] **P") == 17
    assert rendered.count("- [ ] **P") == 68
    for task in ledger["tasks"]:
        assert f"**{task['id']} · {task['status'].upper()}**" in rendered
    assert "independently reconciled 5/5 retained outputs" in rendered
    assert "prepared but not submitted" not in rendered


def test_model_checklist_does_not_check_ready_or_blocked_tasks():
    ledger = {
        "source_plan": "docs/plan.md",
        "tasks": [
            {"id": "P0.01", "project": "P0", "title": "done", "status": "passed", "owner": "eng", "gate": "A", "depends_on": []},
            {"id": "P0.02", "project": "P0", "title": "queued", "status": "ready", "owner": "eng", "gate": "D", "depends_on": ["P0.01"]},
            {"id": "P0.03", "project": "P0", "title": "blocked", "status": "externally_blocked", "owner": "owner", "gate": "F", "depends_on": ["P0.02"]},
        ],
    }

    rendered = MODULE.render(ledger)
    assert "- [x] **P0.01 · PASSED**" in rendered
    assert "- [ ] **P0.02 · READY**" in rendered
    assert "- [ ] **P0.03 · EXTERNALLY_BLOCKED**" in rendered
