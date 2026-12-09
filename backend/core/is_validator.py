import math
from typing import Any


REQUIRED_COMPONENTS = [
    "cement",
    "water",
    "fine_aggregate",
    "coarse_aggregate",
]


def validate_mix(mix: dict[str, Any]) -> dict[str, Any]:
    """Validate basic concrete mix component quantities."""

    errors = []

    for component in REQUIRED_COMPONENTS:
        if component not in mix:
            errors.append(f"Missing required component: {component}")
            continue

        value = mix[component]

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            errors.append(f"{component} must be a number")
        elif not math.isfinite(value):
            errors.append(f"{component} must be a finite number")
        elif value < 0:
            errors.append(f"{component} cannot be negative")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
    }
    

    
# IS 4926:2003, Annex E, E-1(a)
# Batching equipment accuracy tolerances for RMC plants.

BATCH_TOLERANCES = {
    "cement": 0.02,
    "blast_furnace_slag": 0.02,
    "fly_ash": 0.02,
    "fine_aggregate": 0.03,
    "coarse_aggregate": 0.03,
    "water": 0.03,
    "superplasticizer": 0.03,
}


def validate_batch_tolerances(
    target: dict[str, Any],
    actual: dict[str, Any],
) -> dict[str, Any]:
    """Compare actual batch quantities with target quantities.

    Quantities must use the same units for each material.
    These checks assess batching deviations, not overall mix compliance.
    """

    errors = []
    results = []

    for material, tolerance in BATCH_TOLERANCES.items():
        if material not in target or material not in actual:
            errors.append(f"Missing target or actual quantity for {material}")
            continue

        expected = target[material]
        measured = actual[material]

        if (
            isinstance(expected, bool)
            or not isinstance(expected, (int, float))
            or isinstance(measured, bool)
            or not isinstance(measured, (int, float))
        ):
            errors.append(f"{material} quantities must be numbers")
            continue

        if (
            not __import__("math").isfinite(expected)
            or not __import__("math").isfinite(measured)
            or expected < 0
            or measured < 0
        ):
            errors.append(
                f"{material} quantities must be finite and non-negative"
            )
            continue

        if expected == 0:
            passed = measured == 0
            deviation_percent = 0.0 if passed else None
            lower_limit = 0.0
            upper_limit = 0.0
        else:
            deviation_percent = (
                (measured - expected) / expected
            ) * 100
            passed = abs(deviation_percent) <= tolerance * 100
            lower_limit = expected * (1 - tolerance)
            upper_limit = expected * (1 + tolerance)

        results.append({
            "material": material,
            "target_quantity": expected,
            "actual_quantity": measured,
            "lower_limit": round(lower_limit, 4),
            "upper_limit": round(upper_limit, 4),
            "deviation_percent": (
                round(deviation_percent, 4)
                if deviation_percent is not None
                else None
            ),
            "tolerance_percent": tolerance * 100,
            "passed": passed,
        })

    return {
        "valid": not errors and all(item["passed"] for item in results)
        and len(results) == len(BATCH_TOLERANCES),
        "errors": errors,
        "results": results,
        "standard_reference": "IS 4926:2003, Annex E, E-1(a)",
        "notice": (
            "Batching tolerance checks only; this does not certify "
            "overall concrete mix compliance."
        ),
    }
