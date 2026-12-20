import json
from pathlib import Path

from scripts.materialize_p1_parent_folds import (
    REGISTRY,
    balanced_assign,
    build_folds,
    source_rows,
    verify_folds,
)


def test_source_registry_matches_publication_counts():
    registry = json.loads(Path(REGISTRY).read_text())
    rows = source_rows(registry)
    assert len(rows) == 31
    counts = sorted(len(group["experiment_ids"]) for group in registry["experiments"])
    assert counts == [4, 5, 5, 5, 6, 6]
    assert {row["cell_line"] for row in rows.values()} == {"DA3", "MDCK"}


def test_balanced_assignment_is_deterministic_and_complete():
    source = {"a": ["a3", "a1", "a2"], "b": ["b1", "b2"]}
    first = balanced_assign(source, 3)
    second = balanced_assign(source, 3)
    assert first == second
    assert sorted(item for fold in first for item in fold) == ["a1", "a2", "a3", "b1", "b2"]
    assert max(map(len, first)) - min(map(len, first)) <= 1


def test_p1_folds_have_no_parent_overlap():
    registry = json.loads(Path(REGISTRY).read_text())
    rows = source_rows(registry)
    conditions = {key: value["condition"] for key, value in rows.items()}
    folds = build_folds(sorted(rows), conditions)
    verify_folds(folds, sorted(rows))
    assert len(folds) == 5
    assert sorted(len(fold["test_experiment_ids"]) for fold in folds) == [6, 6, 6, 6, 7]
    for fold in folds:
        assert len(fold["inner_folds"]) == 3
