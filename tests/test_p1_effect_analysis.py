import copy

import numpy as np
import pytest

import scripts.run_p1_effect_analysis as runner
from ca_jepa.distributions import HurdleLogNormalMixture


def _paired_rows(candidate_error=-1.0, failed_parent=None):
    candidate = []
    comparator = []
    for parent in range(31):
        base = {
            "group": f"lab::parent-{parent}",
            "seed": 11,
            "specimen": "specimen",
            "field": f"field-{parent}",
            "cutoff": 12.0,
            "target_time": 24.0,
            "eligible": True,
            "target": 5.0,
        }
        comparator.append({**base, "failure": False, "prediction": 6.0})
        candidate.append(
            {
                **base,
                "failure": parent == failed_parent,
                "prediction": 6.0 + candidate_error,
            }
        )
    return candidate, comparator


def test_live_analysis_protocol_freezes_parent_bootstrap_and_no_promotion():
    protocol = runner.verify_protocol(require_dependencies=False)
    assert protocol["status"] == "frozen_not_executed"
    assert protocol["primary"]["candidate"] == "bounded_temporal_ca_jepa"
    assert protocol["bootstrap"] == {
        "method": "percentile cluster bootstrap over 31 biological parents",
        "repetitions": 10000,
        "seed": 271828,
        "interval": 0.95,
        "resampled_object": "complete parent-level paired effects",
    }
    assert protocol["promotion_allowed"] is False


def test_primary_pairing_aggregates_at_parent_level_and_counts_failures():
    candidate, comparator = _paired_rows(candidate_error=-1.0)
    paired = runner.paired_parent_effects(candidate, comparator)
    assert paired["complete"] is True
    assert paired["eligible_pairs"] == 31
    assert set(paired["parent_effects"].values()) == {-1.0}
    failed, comparator = _paired_rows(candidate_error=-1.0, failed_parent=3)
    paired = runner.paired_parent_effects(failed, comparator)
    assert paired["complete"] is False
    assert paired["incomplete_pairs"] == 1
    assert len(paired["parent_effects"]) == 30


def test_pairing_rejects_target_identity_and_duplicate_changes():
    candidate, comparator = _paired_rows()
    changed = copy.deepcopy(comparator)
    changed[0]["target"] = 7.0
    with pytest.raises(ValueError, match="target"):
        runner.paired_parent_effects(candidate, changed)
    duplicated = comparator + [copy.deepcopy(comparator[0])]
    with pytest.raises(ValueError, match="unique identical"):
        runner.paired_parent_effects(candidate, duplicated)


def test_parent_bootstrap_is_deterministic_and_uses_parent_count():
    values = np.linspace(-0.2, 0.1, 31)
    first = runner.bootstrap_interval(values, repetitions=1000, seed=271828)
    second = runner.bootstrap_interval(values, repetitions=1000, seed=271828)
    assert first == second
    assert first["parents"] == 31
    assert first["estimate"] == pytest.approx(-0.05)


def _intervention(interval=(0.01, 0.03), complete=True):
    return {"complete": complete, "interval_95": list(interval)}


@pytest.mark.parametrize(
    ("primary", "interventions", "expected"),
    [
        ({"complete": False, "interval_95": None}, {}, "retain_numerical_incomplete"),
        ({"complete": True, "interval_95": [0.01, 0.2]}, {}, "retain_numerical_harm"),
        ({"complete": True, "interval_95": [-0.1, 0.01]}, {}, "retain_numerical_inconclusive"),
        (
            {"complete": True, "interval_95": [-0.2, -0.01]},
            {"missing_image": _intervention(complete=False), "image_shuffled": _intervention()},
            "retain_numerical_incomplete_intervention_gate",
        ),
        (
            {"complete": True, "interval_95": [-0.2, -0.01]},
            {"missing_image": _intervention((-0.01, 0.03)), "image_shuffled": _intervention()},
            "retain_numerical_image_utility_falsified",
        ),
        (
            {"complete": True, "interval_95": [-0.2, -0.01]},
            {"missing_image": _intervention(), "image_shuffled": _intervention()},
            "development_signal_no_promotion_margin",
        ),
    ],
)
def test_decision_rules_are_ordered_and_fail_closed(primary, interventions, expected):
    assert runner.classify_decision(primary, interventions) == expected


def test_quantile_crps_approximation_is_finite_nonnegative_and_shape_checked():
    distribution = HurdleLogNormalMixture(
        mu=np.log(np.asarray([[[1.0], [2.0]]])),
        sigma=np.asarray([[[0.1], [0.1]]]),
        weights=np.ones((1, 2, 1)),
        zero_probability=np.zeros((1, 2)),
    )
    score = runner.approximate_crps(distribution, np.asarray([[1.0, 2.0]]), quantile_midpoints=100)
    assert score.shape == (1, 2)
    assert np.isfinite(score).all()
    assert (score >= 0).all()
    with pytest.raises(ValueError, match="shape"):
        runner.approximate_crps(distribution, np.ones((2, 2)), quantile_midpoints=100)


def test_attach_crps_aligns_valid_distribution_rows_and_retains_failures(tmp_path):
    path = tmp_path / "distribution.npz"
    np.savez_compressed(
        path,
        failure=np.asarray([False, True]),
        mu=np.zeros((2, 2, 1)),
        sigma=np.full((2, 2, 1), 0.1),
        weights=np.ones((2, 2, 1)),
        zero_logit=np.full((2, 2), -10.0),
    )
    rows = [{"eligible": True, "failure": parent == 1, "target": 1.0} for parent in range(2) for _ in range(2)]
    runner.attach_crps(rows, path, quantile_midpoints=100)
    assert all("crps" in row and row["crps"] >= 0 for row in rows[:2])
    assert all("crps" not in row for row in rows[2:])
