#!/usr/bin/env python3
"""Identify whether selected CA checkpoints contain recorded controller updates."""
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
report = {}
for suite in ("engineering_v1", "public_v1", "public_full_capacity_v1", "public_shifts", "engineering_tuned_v1/final"):
    rows = []
    for path in sorted((root / "results" / suite).rglob("receipt.json")):
        value = json.loads(path.read_text())
        if value.get("method") != "ca_jepa" or "model_config" not in value:
            continue
        history = json.loads((path.parent / "history.json").read_text())
        selected = value["selected_epoch"]
        steps = [step for epoch in history[:selected + 1] for step in epoch["steps"]]
        updates = [s for s in steps if "meta_gradient_norm" in s and not s.get("skipped", True)]
        rows.append({"receipt": str(path.relative_to(root)), "seed": value["seed"],
                     "selected_epoch": selected, "warmup_epochs": value["configuration"]["warmup_epochs"],
                     "selected_during_warmup": selected < value["configuration"]["warmup_epochs"],
                     "recorded_controller_updates_before_selection": len(updates),
                     "nonzero_controller_gradients_before_selection": sum(s["meta_gradient_norm"] > 0 for s in updates)})
    report[suite] = {"completed_ca_seeds": len(rows),
                     "selected_with_controller_updates": sum(r["recorded_controller_updates_before_selection"] > 0 for r in rows),
                     "warmup_selected": sum(r["selected_during_warmup"] for r in rows), "runs": rows}
result = {"scope": "Selection chronology and recorded controller updates; not a causal attribution of predictive benefit.", "suites": report}
(root / "results/checkpoint_selection_audit.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({k: {x: v[x] for x in ("completed_ca_seeds", "selected_with_controller_updates", "warmup_selected")} for k, v in report.items()}, indent=2))
