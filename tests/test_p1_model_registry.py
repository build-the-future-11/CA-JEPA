from pathlib import Path

from scripts.validate_p1_model_registry import validate


def test_p1_registry_instantiates_exact_declared_models() -> None:
    result = validate(Path("configs/conference_ready/p1_model_registry.json"))

    assert result["status"] == "passed"
    assert result["learned_fit_slots"] == 125
    assert result["observed_models"]["bounded_temporal_ca_jepa"]["parameters"] == 6_020_111
    assert result["observed_models"]["convlstm"]["parameters"] == 21_971
