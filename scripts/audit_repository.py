#!/usr/bin/env python3
"""Audit retained evidence without changing experiments; write only the audit report.

A passed integrity check is not a claim that every attempted experiment succeeded.
Current, derived tuning, and legacy smoke provenance are reported separately.
"""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import ast
import hashlib
import json
import math
import time
import numpy as np
import yaml

from audit_p1_pilot import TERMINAL as P1_PILOT_TERMINAL
from audit_p1_pilot import validate as validate_p1_pilot

ROOT = Path(__file__).resolve().parents[1]
problems, limitations, suites, verified, failures, snapshots = [], [], [], {}, [], []
verified_segmentation_receipts = []
verified_automation_receipts = []
verified_compute_pilot_receipts = []
pending_completion_reports = []
seen_receipts, seen_failures, validated_files, dataset_registry = set(), set(), set(), {}
declared_run_dirs, published_during_audit = set(), []
artifact_bindings = {}
audit_started_at = datetime.now(timezone.utc).isoformat()


def relative(path):
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT))
    except ValueError:
        return str(resolved)


def retained_result(path):
    """Exclude scratch trees and generated distribution replicas.

    Public-distribution trees are audited by their allowlist receipts. Their
    copied result receipts are not independent training attempts and must not
    be counted a second time as undeclared runs.
    """
    parts = path.relative_to(ROOT).parts
    return not any(part.startswith("pytest_") or part.startswith("public_distribution_v") for part in parts)


def problem(path, message):
    problems.append(f"{relative(path)}: {message}")


def sha(path):
    if not path.resolve().is_relative_to(ROOT):
        problem(path, "Audited artifact leaves repository root")
        return ""
    if not path.is_file():
        problem(path, "Missing audited artifact")
        return ""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def bind_file(path, raw=None):
    """Retain the digest actually inspected, and reject mutation during the audit."""
    if not path.resolve().is_relative_to(ROOT):
        problem(path, "Audited artifact leaves repository root")
        return
    if not path.is_file():
        problem(path, "Missing audited artifact")
        return
    item = {"path": relative(path), "bytes": len(raw) if raw is not None else path.stat().st_size,
            "sha256": hashlib.sha256(raw).hexdigest() if raw is not None else sha(path)}
    if path in artifact_bindings and artifact_bindings[path] != item:
        problem(path, "Artifact changed while it was being audited")
    artifact_bindings[path] = item
    validated_files.add(path)


def reject_constant(value):
    raise ValueError(f"Nonfinite JSON constant {value}")


def read_json(path):
    for attempt in range(3):
        try:
            raw = path.read_bytes()
            value = json.loads(raw, parse_constant=reject_constant)
            bind_file(path, raw)
            return value
        except (OSError, ValueError) as error:
            if attempt < 2:
                time.sleep(.05)  # Avoid reading a just-published live receipt mid-write.
            else:
                problem(path, f"Unreadable JSON: {error}")
    return None


def contained(base, name):
    if not isinstance(name, str) or not name:
        raise ValueError("Missing relative artifact path")
    path = (base / name).resolve()
    if not path.is_relative_to(base.resolve()):
        raise ValueError("Artifact path leaves its owning directory")
    return path


def finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def equal_number(a, b):
    return a is None and b is None or finite(a) and finite(b) and math.isclose(a, b, rel_tol=1e-7, abs_tol=1e-9)


def source_snapshot(protocol_path, protocol, legacy=False):
    directory = protocol_path.parent / "source_snapshot" / "ca_jepa"
    if not directory.exists():
        if legacy:
            limitations.append(f"{relative(protocol_path)}: legacy smoke source snapshot is absent; not source-verified")
        else:
            problem(protocol_path, "Required source snapshot is absent")
        return
    files = sorted(directory.glob("*.py"))
    digest = hashlib.sha256()
    for path in files:
        raw = path.read_bytes()
        digest.update(path.name.encode()); digest.update(raw)
        bind_file(path, raw)
    if not files or digest.hexdigest() != protocol.get("source_sha256"):
        problem(protocol_path, "Source snapshot digest differs from the protocol")
    else:
        snapshots.append(relative(directory))


def register_dataset(manifest_path):
    before = len(problems)
    manifest = read_json(manifest_path)
    if not manifest or not isinstance(manifest.get("records"), list):
        problem(manifest_path, "Dataset records are missing"); return
    digest, records = hashlib.sha256(), {}
    order = sorted(manifest["records"], key=lambda r: (r["experiment_id"], r["specimen_id"], r["field_id"]))
    for record in order:
        try:
            path = contained(manifest_path.parent, record["file"])
            if sha(path) != record["sha256"]:
                raise ValueError("NPZ checksum differs from manifest")
            bind_file(path)
            identity = tuple(record[k] for k in ("experiment_id", "specimen_id", "field_id"))
            if identity in records:
                raise ValueError("Duplicate trajectory identity")
            for key in ("experiment_id", "specimen_id", "field_id", "condition", "source"):
                digest.update(key.encode()); digest.update(str(record[key]).encode())
            with np.load(path, allow_pickle=False) as arrays:
                for key in ("times", "images", "target", "target_mask", "image_mask", "metadata", "count", "count_mask"):
                    digest.update(key.encode())
                    if key in arrays:
                        value = np.ascontiguousarray(arrays[key])
                        digest.update(str(value.dtype).encode()); digest.update(str(value.shape).encode()); digest.update(value.tobytes())
                records[identity] = {key: arrays[key].copy() for key in ("times", "target", "target_mask")}
                records[identity]["metadata_dim"] = int(arrays["metadata"].size)
                records[identity]["image_channels"] = int(arrays["images"].shape[1])
        except (OSError, ValueError, KeyError) as error:
            problem(manifest_path, f"{record.get('file')}: {error}")
    result = {"manifest": relative(manifest_path), "records": records}
    if len(problems) == before:
        dataset_registry[digest.hexdigest()] = result
    return result


def audit_history(run, receipt, cfg):
    path = run/"history.json"; history = read_json(path)
    if not isinstance(history, list) or not history or len(history) != receipt.get("epochs_run"):
        raise ValueError("History length differs from receipt or is empty")
    if len(history) > cfg.get("epochs", 30):
        raise ValueError("History exceeds configured epoch budget")
    for epoch, record in enumerate(history):
        if record.get("epoch") != epoch or not finite(record.get("selection_mae")):
            raise ValueError("History has missing/nonfinite selection scores or unordered epochs")
        if len(record.get("steps", [])) != cfg.get("steps_per_epoch", 2):
            raise ValueError("History step count differs from configured budget")
        if any(not finite(step.get("objective")) for step in record["steps"]):
            raise ValueError("Completed history contains an invalid objective")
    selection_start = cfg.get("selection_start_epoch",0)
    selected = min(range(selection_start,len(history)), key=lambda i: history[i]["selection_mae"])
    if receipt.get("selected_epoch") != selected or not equal_number(receipt.get("selection_mae"), history[selected]["selection_mae"]):
        raise ValueError("Receipt selection differs from the best retained selection epoch")


def audit_model_config(receipt, cfg, protocol_path, dataset):
    """Read literal frozen defaults without importing or executing historical code."""
    source = protocol_path.parent/"source_snapshot/ca_jepa"
    if not source.exists(): return  # Explicitly classified legacy provenance.
    tree = ast.parse((source/"model.py").read_text())
    model_class = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "ModelConfig")
    expected = {node.target.id: ast.literal_eval(node.value) for node in model_class.body if isinstance(node, ast.AnnAssign)}
    if cfg.get("capacity", "compact") == "compact":
        compact = next(node for node in model_class.body if isinstance(node, ast.FunctionDef) and node.name == "compact")
        value = next(node.value for node in compact.body if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "values" for t in node.targets))
        expected.update({item.arg: ast.literal_eval(item.value) for item in value.keywords})
    training_tree = ast.parse((source/"training.py").read_text())
    methods = next(ast.literal_eval(node.value) for node in training_tree.body if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "METHODS" for t in node.targets))
    spec = methods[receipt["method"]]
    # This repository's causal prefix builder exposes four numerical and one context feature.
    dims = {record["metadata_dim"] for record in dataset["records"].values()}
    if len(dims) != 1: raise ValueError("Dataset metadata dimensions are inconsistent")
    expected.update(numerical_dim=4, metadata_dim=next(iter(dims)), context_dim=1,
                    hurdle=cfg.get("hurdle", True), gate_mode=spec.get("gate_mode", "learned"))
    expected.update(cfg.get("model", {}))
    if spec.get("residual_prior"): expected["residual_prior"] = True
    if spec.get("latent_persistence"): expected["latent_persistence"] = True
    if spec.get("image_encoder_type"): expected["image_encoder_type"] = spec["image_encoder_type"]
    if spec.get("safe_residual_gate"): expected["safe_residual_gate"] = True
    for flag in ("temporal_delta_fusion", "exact_safe_median", "learned_numerical_anchor",
                 "temporal_rate_normalization"):
        if spec.get(flag): expected[flag] = True
    if "image_encoder_type" in expected:
        channels={record["image_channels"] for record in dataset["records"].values()}
        if len(channels)!=1:raise ValueError("Dataset image channel counts are inconsistent")
        expected["image_channels"]=next(iter(channels))
    if json.loads(json.dumps(expected)) != receipt["model_config"]:
        raise ValueError("Model configuration differs from frozen defaults, method and declared overrides")


def audit_distribution(run, name, rows, cfg, method, model_config):
    path = run/f"distribution_{name}.npz"
    identities = list(dict.fromkeys((row["group"], row["specimen"], row["field"]) for row in rows))
    shape = (len(identities), len(cfg["future_times"]))
    components = 1 if method == "convlstm" else 2
    with np.load(path, allow_pickle=False) as arrays:
        expected_fields = {"mu", "sigma", "weights", "zero_logit", "failure"}
        safe_fields = {
            "correction_gate", "support_score", "baseline_point", "proposed_correction", "safe_point"
        }
        safe_residual = bool(model_config.get("safe_residual_gate"))
        if safe_residual:
            expected_fields.update(safe_fields)
        if set(arrays.files) != expected_fields:
            raise ValueError("Distribution archive fields differ from the declared schema")
        for key in ("mu", "sigma", "weights"):
            if arrays[key].shape != shape+(components,):
                raise ValueError(f"Distribution {key} shape differs from prediction inventory")
        if arrays["zero_logit"].shape != shape or arrays["failure"].shape != (shape[0],) or arrays["failure"].dtype != np.bool_:
            raise ValueError("Distribution hurdle/failure shapes or dtype are invalid")
        success = ~arrays["failure"]
        for key in ("mu", "sigma", "weights", "zero_logit"):
            if not np.isfinite(arrays[key][success]).all():
                raise ValueError("Successful distribution contains nonfinite parameters")
        if np.any(arrays["sigma"][success] <= 0) or np.any(arrays["weights"][success] < 0) or not np.allclose(arrays["weights"][success].sum(-1), 1., atol=1e-6):
            raise ValueError("Successful distribution has invalid scales or mixture weights")
        if safe_residual:
            for key in safe_fields:
                if arrays[key].shape != shape or not np.isfinite(arrays[key][success]).all():
                    raise ValueError(f"Safe-residual field {key} has an invalid shape or value")
            maximum = cfg.get("model", {}).get("safe_gate_max", 0.5)
            if (np.any(arrays["correction_gate"][success] < 0)
                    or np.any(arrays["correction_gate"][success] > maximum + 1e-7)
                    or np.any(arrays["support_score"][success] < 0)
                    or np.any(arrays["support_score"][success] > 1 + 1e-7)
                    or np.any(arrays["baseline_point"][success] < 0)
                    or np.any(arrays["safe_point"][success] < 0)):
                raise ValueError("Safe-residual gate, support, or point values are outside their contract")
            reconstructed = arrays["baseline_point"] + arrays["correction_gate"] * arrays["proposed_correction"]
            if not np.allclose(arrays["safe_point"][success], reconstructed[success], rtol=1e-6, atol=1e-7):
                raise ValueError("Safe-residual point does not match the retained gated correction")
        failures_by_id = dict(zip(identities, arrays["failure"].tolist()))
        if any(row["failure"] != failures_by_id[(row["group"], row["specimen"], row["field"])] for row in rows):
            raise ValueError("Distribution and forecast failure flags disagree")
    bind_file(path)


def grouped_errors(rows, power=1):
    fields, specimens, groups = {}, {}, {}
    for row in rows:
        key = (row["group"], row["specimen"], row["field"])
        fields.setdefault(key, []).append(abs(row["prediction"] - row["target"]) ** power)
    for (group, specimen, field), values in fields.items():
        specimens.setdefault((group, specimen), []).append(float(np.mean(values)))
    for (group, specimen), values in specimens.items():
        groups.setdefault(group, []).append(float(np.mean(values)))
    return {group: float(np.mean(values)) for group, values in groups.items()}


def audit_predictions(run, receipt, cfg, splits, dataset, legacy):
    predictions, evaluations = receipt.get("predictions"), receipt.get("evaluations")
    if not isinstance(predictions, dict) or not predictions or set(predictions) != set(evaluations or {}):
        raise ValueError("Prediction pointers and evaluation keys must be identical and nonempty")
    for name, pointer in predictions.items():
        path = contained(run, pointer); rows = read_json(path)
        if not isinstance(rows, list):
            problem(path, "Predictions must be a row list"); continue
        role = name.split("_", 1)[0]
        if role not in splits:
            problem(path, "Evaluation role is absent from protocol"); continue
        expected = None
        if dataset is not None:
            expected = {(g, s, f, float(h)): record
                        for (g, s, f), record in dataset["records"].items() if g in splits[role]
                        for h in cfg["future_times"]}
        seen, eligible, good = set(), [], []
        for row in rows:
            try:
                cutoff, target_time = row["cutoff"], row["target_time"]
                if not finite(cutoff) or not finite(target_time) or target_time <= cutoff:
                    raise ValueError("Nonfinite or nonprospective clock")
                if not equal_number(cutoff, cfg["cutoff"]) or target_time not in cfg["future_times"]:
                    raise ValueError("Forecast clock differs from configuration")
                key = (row["group"], row["specimen"], row["field"], float(target_time))
                if key in seen or row["group"] not in splits[role]:
                    raise ValueError("Duplicate row or wrong evaluation group")
                seen.add(key)
                if not isinstance(row["eligible"], bool) or not isinstance(row["failure"], bool):
                    raise ValueError("Eligibility/failure flags are not booleans")
                if expected is not None:
                    if key not in expected:
                        raise ValueError("Trajectory/horizon is not in the verified dataset")
                    record = expected[key]; index = np.flatnonzero(np.abs(record["times"] - target_time) <= 1e-4)
                    observed = bool(len(index) == 1 and record["target_mask"][index[0]])
                    if observed != row["eligible"]:
                        raise ValueError("Eligibility differs from the dataset")
                    if observed and not equal_number(float(record["target"][index[0]]), row.get("target")):
                        raise ValueError("Target differs from the dataset")
                if row["eligible"]:
                    if not finite(row.get("target")) or row["target"] < 0:
                        raise ValueError("Eligible target is missing/nonfinite/negative")
                    eligible.append(row)
                    if not row["failure"]:
                        if not finite(row.get("prediction")):
                            raise ValueError("Successful prediction is missing or nonfinite")
                        good.append(row)
            except (KeyError, ValueError, TypeError) as error:
                problem(path, str(error))
        if expected is not None and seen != set(expected):
            problem(path, "Forecast row inventory is incomplete or includes extra rows")
        metric = evaluations[name]; errors = grouped_errors(good)
        mae = float(np.mean(list(errors.values()))) if errors else None
        mse = grouped_errors(good, power=2)
        rmse = float(np.sqrt(np.mean(list(mse.values())))) if mse else None
        checks = {"mae": mae, "rmse": rmse, "eligible_labels": len(eligible),
                  "scored_labels": len(good), "failed_labels": len(eligible)-len(good)}
        for key, value in checks.items():
            if not equal_number(metric.get(key), value):
                problem(path, f"Recorded {key} differs from prediction rows")
        if metric.get("group_mae") is None or set(metric["group_mae"]) != set(errors) or any(
                not equal_number(metric["group_mae"][g], errors[g]) for g in errors):
            problem(path, "Recorded group MAEs differ from prediction rows")
        if not legacy or "all_case_mae" in metric:
            expected_all = mae if len(good) == len(eligible) else None
            if not equal_number(metric.get("all_case_mae"), expected_all):
                problem(path, "All-case MAE hides a failed forecast or differs from rows")
        audit_distribution(run, name, rows, cfg, receipt["method"], receipt["model_config"])


def audit_run(run, method, seed, cfg, protocol_path, protocol, dataset, provenance):
    receipt_path, failure_path = run/"receipt.json", run/"failure.json"
    if failure_path.exists():
        seen_failures.add(failure_path.resolve())
        value = read_json(failure_path)
        failures.append({"path": relative(failure_path), "failure": value})
        if not isinstance(value, dict) or value.get("seed") != seed or not value.get("error") or not value.get("type"):
            problem(failure_path, "Failure receipt lacks its declared seed, error, or type")
            return "invalid"
        # Failed-run artifacts are preserved as bytes, never validated as successful training.
        for path in run.iterdir():
            if path.is_file(): bind_file(path)
        if receipt_path.exists(): problem(receipt_path, "Completed receipt conflicts with a retained failure")
        else: return "failed"
    if not receipt_path.exists(): return "missing"
    seen_receipts.add(receipt_path.resolve()); before = len(problems)
    receipt = read_json(receipt_path)
    if not isinstance(receipt, dict): return "invalid"
    try:
        if receipt.get("status") != "completed" or receipt.get("method") != method or receipt.get("seed") != seed:
            raise ValueError("Receipt status/method/seed differs from its declared matrix slot")
        if receipt.get("configuration") != cfg or receipt.get("splits") != protocol["splits"]:
            raise ValueError("Receipt configuration or split roles differ from the owning protocol")
        if not isinstance(receipt.get("model_config"), dict): raise ValueError("Missing model configuration")
        if dataset is not None: audit_model_config(receipt, cfg, protocol_path, dataset)
        if provenance == "receipt_bound":
            for key in ("source_sha256", "dataset_content_sha256"):
                if receipt.get(key) != protocol.get(key) or not receipt.get(key):
                    raise ValueError(f"Receipt {key} differs from the owning protocol")
            if receipt.get("protocol_sha256") != sha(protocol_path):
                raise ValueError("Receipt protocol hash differs from its owning protocol")
        checkpoint = run/"checkpoint.pt"
        if not receipt.get("checkpoint_sha256") or sha(checkpoint) != receipt["checkpoint_sha256"]:
            raise ValueError("Checkpoint hash differs from receipt")
        bind_file(checkpoint)
        if cfg.get("warm_start_suite"):
            initialization=receipt.get("initialization") or {}
            initial_path=contained(ROOT,str(Path(cfg["warm_start_suite"])/method/f"seed_{seed}"/"checkpoint.pt"))
            old_receipt=read_json(initial_path.parent/"receipt.json")
            if initialization.get("path")!=relative(initial_path) or sha(initial_path)!=initialization.get("sha256") or old_receipt.get("checkpoint_sha256")!=initialization.get("sha256"):
                raise ValueError("Warm-start checkpoint provenance differs from the declared initialization")
            if old_receipt.get("splits")!=protocol["splits"] or old_receipt.get("selected_epoch")!=initialization.get("selected_epoch"):
                raise ValueError("Warm-start roles or checkpoint selection differ")
            bind_file(initial_path)
        audit_history(run, receipt, cfg)
        audit_predictions(run, receipt, cfg, protocol["splits"], dataset, provenance == "legacy_smoke_partial")
    except (OSError, ValueError, TypeError, KeyError, StopIteration, SyntaxError) as error:
        problem(receipt_path, str(error))
    if len(problems) != before: return "invalid"
    verified[relative(receipt_path)] = {"provenance": provenance, "method": method, "seed": seed,
                                      "protocol": relative(protocol_path)}
    return "completed"


def audit_matrix(directory, protocol_path, protocol, slots, provenance, summary_name=None):
    declared_run_dirs.update(slot[0].resolve() for slot in slots)
    before = len(problems); legacy = provenance == "legacy_smoke_partial"
    source_snapshot(protocol_path, protocol, legacy)
    dataset = dataset_registry.get(protocol.get("dataset_content_sha256"))
    if dataset is None and not legacy: problem(protocol_path, "Content digest does not match any verified local dataset")
    if legacy:
        limitations.append(f"{relative(directory)}: legacy smoke receipts lack per-run source/data/protocol hashes")
    if provenance == "derived_protocol_bound":
        limitations.append(f"{relative(directory)}: tuning receipts lack per-run provenance hashes; config/splits are verified against the retained tuning protocol and source/data snapshots, without rewriting receipts")
    groups = [group for values in protocol["splits"].values() for group in values]
    if len(groups) != len(set(groups)): problem(protocol_path, "Split roles overlap or repeat a group")
    if dataset is not None and set(groups) != {identity[0] for identity in dataset["records"]}:
        problem(protocol_path, "Split roles do not partition the verified dataset")
    owner_valid = len(problems) == before
    counts, missing, invalid = Counter(), [], []
    for run, method, seed, cfg in slots:
        status = audit_run(run, method, seed, cfg, protocol_path, protocol, dataset, provenance)
        if status == "completed" and not owner_valid:
            verified.pop(relative(run/"receipt.json"), None)
            status = "invalid"
        counts[status] += 1
        if status == "missing": missing.append(relative(run))
        if status == "invalid": invalid.append(relative(run))
    summary = directory/summary_name if summary_name else None
    if summary and not summary.exists(): pending_completion_reports.append(relative(summary))
    if summary and summary.exists():
        value = read_json(summary)
        if isinstance(value, dict) and (value.get("planned_runs") != len(slots)
                or value.get("completed_runs") != counts["completed"]
                or len(value.get("failed_runs", [])) != counts["failed"]):
            problem(summary, "Summary counts differ from the declared method/seed matrix")
        if missing: problem(summary, "Final summary exists while declared runs are missing")
    state = "in_progress" if missing or summary and not summary.exists() else "completed_with_failures" if counts["failed"] else "complete"
    if len(problems) != before or invalid: state = "integrity_failed"
    suites.append({"path": relative(directory), "protocol": relative(protocol_path), "status": state,
                   "provenance": provenance, "planned_runs": len(slots), **dict(counts), "missing_runs": missing})


# Build a content registry before binding experiment protocols.
manifest_paths = {*(ROOT/"data/public").glob("processed_index*/manifest.json"),
                  *(path for path in (ROOT/"results").rglob("dataset/manifest.json") if retained_result(path))}
for manifest_path in sorted(manifest_paths): register_dataset(manifest_path)
for protocol_path in sorted(path for path in (ROOT/"results").rglob("protocol.json") if retained_result(path)):
    protocol = read_json(protocol_path)
    if not isinstance(protocol, dict) or "config" not in protocol or "splits" not in protocol: continue
    cfg, directory = protocol["config"], protocol_path.parent
    try:
        slots = [(directory/method/f"seed_{seed}", method, seed, cfg)
                 for method in cfg["methods"] for seed in cfg["seeds"]]
        if len(slots) != len({slot[0] for slot in slots}): raise ValueError("Duplicate method/seed slots")
        historical_subsets = {
            "results/evolution_20261126/matrix",
            "results/evolution_20261126/transfer_frozen",
            "results/evolution_20261126/model_package/image",
            "results/evolution_20261126/model_package/numerical",
        }
        historical_subset = relative(directory) in historical_subsets
        if historical_subset:
            declared = len(slots)
            slots = [slot for slot in slots if (slot[0]/"receipt.json").exists() or (slot[0]/"failure.json").exists()]
            limitations.append(
                f"{relative(protocol_path)}: retained historical/delivery subset audits {len(slots)}/{declared} "
                "declared slots; absent slots are superseded or intentionally excluded from the selected model package"
            )
        aggregate_summary_suites = {
            "results/evolution_20261126/matrix_repaired_v2",
            "results/evolution_20261126/transfer_finetuned_v2",
        }
        aggregate_summary = relative(directory) in aggregate_summary_suites
        provenance = "legacy_smoke_partial" if directory.name == "engineering_smoke_v1" else "receipt_bound"
        audit_matrix(directory, protocol_path, protocol, slots, provenance,
                     None if historical_subset or aggregate_summary else "summary.json")
    except (KeyError, TypeError, ValueError) as error: problem(protocol_path, str(error))
for protocol_path in sorted(path for path in (ROOT/"results").rglob("tuning_protocol.json") if retained_result(path)):
    protocol = read_json(protocol_path)
    if not isinstance(protocol, dict): continue
    directory, slots = protocol_path.parent, []
    for method, candidates in protocol["candidates"].items():
        slots.extend((directory/"trials"/method/f"candidate_{index}"/f"seed_{seed}", method, seed, cfg)
                     for index, cfg in enumerate(candidates) for seed in protocol["search_seeds"])
    selected_path = directory/"selected_configurations.json"
    selected = read_json(selected_path) if selected_path.exists() else None
    if selected is not None:
        for method, cfg in selected.items():
            comparable = {**cfg, "evaluation_roles": ["select"]}
            if comparable not in protocol["candidates"].get(method, []):
                problem(selected_path, "Final configuration is not a declared search candidate")
            slots.extend((directory/"final"/method/f"seed_{seed}", method, seed, cfg)
                         for seed in protocol["final_seeds"])
    else:
        limitations.append(f"{relative(directory)}: final configurations are not selected; final matrix remains pending")
        slots.extend((directory/"final"/method/f"seed_{seed}", method, seed, None)
                     for method in protocol["candidates"] for seed in protocol["final_seeds"])
    audit_matrix(directory, protocol_path, protocol, slots, "derived_protocol_bound")
    completion_path = directory/"completion.json"
    if not completion_path.exists(): pending_completion_reports.append(relative(completion_path))
    if completion_path.exists():
        completion = read_json(completion_path)
        if not isinstance(completion, dict): continue
        for stage, part in (("search", "trials"), ("final", "final")):
            stage_slots = [slot for slot in slots if part in slot[0].relative_to(directory).parts]
            completed = sum(relative(slot[0]/"receipt.json") in verified for slot in stage_slots)
            if completion.get(f"planned_{stage}_runs") != len(stage_slots) or completion.get(f"completed_{stage}_runs") != completed:
                problem(completion_path, f"{stage} completion count differs from retained slots")
            failure_count = sum((slot[0]/"failure.json").exists() for slot in stage_slots)
            if f"failed_{stage}_runs" in completion and completion[f"failed_{stage}_runs"] != failure_count:
                problem(completion_path, f"{stage} failure count differs from retained slots")

# Bind the nine sensitivity folds to their frozen allocation and aggregate receipt.
shift_path = ROOT/"results/public_shifts/summary.json"
if shift_path.exists():
    shift_summary = read_json(shift_path)
    allocation_path = ROOT/"protocols/public_index_final/audit.json"
    allocation = read_json(allocation_path)
    if isinstance(shift_summary, dict) and isinstance(allocation, dict):
        folds = shift_summary.get("folds", [])
        expected_folds = {fold["name"]: fold for fold in allocation["folds"]}
        if len(folds) != len(expected_folds) or {fold["name"] for fold in folds} != set(expected_folds):
            problem(shift_path, "Aggregate fold inventory differs from the frozen allocation")
        complete, completed_runs = 0, 0
        for fold in folds:
            directory = shift_path.parent/fold["name"]
            own = read_json(directory/"protocol.json")
            own_summary = read_json(directory/"summary.json")
            if not isinstance(own, dict) or not isinstance(own_summary, dict): continue
            if own.get("splits") != expected_folds.get(fold["name"], {}).get("splits"):
                problem(directory/"protocol.json", "Shift split differs from the frozen allocation")
            if fold.get("summary") != own_summary or fold.get("exit_code") != 0:
                problem(shift_path, "Aggregate fold summary differs from its retained suite or exit code")
            complete += int(not own_summary.get("failed_runs"))
            completed_runs += own_summary.get("completed_runs", 0)
        if shift_summary.get("completed_folds") != complete or shift_summary.get("completed_seed_runs") != completed_runs:
            problem(shift_path, "Aggregate fold/run counts differ from retained suites")

# Validate the separate segmentation-development receipt class. These are not
# forecasting method/seed slots and must never inflate the training-run count.
for segmentation_registry_path, expected_names in (
    (ROOT/"data_registry/segmentation_bottleneck_receipt_20261130.json",
     {"v1_unaugmented", "v2_augmented", "v3_closure_aware_selected"}),
    (ROOT/"data_registry/segmentation_extension_receipt_20261201.json", {"v4_resolution"}),
):
    if segmentation_registry_path.exists():
        segmentation_registry = read_json(segmentation_registry_path)
        before = len(problems)
        if not isinstance(segmentation_registry, dict) or segmentation_registry.get("status") != "engineering_bridge_completed_confirmation_still_blocked":
            problem(segmentation_registry_path, "Unexpected segmentation bottleneck status")
        else:
            download_receipt_path = ROOT/"data_registry/huvec_skov3_download_receipt.json"
            download_receipt = read_json(download_receipt_path)
            dataset_rows = [row for row in download_receipt.get("artifacts", []) if row.get("name") == "dataset.zip"]
            if len(dataset_rows) != 1 or dataset_rows[0].get("sha256") != segmentation_registry.get("archive_sha256"):
                problem(segmentation_registry_path, "Segmentation archive digest differs from the verified download receipt")
            manifest_path = ROOT/"data_registry/huvec_skov3_segmentation_manifest.csv"
            runs = segmentation_registry.get("development_runs")
            if not isinstance(runs, list) or {row.get("name") for row in runs if isinstance(row, dict)} != expected_names:
                problem(segmentation_registry_path, "Segmentation run inventory differs from its declared registry")
                runs = []
            for row in runs:
                try:
                    receipt_path = contained(ROOT, row["path"])
                    if not receipt_path.is_relative_to((ROOT/"results").resolve()):
                        raise ValueError("Segmentation receipt must remain below results")
                    receipt = read_json(receipt_path)
                    if not isinstance(receipt, dict):
                        raise ValueError("Unreadable segmentation receipt")
                    seen_receipts.add(receipt_path.resolve())
                    if receipt.get("status") != "completed_development_only":
                        raise ValueError("Unexpected segmentation receipt status")
                    checkpoint = receipt_path.parent/"checkpoint.pt"
                    if row.get("checkpoint_sha256") != receipt.get("checkpoint_sha256") or sha(checkpoint) != row.get("checkpoint_sha256"):
                        raise ValueError("Segmentation checkpoint digest differs from the compact/raw receipts")
                    checks = {
                        "huvec_group_mean_dice": receipt["validation"]["group_mean_dice"],
                        "skov3_group_mean_dice": receipt["skov3_transfer"]["group_mean_dice"],
                        "skov3_closed_negative_specificity": receipt["skov3_transfer"]["closed_negative_specificity"],
                        "skov3_coverage": receipt["skov3_transfer"]["coverage"],
                    }
                    optional_checks = {
                        "skov3_group_mean_iou": receipt["skov3_transfer"].get("group_mean_iou"),
                        "skov3_accepted_group_mean_dice": receipt["skov3_transfer"].get("accepted_group_mean_dice"),
                        "mean_mask_control_group_mean_dice": receipt["skov3_comparators"].get("mean_huvec_training_mask_group_mean_dice"),
                        "empty_mask_control_group_mean_dice": receipt["skov3_comparators"].get("empty_mask_group_mean_dice"),
                    }
                    checks.update({key: value for key, value in optional_checks.items() if key in row})
                    if any(not equal_number(row.get(key), value) for key, value in checks.items()):
                        raise ValueError("Compact segmentation metrics differ from the raw receipt")
                    protocol_path = receipt_path.parent/"protocol.json"
                    protocol = read_json(protocol_path)
                    if not isinstance(protocol, dict):
                        raise ValueError("Unreadable segmentation protocol")
                    if protocol.get("status") != "frozen_segmentation_development" or protocol.get("archive_sha256") != segmentation_registry["archive_sha256"]:
                        raise ValueError("Segmentation protocol status or archive digest differs")
                    if protocol.get("manifest_sha256") != sha(manifest_path):
                        raise ValueError("Segmentation protocol manifest digest differs")
                    for artifact in (checkpoint, receipt_path.parent/"history.json", receipt_path.parent/"MODEL_CARD.md"):
                        bind_file(artifact)
                    verified_segmentation_receipts.append(relative(receipt_path))
                except (KeyError, OSError, TypeError, ValueError) as error:
                    problem(segmentation_registry_path, str(error))
        if len(problems) != before:
            verified_segmentation_receipts.clear()

# Validate the separate 3 December raw-automation matrix. These segmentation
# fits share one frozen protocol and summary rather than the forecasting
# method/seed directory contract above, so they are counted in their own class.
automation_directory = ROOT / "results/raw_automation_mps_20261203"
if automation_directory.exists():
    automation_protocol_path = automation_directory / "protocol.json"
    automation_summary_path = automation_directory / "summary.json"
    automation_protocol = read_json(automation_protocol_path)
    automation_summary = read_json(automation_summary_path)
    before = len(problems)
    try:
        matrix = automation_protocol["matrix"]
        expected = {(row["seed"], row["robust"], row["area"]) for row in matrix}
        fits = automation_summary["fits"]
        observed = {(row["seed"], row["robust"], row["area"]) for row in fits}
        if len(matrix) != len(expected) or observed != expected:
            raise ValueError("Raw-automation matrix differs from its frozen declaration")
        if automation_summary.get("declared_fits") != len(matrix) or automation_summary.get("completed_fits") != len(fits):
            raise ValueError("Raw-automation completion counts differ from the frozen matrix")
        if automation_protocol.get("protected_confirmation") is not False or automation_summary.get("protected_confirmation") is not False:
            raise ValueError("Raw-automation development matrix has an unexpected confirmation label")
        split_path = automation_directory / "splits.json"
        frozen_split_protocol = ROOT / "results/scratch_segmenter_v4_resolution_20261201/protocol.json"
        if sha(frozen_split_protocol) != automation_protocol.get("fixed_split_sha256"):
            raise ValueError("Raw-automation frozen split protocol digest changed")
        bind_file(split_path)
        bind_file(frozen_split_protocol)
        for source_name, expected_hash in automation_protocol["source_hashes"].items():
            snapshot = automation_directory / Path(source_name).name
            if sha(snapshot) != expected_hash:
                raise ValueError(f"Raw-automation source snapshot changed: {snapshot.name}")
            bind_file(snapshot)
        for fit in fits:
            run = automation_directory / fit["fit"]
            receipt_path = run / "receipt.json"
            receipt = read_json(receipt_path)
            seen_receipts.add(receipt_path.resolve())
            if receipt.get("status") != "completed_exposed_development_fit" or fit.get("status") != receipt.get("status"):
                raise ValueError(f"Unexpected raw-automation status for {fit['fit']}")
            if fit.get("reload_max_error") != 0:
                raise ValueError(f"Checkpoint reload parity failed for {fit['fit']}")
            history = read_json(run / "history.json")
            if not isinstance(history, list) or len(history) != automation_protocol["epochs"]:
                raise ValueError(f"Raw-automation history is incomplete for {fit['fit']}")
            selected = min(history, key=lambda row: row["acquisition_validation_objective"])
            if selected.get("epoch") != fit.get("selected_epoch"):
                raise ValueError(f"Raw-automation checkpoint selection changed for {fit['fit']}")
            if any(not finite(row.get("gradient_norm_min")) or row["gradient_norm_min"] <= 0
                   or not finite(row.get("gradient_norm_max")) for row in history):
                raise ValueError(f"Raw-automation gradient history is invalid for {fit['fit']}")
            for name, expected_hash in receipt.get("artifacts", {}).items():
                artifact = run / name
                if sha(artifact) != expected_hash:
                    raise ValueError(f"Raw-automation artifact changed for {fit['fit']}: {name}")
                bind_file(artifact)
            if receipt.get("checkpoint_sha256") != receipt.get("artifacts", {}).get("checkpoint.pt"):
                raise ValueError(f"Raw-automation checkpoint binding changed for {fit['fit']}")
            verified_automation_receipts.append(relative(receipt_path))
    except (KeyError, OSError, TypeError, ValueError) as error:
        problem(automation_summary_path, str(error))
    if len(problems) != before:
        verified_automation_receipts.clear()

# Classify other receipt schemas rather than silently counting/skipping them.
other_receipts = []
try:
    p1_pilot_rows = validate_p1_pilot(ROOT)
    p1_pilot_by_receipt = {
        (row["run"] / "receipt.json").resolve(): row for row in p1_pilot_rows
    }
except (KeyError, OSError, TypeError, ValueError) as error:
    problem(ROOT / P1_PILOT_TERMINAL, str(error))
    p1_pilot_by_receipt = {}
for path in sorted(path for path in (ROOT/"results").rglob("receipt.json") if retained_result(path)):
    if path.resolve() in seen_receipts: continue
    if path.parent.resolve() in declared_run_dirs:
        published_during_audit.append(relative(path))
        continue  # This declared slot was pending when visited; validate on the next audit.
    value = read_json(path)
    relative_path = relative(path)
    is_p1_cpu_smoke = (
        relative_path.startswith("results/conference_ready_20261207/P1/compute_pilot_cpu_smoke_")
        and isinstance(value, dict)
        and value.get("status") == "completed"
        and value.get("evidence_type") == "engineering_smoke_only"
        and value.get("device") == "cpu"
        and value.get("precision") == "fp32"
        and value.get("configuration", {}).get("evaluation_roles") == ["select"]
        and set(value.get("evaluations", {})) == {"select_clean"}
    )
    if is_p1_cpu_smoke:
        checkpoint = path.parent / "checkpoint.pt"
        if not checkpoint.is_file():
            limitations.append(
                f"{relative_path}: engineering-only checkpoint is excluded by repository policy; "
                "the tracked receipt retains its digest"
            )
            bind_file(path)
            other_receipts.append(relative_path)
        elif value.get("checkpoint_sha256") != sha(checkpoint):
            problem(path, "P1 engineering smoke checkpoint binding changed")
        else:
            bind_file(checkpoint)
            bind_file(path)
            other_receipts.append(relative_path)
    elif path.resolve() in p1_pilot_by_receipt:
        pilot = p1_pilot_by_receipt[path.resolve()]
        try:
            audit_history(pilot["run"], value, value["configuration"])
            audit_predictions(
                pilot["run"],
                value,
                value["configuration"],
                value["splits"],
                None,
                False,
            )
            for artifact in pilot["artifacts"]:
                bind_file(artifact)
            verified_compute_pilot_receipts.append(relative_path)
            other_receipts.append(relative_path)
        except (KeyError, OSError, TypeError, ValueError) as error:
            problem(path, f"Invalid P1 CUDA compute-qualification receipt: {error}")
    elif isinstance(value, dict) and ("model_config" in value or (path.parent/"checkpoint.pt").exists()):
        problem(path, "Training receipt is outside any declared method/seed matrix")
    else:
        other_receipts.append(relative_path)
for path in sorted(path for path in (ROOT/"results").rglob("failure.json") if retained_result(path)):
    if path.resolve() not in seen_failures:
        if path.parent.resolve() in declared_run_dirs: published_during_audit.append(relative(path))
        else:
            value = read_json(path)
            if isinstance(value, dict) and ("seed" in value or "method" in value or (path.parent/"checkpoint.pt").exists()):
                problem(path, "Training failure receipt is outside every declared method/seed matrix")
            else:
                other_receipts.append(relative(path))

invalid_path = ROOT/"results/invalidated_runs.json"
invalidation = read_json(invalid_path) if invalid_path.exists() else {"runs": []}
invalidated, replacements = set(), []
for entry in (invalidation or {}).get("runs", []):
    try:
        original = contained(ROOT, entry["receipt"]); key = relative(original)
        if key in invalidated or not original.exists() or not entry.get("scientific_validity") or not entry.get("reason"):
            raise ValueError("Invalidation must name a unique existing receipt with a validity code and reason")
        invalidated.add(key)
        if key not in verified: raise ValueError("Invalidation points to a receipt that failed integrity validation")
        replacement = contained(ROOT, entry["replacement_suite"])
        old = json.loads(original.read_text()); new_path = replacement/old["method"]/f"seed_{old['seed']}"/"receipt.json"
        new_protocol_path = replacement/"protocol.json"
        state = "pending"
        if new_protocol_path.exists():
            new_protocol = read_json(new_protocol_path)
            old_protocol = json.loads((ROOT/verified[key]["protocol"]).read_text())
            if any(new_protocol[k] != old_protocol[k] for k in ("splits", "dataset_content_sha256")):
                raise ValueError("Replacement changed the original dataset or split roles")
            def strip(cfg):
                return {k: v for k, v in cfg.items() if k not in {"methods", "experiment_note"}}

            if strip(new_protocol["config"]) != strip(old_protocol["config"]):
                raise ValueError("Replacement changes more than the declared method/note configuration")
            state = "completed" if relative(new_path) in verified else "pending"
        replacements.append({"original": key, "replacement": relative(new_path), "status": state})
    except (KeyError, ValueError, TypeError) as error: problem(invalid_path, str(error))

resolution_path = ROOT/"data/public/source/source_integrity_resolution.json"
resolution = read_json(resolution_path) or {}
if resolution.get("status") != "resolved_no_dataset_mutation" or resolution.get("all_31_conversion_source_hashes_match_final_manifest") is not True:
    problem(resolution_path, "Raw source transfer ambiguity is unresolved")
for check in resolution.get("checks", []):
    if not (check.get("same_as_frozen_source") is True and check.get("fresh_size") == check.get("expected_bytes")
            and check.get("fresh_sha256") == check.get("current_sha256") == check.get("final_manifest_sha256")):
        problem(resolution_path, "Independent source recheck is inconsistent")

continuation_path=ROOT/"results/continuation_20261119/plan.json"
if continuation_path.exists():
    continuation=read_json(continuation_path)
    for entry in continuation["suites"]:
        config_path=contained(ROOT,entry["config"]);dataset_manifest=contained(ROOT,str(Path(entry["dataset"])/"manifest.json"))
        if sha(config_path)!=entry["config_sha256"] or sha(dataset_manifest)!=entry["dataset_manifest_sha256"]:
            problem(continuation_path,"Frozen continuation input changed")
        bind_file(config_path);bind_file(dataset_manifest)
        expected_protocol=ROOT/"results"/entry["name"]/"protocol.json"
        if not expected_protocol.exists():pending_completion_reports.append(relative(expected_protocol))
        else:
            matching=[s for s in suites if s["protocol"]==relative(expected_protocol)]
            if len(matching)!=1 or matching[0]["planned_runs"]!=entry["planned_runs"]:
                problem(expected_protocol,"Continuation slot count differs from frozen plan")
    # Bind the pre-execution source amendments and enforce their intended suites.
    continuation_dir=continuation_path.parent
    amendment_names=("source_amendment_before_residual_runs.json","sampling_amendment_before_residual_runs.json")
    amendments=[read_json(continuation_dir/name) for name in amendment_names]
    if all(isinstance(a,dict) for a in amendments):
        if amendments[0]["new_source_sha256"]!=amendments[1]["old_source_sha256"]:
            problem(continuation_path,"Source amendment chain is discontinuous")
        for amendment in amendments:
            preserved=continuation_dir/amendment["original_source_preserved"]/"ca_jepa"
            digest=hashlib.sha256()
            for path in sorted(preserved.glob("*.py")):
                raw=path.read_bytes();digest.update(path.name.encode());digest.update(raw);bind_file(path,raw)
            if digest.hexdigest()!=amendment["old_source_sha256"]:
                problem(preserved,"Preserved pre-amendment source differs from its recorded hash")
            if amendment.get("residual_runs_started_at_amendment")!=0 or not amendment.get("configuration_and_data_unchanged"):
                problem(continuation_path,"Amendment is not declared before residual execution")
        for entry in continuation["suites"]:
            protocol_path=ROOT/"results"/entry["name"]/"protocol.json"
            if protocol_path.exists():
                protocol=read_json(protocol_path)
                expected=amendments[0]["old_source_sha256"] if "legacy" in entry["name"] else amendments[-1]["new_source_sha256"]
                if protocol.get("source_sha256")!=expected:
                    problem(protocol_path,"Suite source differs from the declared pre-execution amendment")
    resolution_audit=read_json(ROOT/"data/public/processed_index_256/acquisition_audit.json")
    if resolution_audit.get("converted_movies")!=31 or resolution_audit.get("failures") or not resolution_audit.get("redecoded_from_original_archives"):
        problem(continuation_path,"256-pixel conversion did not complete for all source movies")
    low=read_json(ROOT/"data/public/processed_index/manifest.json")
    high=read_json(ROOT/"data/public/processed_index_256/manifest.json")
    low_records={r["experiment_id"]:r for r in low["records"]}
    for record in high["records"]:
        old=low_records.get(record["experiment_id"])
        if old is None:
            problem(continuation_path,"Resolution dataset identity changed");continue
        for key in ("experiment_id","specimen_id","field_id","condition","source"):
            if record[key]!=old[key]:problem(continuation_path,"Resolution changed trajectory metadata")
        with np.load(ROOT/"data/public/processed_index"/old["file"],allow_pickle=False) as small, np.load(ROOT/"data/public/processed_index_256"/record["file"],allow_pickle=False) as large:
            for key in ("times","target","target_mask","image_mask","metadata"):
                if not np.array_equal(small[key],large[key]):problem(continuation_path,"Resolution changed labels, masks, clocks or descriptors")
    comparison_path=continuation_dir/"comparison.json"
    if comparison_path.exists():
        comparison=read_json(comparison_path)
        if comparison.get("status")!="complete":pending_completion_reports.append(relative(comparison_path))
        for name,expected in comparison.get("input_sha256",{}).items():
            path=contained(ROOT,name)
            if sha(path)!=expected:problem(comparison_path,"Continuation analysis input changed: "+name)
            bind_file(path)
    else:pending_completion_reports.append(relative(comparison_path))
    repair_plan_path=continuation_dir/"repair_v3/plan.json"
    if repair_plan_path.exists():
        repair=read_json(repair_plan_path)
        software_path=continuation_dir/"software_verification.json"
        software=read_json(software_path)
        if software.get("status")!="passed" or software.get("source_sha256")!=repair["source_sha256"]:
            problem(software_path,"Software verification does not match the corrected source")
        bind_file(contained(ROOT,software["log"]))
        working_digest=hashlib.sha256()
        for path in sorted((ROOT/"src/ca_jepa").glob("*.py")):
            raw=path.read_bytes();working_digest.update(path.name.encode());working_digest.update(raw);bind_file(path,raw)
        latest_plan_path=ROOT/"results/fourier_20261119/plan.json"
        latest_source=read_json(latest_plan_path)["source_sha256"] if latest_plan_path.exists() else repair["source_sha256"]
        if working_digest.hexdigest()!=latest_source:
            limitations.append(
                f"{relative(repair_plan_path)}: the current source extends the historical frozen source; "
                "historical runs remain checked against their retained source snapshots"
            )
        for entry in repair["suites"]:
            config_path=contained(ROOT,entry["config"]);manifest_path=contained(ROOT,str(Path(entry["dataset"])/"manifest.json"))
            if sha(config_path)!=entry["config_sha256"] or sha(manifest_path)!=entry["dataset_manifest_sha256"]:
                problem(repair_plan_path,"Frozen repair input changed")
            bind_file(config_path);bind_file(manifest_path)
            protocol_path=ROOT/"results"/entry["name"]/"protocol.json"
            if not protocol_path.exists():pending_completion_reports.append(relative(protocol_path))
            else:
                protocol=read_json(protocol_path)
                if protocol.get("source_sha256")!=repair["source_sha256"]:
                    problem(protocol_path,"Repair suite source differs from frozen repair plan")
                matching=[s for s in suites if s["protocol"]==relative(protocol_path)]
                if len(matching)!=1 or matching[0]["planned_runs"]!=entry["planned_runs"]:
                    problem(protocol_path,"Repair run count differs from frozen plan")
                predecessor=read_json(ROOT/"results"/entry["name"].replace("_v3","_v2")/"protocol.json")
                if any(protocol[k]!=predecessor[k] for k in ("config","splits","dataset_content_sha256")):
                    problem(protocol_path,"Disabled-term repair changed the original configuration, splits or dataset")
        final_comparison=continuation_dir/"comparison_v3.json"
        if not final_comparison.exists():pending_completion_reports.append(relative(final_comparison))
        else:
            comparison=read_json(final_comparison)
            if comparison.get("status")!="complete":pending_completion_reports.append(relative(final_comparison))
            for name,expected in comparison.get("input_sha256",{}).items():
                path=contained(ROOT,name)
                if sha(path)!=expected:problem(final_comparison,"Corrected analysis input changed: "+name)
                bind_file(path)
        quantile_check=continuation_dir/"quantile_verification_v3.json"
        if not quantile_check.exists():pending_completion_reports.append(relative(quantile_check))
        else:
            check=read_json(quantile_check)
            if check.get("status")!="passed" or check.get("quantiles_checked",0)<1:
                problem(quantile_check,"Independent continuation quantile checks did not pass")
            for name,expected in check.get("input_sha256",{}).items():
                path=contained(ROOT,name)
                if sha(path)!=expected:problem(quantile_check,"Quantile verification input changed: "+name)
                bind_file(path)
        inference_check=continuation_dir/"inference_verification_v3.json"
        if not inference_check.exists():pending_completion_reports.append(relative(inference_check))
        else:
            check=read_json(inference_check)
            if (check.get("status")!="passed" or check.get("rows_checked",0)<1
                or check.get("source_sha256")!=repair["source_sha256"]
                or check.get("maximum_absolute_difference",float("inf"))>check.get("absolute_tolerance",0)):
                problem(inference_check,"Standalone corrected-checkpoint inference did not pass")
            for name,expected in check.get("input_sha256",{}).items():
                path=contained(ROOT,name)
                if sha(path)!=expected:problem(inference_check,"Inference verification input changed: "+name)
                bind_file(path)
        build_path=ROOT/"results/manuscript_build_v2.json"
        if not build_path.exists():pending_completion_reports.append(relative(build_path))
        else:
            build=read_json(build_path)
            if (build.get("status")!="passed" or build.get("observed_compile_exit_code")!=0
                or build.get("warnings_detected") is not False
                or build.get("all_pages_rendered_and_visually_inspected") is not True
                or build.get("rendered_page_count",0)!=build.get("pages")
                or build.get("pages",0)<1):
                problem(build_path,"Final manuscript build or visual verification is incomplete")
            pdf_path=contained(ROOT,build["pdf"])
            if sha(pdf_path)!=build["pdf_sha256"]:problem(build_path,"Final manuscript PDF changed")
            bind_file(pdf_path);bind_file(contained(ROOT,build["compiler_log"]))
            for item in build.get("inputs",[]):
                path=contained(ROOT,item["path"])
                preserved=ROOT/"reference/release_20261119_residual"/item["path"]
                if preserved.is_file():path=preserved
                if sha(path)!=item["sha256"]:problem(build_path,"Final manuscript input changed: "+item["path"])
                bind_file(path)

fourier_dir=ROOT/"results/fourier_20261119"
if (fourier_dir/"plan.json").exists():
    plan_path=fourier_dir/"plan.json";plan=read_json(plan_path)
    for key,digest_key in (("config","config_sha256"),("splits","split_sha256")):
        path=contained(ROOT,plan[key]);bind_file(path)
        if sha(path)!=plan[digest_key]:problem(plan_path,"Frozen Fourier input changed: "+key)
    manifest_path=contained(ROOT,plan["dataset"]+"/manifest.json");bind_file(manifest_path)
    if sha(manifest_path)!=plan["dataset_manifest_sha256"]:problem(plan_path,"Fourier dataset manifest changed")
    protocol_path=contained(ROOT,plan["suite"]+"/protocol.json")
    if not protocol_path.exists():pending_completion_reports.append(relative(protocol_path))
    else:
        protocol=read_json(protocol_path)
        if (protocol["source_sha256"]!=plan["source_sha256"] or protocol["dataset_content_sha256"]!=plan["dataset_content_sha256"]
            or protocol["splits"]!=read_json(contained(ROOT,plan["splits"]))
            or protocol["config"]!=yaml.safe_load(contained(ROOT,plan["config"]).read_text())):
            problem(plan_path,"Fourier suite differs from its frozen plan")
        matching=[s for s in suites if s["protocol"]==relative(protocol_path)]
        if len(matching)!=1 or matching[0]["planned_runs"]!=plan["planned_runs"]:
            problem(plan_path,"Fourier attempt denominator differs from plan")
    for name,expected_key in (("software_verification.json","software_verification_sha256"),("resource_probe.json","resource_probe_sha256")):
        path=fourier_dir/name;record=read_json(path)
        if (sha(path)!=plan[expected_key] or record.get("status")!="passed" or record.get("source_sha256")!=plan["source_sha256"]):
            problem(path,"Fourier preflight is not bound to the frozen plan")
        if name.startswith("software"):
            log=contained(ROOT,record["log"]);bind_file(log)
            if sha(log)!=record["log_sha256"]:problem(path,"Fourier test log changed")
            for file,expected in record["test_files_sha256"].items():
                target=contained(ROOT,file);bind_file(target)
                if sha(target)!=expected:
                    limitations.append(
                        f"{relative(path)}: historical verified test source changed after the receipt: {file}; "
                        "the current suite is verified separately"
                    )
    for name in ("comparison.json","quantile_verification.json","inference_verification.json","encoder_diagnostics.json",
                 "inference_roundoff_threads_1.json","inference_roundoff_threads_2.json"):
        path=fourier_dir/name
        if not path.exists():pending_completion_reports.append(relative(path));continue
        record=read_json(path)
        if record.get("status") not in ("passed","complete"):problem(path,"Fourier evidence check is incomplete")
        for file,expected in record.get("input_sha256",{}).items():
            target=contained(ROOT,file);bind_file(target)
            if sha(target)!=expected:problem(path,"Fourier analysis input changed: "+file)
        if name=="quantile_verification.json" and record.get("quantiles_checked",0)<1:problem(path,"No Fourier quantiles checked")
        if name=="inference_verification.json":
            if (record.get("rows_checked",0)<1
                or record.get("absolute_tolerance")!=1e-6
                or record.get("relative_tolerance_by_field")!={"disagreement":1e-6}
                or record.get("maximum_absolute_forecast_difference",float("inf"))>1e-6
                or record.get("maximum_normalized_difference",float("inf"))>1):
                problem(path,"Standalone Fourier forecast verification is incomplete")
    build_path=ROOT/"results/manuscript_build_v3.json"
    if not build_path.exists():pending_completion_reports.append(relative(build_path))
    else:
        build=read_json(build_path)
        if (build.get("status")!="passed" or build.get("observed_compile_exit_code")!=0
            or build.get("warnings_detected") is not False or build.get("all_pages_rendered_and_visually_inspected") is not True
            or build.get("rendered_page_count",0)!=build.get("pages") or build.get("pages",0)<1):
            problem(build_path,"Fourier manuscript build or visual verification is incomplete")
        pdf=contained(ROOT,build["pdf"]);bind_file(pdf);bind_file(contained(ROOT,build["compiler_log"]))
        if sha(pdf)!=build["pdf_sha256"]:problem(build_path,"Fourier manuscript PDF changed")
        for item in build["inputs"]:
            target=contained(ROOT,item["path"]);bind_file(target)
            if sha(target)!=item["sha256"]:
                limitations.append(
                    f"{relative(build_path)}: historical manuscript input changed after the v3 receipt: "
                    f"{item['path']}; the retained v3 PDF hash remains checked and v4 inputs are bound separately"
                )

current_build_path=ROOT/"data_registry/manuscript_build_v4.json"
if not current_build_path.exists():pending_completion_reports.append(relative(current_build_path))
else:
    build=read_json(current_build_path)
    if (build.get("status")!="passed" or build.get("observed_compile_exit_code")!=0
        or build.get("warnings_detected") is not False or build.get("all_pages_rendered_and_visually_inspected") is not True
        or build.get("rendered_page_count",0)!=build.get("pages") or build.get("pages",0)<1):
        problem(current_build_path,"Current manuscript build or visual verification is incomplete")
    pdf=contained(ROOT,build["pdf"]);log=contained(ROOT,build["compiler_log"])
    bind_file(pdf);bind_file(log)
    if sha(pdf)!=build["pdf_sha256"]:
        problem(current_build_path,"Current manuscript PDF changed")
    if sha(log)!=build["compiler_log_sha256"]:
        limitations.append(
            f"{relative(current_build_path)}: the shared compiler log was replaced by a later manuscript build; "
            "the retained v4 PDF and all declared inputs remain checked"
        )
    for item in build["inputs"]:
        target=contained(ROOT,item["path"]);bind_file(target)
        if sha(target)!=item["sha256"]:problem(current_build_path,"Current manuscript input changed: "+item["path"])

external_audit_path=ROOT/"data_registry/huvec_skov3_admission_audit.json"
external_audit=read_json(external_audit_path)
if (external_audit.get("segmentation_manifest_validation",{}).get("status")!="admissible"
    or external_audit.get("forecasting_admitted") is not False
    or external_audit.get("endpoint_join",{}).get("status_counts")!={"joined":176,"rejected":11}):
    problem(external_audit_path,"External admission status or retained endpoint denominator changed")
for path in (ROOT/"data_registry/huvec_skov3_segmentation_manifest.csv",
             ROOT/"data_registry/huvec_skov3_endpoint_join.csv",
             ROOT/"data_registry/huvec_skov3_image_features.json"):
    bind_file(path)
for directory in (ROOT/"results/external_endpoint_20261125",
                  ROOT/"results/external_endpoint_image_ablation_v2_20261125"):
    protocol=read_json(directory/"protocol.json");summary=read_json(directory/"summary.json")
    if summary.get("status")!="complete":problem(directory/"summary.json","External benchmark is incomplete")
    endpoint=ROOT/"data_registry/huvec_skov3_endpoint_join.csv"
    if protocol.get("endpoint_join_sha256")!=sha(endpoint):problem(directory/"protocol.json","Endpoint join hash changed")
    feature_path=protocol.get("image_features")
    if feature_path and protocol.get("image_features_sha256")!=sha(ROOT/feature_path):
        problem(directory/"protocol.json","External image-feature hash changed")
    bind_file(directory/"predictions.csv");bind_file(directory/"REPORT.md")

# Future-shape evidence is non-training research evidence with its own artifact receipts.
future_shape_packages = {
    "external_future_shape_20261127": "complete_external_retrospective_transfer_check",
    "external_shape_fallbacks_20261127": "complete_post_failure_exploratory_diagnostic",
    "future_shape_fallback_gigadb_20261127": "complete_reused_development_diagnostic",
    "skov3_future_shape_transfer_20261127": "complete_skov3_no_retuning_transfer_check",
    "future_shape_fallback_candidate_v3_20261127": "verified_frozen_development_candidate_with_mixed_transfer",
}
for name, expected_status in future_shape_packages.items():
    directory=ROOT/"results"/name;receipt_path=directory/"receipt.json";receipt=read_json(receipt_path)
    if receipt.get("status")!=expected_status:problem(receipt_path,f"Unexpected future-shape package status: {receipt.get('status')}")
    for relative_name, expected_hash in receipt.get("artifacts",{}).items():
        target=directory/relative_name
        if not target.is_file():problem(receipt_path,"Missing future-shape artifact: "+relative_name)
        elif sha(target)!=expected_hash:problem(receipt_path,"Changed future-shape artifact: "+relative_name)
        else:bind_file(target)
    bind_file(receipt_path)

arxiv_receipt_path=ROOT/"output/arxiv/CA_JEPA_Image_Shape_Audit_arXiv_20261127_receipt.json"
arxiv_receipt=read_json(arxiv_receipt_path)
if arxiv_receipt.get("status")!="verified_arxiv_submission_package_not_submitted":
    problem(arxiv_receipt_path,"Unexpected arXiv package status")
for key, hash_key in (("pdf","pdf_sha256"),("source_archive","source_archive_sha256")):
    target=Path(arxiv_receipt[key])
    if not target.is_file():problem(arxiv_receipt_path,"Missing arXiv artifact: "+str(target))
    elif sha(target)!=arxiv_receipt[hash_key]:problem(arxiv_receipt_path,"Changed arXiv artifact: "+str(target))
    else:bind_file(target)
bind_file(arxiv_receipt_path)

missing_count = sum(len(suite["missing_runs"]) for suite in suites)
pending_replacements = sum(entry["status"] != "completed" for entry in replacements)
non_smoke = {path for path, value in verified.items() if value["provenance"] != "legacy_smoke_partial"}
execution_complete = (missing_count == 0 and pending_replacements == 0 and not pending_completion_reports
                      and not any(suite.get("invalid", 0) for suite in suites))
status = "failed" if problems else "in_progress" if not execution_complete else "passed"
for final_pdf in (ROOT/"output/pdf/CA_JEPA_Revised.pdf",ROOT/"output/pdf/CA_JEPA_Revised_v2.pdf",ROOT/"output/pdf/CA_JEPA_Revised_v3.pdf",ROOT/"output/pdf/CA_JEPA_Revised_v4.pdf"):
    if final_pdf.exists():
        raw = final_pdf.read_bytes()
        if raw[:5] != b"%PDF-": problem(final_pdf, "Canonical manuscript is not a PDF")
        else: bind_file(final_pdf, raw)
for path in sorted(validated_files):
    try:
        bind_file(path)
    except OSError as error:
        problem(path, f"Audited artifact became unavailable: {error}")
if problems: status = "failed"
interruptions=[]
for path in sorted((ROOT/"results").rglob("interrupted_attempt_*.json")):
    record=read_json(path)
    if path.parent.resolve() not in declared_run_dirs:
        problem(path,"Infrastructure interruption is outside a declared run slot")
    state="completed" if (path.parent/"receipt.json").exists() else "failed" if (path.parent/"failure.json").exists() else "pending"
    interruptions.append({"path":relative(path),"record":record,"resolved_slot_state":state})
orchestrator_interruptions=[{"path":relative(path),"record":read_json(path)}
                           for path in sorted((ROOT/"results").rglob("orchestrator_interruption_*.json"))]
if problems: status = "failed"
report = {"status": status, "problems": sorted(set(problems)), "limitations": sorted(set(limitations)),
          "audit_started_at_utc": audit_started_at, "audit_completed_at_utc": datetime.now(timezone.utc).isoformat(),
          "execution_complete": execution_complete,
          "verified_training_receipts": len(verified), "source_snapshots_verified": len(snapshots),
          "verified_segmentation_receipts": len(verified_segmentation_receipts),
          "verified_automation_receipts": len(verified_automation_receipts),
          "verified_compute_pilot_receipts": verified_compute_pilot_receipts,
          "provenance_counts": dict(Counter(value["provenance"] for value in verified.values())),
          "non_smoke_completed_training_runs": len(non_smoke), "invalidated_training_runs": len(invalidated),
          "usable_non_smoke_training_runs": len(non_smoke-invalidated),
          "planned_matrix_runs": sum(suite["planned_runs"] for suite in suites),
          "missing_declared_runs": missing_count, "pending_descriptor_replacements": pending_replacements,
          "pending_completion_reports": pending_completion_reports,
          "artifacts_published_during_audit_not_yet_validated": published_during_audit,
          "all_declared_jobs_resolved": execution_complete,
          "all_declared_jobs_successful": execution_complete and not failures and not problems,
          "confirmatory_research_complete": False,
          "conference_ready": False,
          "confirmatory_blockers": ["independent biological unit unresolved", "no powered untouched cohort", "confirmatory protocol not frozen"],
          "verified_public_trajectories": len(json.loads((ROOT/"data/public/processed_index/manifest.json").read_text())["records"]),
          "retained_failures": failures, "suites": suites, "receipts": sorted(verified),
          "infrastructure_interruptions": interruptions,
          "orchestrator_interruptions": orchestrator_interruptions,
          "receipt_provenance": verified, "snapshots": snapshots, "other_receipt_schemas_not_counted_as_training": other_receipts,
          "descriptor_replacements": replacements, "raw_integrity_resolution_status": resolution.get("status"),
          "verified_artifact_inventory": [artifact_bindings[path] for path in sorted(artifact_bindings)],
          "scope": "Artifact/configuration/prospective-row integrity; retained failures and legacy provenance remain explicit. Not biological validity, predictive efficacy, or proof that all proposed studies are complete."}
output = ROOT/"output/integrity_audit.json"; output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
print(json.dumps({key: value for key, value in report.items() if key in {
    "status", "problems", "limitations", "verified_training_receipts", "provenance_counts", "missing_declared_runs",
    "usable_non_smoke_training_runs", "all_declared_jobs_resolved", "all_declared_jobs_successful"}}, indent=2))
raise SystemExit(1 if problems else 2 if not execution_complete else 0)
