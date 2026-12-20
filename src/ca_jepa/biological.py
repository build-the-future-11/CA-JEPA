"""Versioned biological hierarchy and task admission, independent of filenames.

An acquisition identifier is retained when biological independence is unknown.
It can support explicitly exploratory analysis, never confirmatory inference.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict, dataclass, replace
import hashlib
import json
import math
from pathlib import Path

import numpy as np


@dataclass(frozen=True)
class BiologicalUnit:
    dataset_id: str
    laboratory_id: str
    experiment_id: str
    animal_id: str
    plate_id: str
    well_or_wound_id: str
    field_id: str
    frame_id: str
    timestamp_hours: float | None
    cell_line: str
    treatment: str
    modality: str
    image_path: str
    image_sha256: str
    outcome_source: str
    biological_parent_id: str
    grouping_evidence: str
    grouping_verified: bool
    task: str
    role: str
    license_id: str
    source_version: str
    acquisition_id: str
    outcome: float | None = None
    outcome_uncertainty: float | None = None
    perceptual_hash: str = ""
    clock_unit: str = "hours"
    acquisition_index: float | None = None

    @property
    def parent_key(self):
        # Parent ids must be namespaced by the laboratory, not by the dataset:
        # re-depositions of the same experiment in two datasets still overlap.
        return f"{self.laboratory_id}::{self.biological_parent_id}"


TASKS: dict[str, dict[str, str | None]] = {
    "scratch_closure": {"unit": "fraction_of_baseline_gap_area", "modality": "microscopy"},
    "porcine_healing": {"unit": "fraction_of_baseline_wound_area", "modality": "photograph"},
    "segmentation": {"unit": "instance_mask", "modality": None},
    "transcriptomic_association": {"unit": "declared_normalized_expression", "modality": "rna"},
}
ROLES = {"pretraining", "development", "validation", "confirmation"}


def validate_units(units, *, purpose="development", verify_files=False, near_distance=4):
    errors, warnings = [], []
    parents, animals, acquisitions, identities = defaultdict(set), defaultdict(set), defaultdict(set), set()
    hashes: dict[str, int] = {}
    for i, unit in enumerate(units):
        def error(code):
            errors.append({"row": i, "code": code})
        for field in ("dataset_id", "laboratory_id", "experiment_id", "field_id", "frame_id",
                      "image_sha256", "license_id", "source_version", "acquisition_id"):
            if not getattr(unit, field):error(f"missing_{field}")
        if unit.clock_unit == "hours":
            if unit.timestamp_hours is None or not math.isfinite(unit.timestamp_hours) or unit.timestamp_hours < 0:
                error("invalid_timestamp")
        elif unit.clock_unit == "acquisition_index":
            if unit.timestamp_hours is not None:error("unverified_index_cannot_be_hours")
            if unit.acquisition_index is None or not math.isfinite(unit.acquisition_index) or unit.acquisition_index < 0:
                error("invalid_acquisition_index")
            if unit.role in {"validation", "confirmation"}:error("physical_time_required_for_external_forecasting")
        elif unit.clock_unit == "not_applicable":
            if unit.task != "segmentation" or unit.timestamp_hours is not None:
                error("clock_required_for_longitudinal_task")
        else:error("unsupported_clock_unit")
        if unit.role not in ROLES or unit.task not in TASKS:error("invalid_task_or_role")
        if not isinstance(unit.grouping_verified, bool):error("grouping_verified_must_be_boolean")
        if unit.grouping_verified and (not unit.grouping_evidence or not unit.biological_parent_id):error("missing_grouping_evidence")
        if unit.license_id not in {"CC-BY-4.0", "CC-BY-3.0", "CC0-1.0", "CC-BY-NC-4.0", "MIT", "DTA-approved"}:
            error("license_not_admitted")
        if unit.task in TASKS and TASKS[unit.task]["modality"] not in (None, unit.modality):error("task_modality_mismatch")
        if unit.outcome is not None and (not math.isfinite(unit.outcome) or unit.outcome < 0):error("invalid_outcome")
        if unit.outcome is not None and not unit.outcome_source:error("missing_endpoint_provenance")
        if unit.outcome_uncertainty is not None and (not math.isfinite(unit.outcome_uncertainty) or unit.outcome_uncertainty < 0):error("invalid_measurement_uncertainty")
        if purpose == "confirmation" or unit.role == "confirmation":
            if not unit.grouping_verified or not unit.grouping_evidence or not unit.biological_parent_id:
                error("unverified_biological_parent")
            if unit.task == "porcine_healing" and unit.biological_parent_id != unit.animal_id:
                error("porcine_parent_must_be_animal")
        elif not unit.grouping_verified:
            warnings.append({"row": i, "code": "acquisition_only_not_independent_biology"})
        digest = unit.image_sha256.lower()
        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):error("invalid_sha256")
        if digest in hashes:error(f"duplicate_content_with_row_{hashes[digest]}")
        hashes[digest] = i
        identity = (unit.dataset_id, unit.acquisition_id, unit.field_id, unit.frame_id)
        if identity in identities:error("duplicate_frame_identity")
        identities.add(identity)
        if unit.biological_parent_id:parents[unit.parent_key].add(unit.role)
        if unit.animal_id:animals[(unit.laboratory_id, unit.animal_id)].add(unit.role)
        acquisitions[(unit.dataset_id, unit.acquisition_id)].add(unit.role)
        if verify_files:
            path = Path(unit.image_path)
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:error("image_content_mismatch")
    for kind, grouping in (("parent", parents), ("animal", animals), ("acquisition", acquisitions)):
        for key, roles in grouping.items():
            if len(roles) > 1:errors.append({"code": f"{kind}_role_leakage", "key": str(key), "roles": sorted(roles)})
    near = []
    for i, left in enumerate(units):
        if not left.perceptual_hash:continue
        for j in range(i):
            right = units[j]
            if not right.perceptual_hash or (left.dataset_id == right.dataset_id and left.role == right.role):continue
            try:distance = (int(left.perceptual_hash, 16)^int(right.perceptual_hash, 16)).bit_count()
            except ValueError:
                errors.append({"row": i, "code": "invalid_perceptual_hash"});continue
            if distance <= near_distance:near.append({"left": j, "right": i, "distance": distance})
    if near:errors.append({"code": "near_duplicates_require_review", "pairs": near})
    if not units:errors.append({"code": "empty_manifest"})
    return {"status": "admitted" if not errors else "rejected", "purpose": purpose,
            "rows": len(units), "verified_parents": len({u.parent_key for u in units if u.grouping_verified}),
            "errors": errors, "warnings": warnings}


def write_units(path, units):
    payload = {"schema_version": 2, "units": [asdict(unit) for unit in units]}
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(payload, indent=2, allow_nan=False)+"\n")
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_units(path):
    data = json.loads(Path(path).read_text())
    if data["schema_version"] != 2:raise ValueError("Unsupported biological manifest version")
    return [BiologicalUnit(**row) for row in data["units"]]


def bind_parents(trajectories, units, *, allow_acquisition_only=False):
    """Bind explicitly documented parents to the existing training group key.

    No directory/filename parsing is permitted here. The returned trajectory's
    experiment_id is the split/loss/bootstrap unit, while source ids remain in
    the immutable canonical manifest.
    """
    audit = validate_units(units)
    if audit["errors"]:raise ValueError(f"Rejected manifest: {audit['errors'][:3]}")
    if len({unit.clock_unit for unit in units}) != 1:raise ValueError("Cannot pool incompatible clock units")
    mapping: dict[str, str] = {}
    for unit in units:
        if not unit.grouping_verified and not allow_acquisition_only:
            raise ValueError("Authoritative biological grouping is required")
        key = unit.acquisition_id
        parent = unit.parent_key if unit.grouping_verified else f"{unit.dataset_id}::acquisition::{key}"
        if key in mapping and mapping[key] != parent:raise ValueError("Acquisition has conflicting biological parents")
        mapping[key] = parent
    result = []
    for tr in trajectories:
        if tr.experiment_id not in mapping:raise ValueError(f"Unmapped acquisition {tr.experiment_id}")
        result.append(replace(tr, experiment_id=mapping[tr.experiment_id]))
    return result


def grouped_folds(units, axis="biological_parent_id"):
    """Outer leave-unit/domain-out folds with explicit leakage rejection."""
    if axis not in {"biological_parent_id", "dataset_id", "laboratory_id", "cell_line", "treatment", "animal_id"}:
        raise ValueError("Unsupported holdout axis")
    if axis == "biological_parent_id":values = [u.parent_key if u.biological_parent_id else "" for u in units]
    else:values = [getattr(u, axis) for u in units]
    if any(not value for value in values):raise ValueError("Missing holdout metadata")
    result = []
    for value in sorted(set(values)):
        test = [i for i, item in enumerate(values) if item == value]
        test_parents = {units[i].parent_key for i in test if units[i].biological_parent_id}
        train = [i for i, item in enumerate(values) if item != value and units[i].parent_key not in test_parents]
        if not train:raise ValueError("Holdout leaves no independent training parents")
        result.append({"held_out": value, "train": train, "test": test,
                       "excluded_shared_parent": [i for i,item in enumerate(values) if item != value and i not in train]})
    return result


def perceptual_hash(image):
    """64-bit difference hash, used to flag candidates, never infer identity."""
    from PIL import Image
    image = Image.fromarray(np.asarray(image)).convert("L").resize((9, 8))
    pixels = np.asarray(image)
    bits = (pixels[:, 1:] > pixels[:, :-1]).ravel()
    return f"{int(''.join('1' if b else '0' for b in bits),2):016x}"
