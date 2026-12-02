"""Transparent planning utilities; no observed efficacy is inferred here."""
from __future__ import annotations

import math

from scipy.stats import nct, t


def paired_t_power(independent_units: int, standardized_effect: float, alpha: float = 0.05) -> float:
    """Two-sided paired-t power for independent paired differences."""
    if independent_units < 2:
        raise ValueError("At least two independent units are required")
    if standardized_effect <= 0 or not math.isfinite(standardized_effect):
        raise ValueError("standardized_effect must be finite and positive")
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between zero and one")
    degrees = independent_units - 1
    critical = t.ppf(1 - alpha / 2, degrees)
    noncentrality = standardized_effect * math.sqrt(independent_units)
    # Symmetry expresses both tails as survival functions. Some SciPy versions
    # return NaN for the negative-tail CDF at large positive noncentrality.
    result = float(nct.sf(critical, degrees, -noncentrality) + nct.sf(critical, degrees, noncentrality))
    if not math.isfinite(result):raise ArithmeticError("Nonfinite noncentral-t power calculation")
    return min(1., max(0., result))


def paired_sample_size(
    meaningful_difference: float,
    sd_of_differences: float,
    power: float = 0.8,
    alpha: float = 0.05,
    attrition: float = 0.0,
    maximum_units: int = 10000,
) -> dict[str, float | int]:
    """Find independent paired units needed for a prespecified difference.

    ``sd_of_differences`` must come from independent well/experiment-level paired
    differences, never frames, crops, horizons, or random seeds.
    """
    if meaningful_difference <= 0 or not math.isfinite(meaningful_difference):
        raise ValueError("meaningful_difference must be finite and positive")
    if sd_of_differences <= 0 or not math.isfinite(sd_of_differences):
        raise ValueError("sd_of_differences must be finite and positive")
    if not 0 < power < 1:
        raise ValueError("power must be between zero and one")
    if not 0 <= attrition < 1:
        raise ValueError("attrition must be in [0, 1)")
    standardized = meaningful_difference / sd_of_differences
    for complete in range(2, maximum_units + 1):
        achieved = paired_t_power(complete, standardized, alpha)
        if achieved >= power:
            recruited = math.ceil(complete / (1 - attrition))
            return {
                "required_complete_independent_units": complete,
                "required_recruited_independent_units": recruited,
                "achieved_power": achieved,
                "standardized_effect": standardized,
                "alpha": alpha,
                "target_power": power,
                "attrition": attrition,
            }
    raise ValueError(f"Required sample exceeds maximum_units={maximum_units}")


def paired_margin_sample_size(
    expected_advantage: float,
    practical_margin: float,
    sd_of_differences: float,
    power: float = 0.8,
    confidence_level: float = 0.95,
    attrition: float = 0.15,
    maximum_units: int = 10000,
) -> dict[str, float | int | str]:
    """Plan an upper-CI-below-negative-margin test using a paired-t approximation.

    Advantage is comparator minus candidate. Power depends on the advantage
    *beyond* the margin, not the margin itself. This is an approximation to the
    frozen bootstrap rule and needs an independent-parent pilot SD.
    """
    if not all(math.isfinite(x) for x in (expected_advantage, practical_margin, sd_of_differences)):
        raise ValueError("Finite planning inputs required")
    if practical_margin < 0 or sd_of_differences <= 0 or expected_advantage <= practical_margin:
        raise ValueError("Expected advantage must exceed the practical margin; positive SD required")
    if not 0 < power < 1 or not 0 < confidence_level < 1 or not 0 <= attrition < 1:
        raise ValueError("Invalid probability or attrition")
    standardized = (expected_advantage - practical_margin) / sd_of_differences
    tail_alpha = (1 - confidence_level) / 2
    for complete in range(2, maximum_units + 1):
        degrees = complete - 1
        critical = t.ppf(1 - tail_alpha, degrees)
        achieved = float(nct.sf(critical, degrees, standardized * math.sqrt(complete)))
        if math.isfinite(achieved) and achieved >= power:
            return {"required_complete_independent_units": complete,
                    "required_recruited_independent_units": math.ceil(complete / (1 - attrition)),
                    "achieved_power": achieved, "expected_advantage": expected_advantage,
                    "practical_margin": practical_margin, "effect_beyond_margin": expected_advantage - practical_margin,
                    "confidence_level": confidence_level, "target_power": power, "attrition": attrition,
                    "method": "paired_t_upper_confidence_bound_approximation_not_exact_bootstrap_power"}
    raise ValueError(f"Required sample exceeds maximum_units={maximum_units}")
