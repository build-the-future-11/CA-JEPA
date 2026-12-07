from scripts.audit_boundary_mass_parity import audit


def test_boundary_mass_reference_and_d4_parity() -> None:
    result = audit()

    assert result["status"] == "passed"
    assert result["d4_comparisons"] == 384
    assert result["maximum_mass_error"] <= result["tolerance"]
    assert result["maximum_reference_error"] == 0
    assert result["maximum_d4_error"] == 0
