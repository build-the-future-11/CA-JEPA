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
    assert rendered.count("- [x] **P") == 24
    assert rendered.count("- [ ] **P") == 61
    for task in ledger["tasks"]:
        assert f"**{task['id']} · {task['status'].upper()}**" in rendered
    assert "independently reconciled 5/5 retained outputs" in rendered
    assert "all three source-only shadow rotations produced non-finite controller gradients" in rendered
    assert "- Failed: **1**" in rendered
    assert "prepared but not submitted" not in rendered


def test_canonical_task_statuses_are_declared_in_vocabulary():
    ledger = json.loads((ROOT / MODULE.DEFAULT_LEDGER).read_text())
    declared = set(ledger["status_vocabulary"])
    observed = {task["status"] for task in ledger["tasks"]}

    assert observed <= declared
    assert "externally_queued" in declared


def test_model_checklist_does_not_check_ready_or_blocked_tasks():
    ledger = {
        "source_plan": "docs/plan.md",
        "tasks": [
            {"id": "P0.01", "project": "P0", "title": "done", "status": "passed", "owner": "eng", "gate": "A", "depends_on": []},
            {"id": "P0.02", "project": "P0", "title": "queued", "status": "ready", "owner": "eng", "gate": "D", "depends_on": ["P0.01"]},
            {"id": "P0.03", "project": "P0", "title": "blocked", "status": "externally_blocked", "owner": "owner", "gate": "F", "depends_on": ["P0.02"]},
            {"id": "P0.04", "project": "P0", "title": "queued", "status": "externally_queued", "owner": "owner", "gate": "D", "depends_on": ["P0.02"]},
        ],
    }

    rendered = MODULE.render(ledger)
    assert "- [x] **P0.01 · PASSED**" in rendered
    assert "- [ ] **P0.02 · READY**" in rendered
    assert "- [ ] **P0.03 · EXTERNALLY_BLOCKED**" in rendered
    assert "- [ ] **P0.04 · EXTERNALLY_QUEUED**" in rendered


def test_planned_tasks_have_at_least_one_unpassed_dependency():
    ledger = json.loads((ROOT / MODULE.DEFAULT_LEDGER).read_text())
    statuses = {task["id"]: task["status"] for task in ledger["tasks"]}

    for task in ledger["tasks"]:
        if task["status"] != "planned":
            continue
        assert any(statuses[dependency] != "passed" for dependency in task["depends_on"]), task["id"]

    p5_matrix = next(task for task in ledger["tasks"] if task["id"] == "P5.06")
    assert p5_matrix["depends_on"] == ["P5.03", "P5.05"]
