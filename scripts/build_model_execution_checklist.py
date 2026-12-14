#!/usr/bin/env python3
"""Render the canonical conference-readiness ledger as a Markdown checklist."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


DEFAULT_LEDGER = Path("docs/CONFERENCE_READY_EXECUTION_LEDGER_20261207.json")
DEFAULT_OUTPUT = Path("docs/MODEL_EXECUTION_CHECKLIST_20261208.md")


def render(ledger: dict[str, object]) -> str:
    tasks = ledger["tasks"]
    if not isinstance(tasks, list):
        raise TypeError("ledger tasks must be a list")

    statuses = Counter(str(task["status"]) for task in tasks)
    projects = sorted({str(task["project"]) for task in tasks})
    p3_pretraining = next((task for task in tasks if task["id"] == "P3.03"), None)
    p3_transfer = next((task for task in tasks if task["id"] == "P3.05"), None)
    if p3_pretraining is not None and p3_pretraining["status"] == "passed":
        if p3_transfer is not None and p3_transfer["status"] == "externally_queued":
            transfer_boundary = (
                "P3 transfer stage one is frozen and locally qualified. The first immutable private-"
                "Kaggle slot was accepted as version 1 and remains provider-queued; no transfer fit, "
                "outer-test opening, or policy result is counted before terminal artifacts pass admission. "
            )
        elif p3_transfer is not None and p3_transfer["status"] == "externally_blocked":
            transfer_boundary = (
                "P3 transfer stage one is frozen and locally qualified, but its immutable external "
                "dispatch remains blocked on an external prerequisite. "
            )
        elif p3_transfer is not None and p3_transfer["status"] == "failed":
            transfer_boundary = (
                "P3 transfer stage one reached terminal negative execution evidence: after the "
                "dataset-mount repair admitted the exact cache and checkpoints, all three source-only "
                "shadow rotations produced non-finite controller gradients. The frozen failure rule "
                "makes the slot and policy ineligible; no outer-test outcome opened. "
            )
        else:
            transfer_boundary = (
                "P3 transfer stage one is frozen, while P3.05 remains ready but undispatched pending "
                "admitted CUDA capacity. "
            )
        p3_boundary = (
            "The five-seed P3 pretraining matrix completed and independently reconciled 5/5 retained outputs. "
            "The selected validation-balanced self-supervised MSE is 0.015323 mean across seeds "
            f"(sample standard deviation 0.000165). {transfer_boundary}The pretraining result "
            "is not forecasting or segmentation efficacy. "
        )
    else:
        p3_boundary = (
            "The five-seed P3 pretraining matrix is the only `ready` experiment. Kaggle version 1 failed before "
            "training because its admission subprocess lacked `PYTHONPATH=src`; 0/5 slots completed. An "
            "infrastructure-only version-2 retry was submitted privately at 2026-12-08T07:00:08Z; no training "
            "slot is complete until terminal outputs reconcile. "
        )
    lines = [
        "# CA-JEPA model execution checklist",
        "",
        "**Checklist started:** 8 December 2026",
        "**Latest evidence update:** 14 December 2026",
        f"**Canonical plan:** [{ledger['source_plan']}](CONFERENCE_READY_PROJECT_PLANS_20261207.md)  ",
        "**Truth rule:** a checked box means the ledger has evidence-backed `passed` status. "
        "Non-passed states, including negative, inconclusive, failed, ready, planned, running, queued, "
        "and blocked tasks, remain unchecked.",
        "",
        "## Status summary",
        "",
        f"- Total tasks: **{len(tasks)}**",
        f"- Passed: **{statuses['passed']}**",
        f"- Negative: **{statuses['negative']}**",
        f"- Inconclusive: **{statuses['inconclusive']}**",
        f"- Failed: **{statuses['failed']}**",
        f"- Ready: **{statuses['ready']}**",
        f"- Running: **{statuses['running']}**",
        f"- Planned: **{statuses['planned']}**",
        f"- Externally queued: **{statuses['externally_queued']}**",
        f"- Externally blocked: **{statuses['externally_blocked']}**",
        "",
        "## Execution order",
        "",
        "P0 foundation → P1–P6 development studies → P7 protected confirmation → P8 paper/release. "
        "Dependency gates are binding: implementation checks may run out of order, but scientific tasks "
        "cannot be called complete before their prerequisites exist.",
        "",
    ]

    for project in projects:
        lines.extend([f"## {project}", ""])
        for task in (item for item in tasks if str(item["project"]) == project):
            checked = "x" if task["status"] == "passed" else " "
            dependencies = ", ".join(task.get("depends_on", [])) or "none"
            lines.append(
                f"- [{checked}] **{task['id']} · {str(task['status']).upper()}** — {task['title']} "
                f"(owner: `{task['owner']}`; gate: `{task['gate']}`; depends on: {dependencies})"
            )
            evidence = task.get("evidence", [])
            if evidence:
                lines.append(f"  - Evidence: {', '.join(f'`{path}`' for path in evidence)}")
            if task.get("note"):
                lines.append(f"  - Note: {task['note']}")
        lines.append("")

    lines.extend(
        [
            "## Global completion conditions",
            "",
            "- [ ] Scope, primary question, falsifier, and intended use are frozen.",
            "- [ ] Data rights, hashes, biological parents, duplicate screen, and splits are verified.",
            "- [ ] Architectures, optimizers, seeds, budgets, stopping, and selection rules are frozen.",
            "- [ ] Compute is admitted and actual runtime, memory, storage, and cost are recorded.",
            "- [ ] Every declared attempt is resolved; failures and exclusions remain in the denominator.",
            "- [ ] Parent-level primary analysis, calibration, robustness, harm, and efficiency are reported.",
            "- [ ] Independent restore/replay and the required independent refits pass.",
            "- [ ] Candidate, comparator, model card, failure policy, and claim map are frozen.",
            "- [ ] Confirmation wording matches the actual evidence boundary.",
            "- [ ] Tables and figures regenerate from receipts; final PDF receives visual QA.",
            "- [ ] Licenses, ethics, reporting checklists, author declarations, release, and submission receipts exist.",
            "",
            "## Current execution boundary",
            "",
            p3_boundary
            + "P0 second-host restore, P6 licensing/dependencies, and P7 data/governance/custody "
            "inputs remain external gates. The P1 parent folds are verified for exposed development only. "
            "No GPU-heavy matrix, confirmation run, release, or submission is complete merely because it appears here.",
            "",
            "This file is generated from `docs/CONFERENCE_READY_EXECUTION_LEDGER_20261207.json`. "
            "Update the ledger only when the required evidence exists, then rerun this generator.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    ledger = json.loads(args.ledger.read_text())
    output = render(ledger)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(output)
    print(json.dumps({"output": str(args.output), "tasks": len(ledger["tasks"])}))


if __name__ == "__main__":
    main()
