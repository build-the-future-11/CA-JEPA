"""Source-specific admission contracts around explicit metadata mappings.

These adapters accept documented metadata rows, not inferred biological ids.
Archives without the required mapping remain unadmitted. Actual archive parsing
is kept in the acquisition scripts and its receipts retained with the manifest.
"""
from __future__ import annotations

from dataclasses import dataclass

from .biological import BiologicalUnit, validate_units


@dataclass(frozen=True)
class SourceAdapter:
    dataset_id: str
    task: str
    allowed_roles: tuple[str, ...]
    required_metadata: tuple[str, ...] = ()

    def convert(self, rows, *, role, source_version, license_id):
        if role not in self.allowed_roles:raise ValueError(f"{self.dataset_id} cannot serve as {role}")
        units = []
        for row in rows:
            for key in self.required_metadata:
                if not row.get(key):raise ValueError(f"Missing documented {key}")
            values = dict(row)
            values.update(dataset_id=self.dataset_id, task=self.task, role=role,
                          source_version=source_version, license_id=license_id)
            unit = BiologicalUnit(**values)
            if role == "validation" and not unit.grouping_verified:
                raise ValueError("External validation requires verified biological grouping")
            if self.dataset_id == "porcine_dryad" and unit.biological_parent_id != unit.animal_id:
                raise ValueError("Porcine splitting must hold out whole animals")
            units.append(unit)
        audit = validate_units(units, purpose=role)
        if audit["errors"]:raise ValueError(f"Admission rejected: {audit['errors'][:3]}")
        return units, audit


ADAPTERS = {
    "giga100118": SourceAdapter("giga100118", "scratch_closure", ("development",)),
    "huvec_skov3": SourceAdapter("huvec_skov3", "scratch_closure", ("development",)),
    "whad_camad": SourceAdapter("whad_camad", "scratch_closure", ("development", "validation"),
                                ("grouping_evidence", "cell_line", "well_or_wound_id")),
    "controlled_21031330": SourceAdapter("controlled_21031330", "scratch_closure", ("confirmation",),
                                          ("grouping_evidence", "biological_parent_id", "well_or_wound_id")),
    "porcine_dryad": SourceAdapter("porcine_dryad", "porcine_healing", ("development", "validation"),
                                    ("animal_id", "well_or_wound_id", "grouping_evidence")),
    "hf_pretraining": SourceAdapter("hf_pretraining", "segmentation", ("pretraining",),
                                      ("grouping_evidence",)),
}


def admit_source(name, rows, **metadata):
    if name not in ADAPTERS:raise ValueError(f"Unknown dataset adapter {name}")
    return ADAPTERS[name].convert(rows, **metadata)
