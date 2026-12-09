
import math
from typing import Any


# Preliminary screening limits based on IS 456:2000, Table 5.
# Applicable here only to normal-weight aggregate with 20 mm
# nominal maximum size. Verify the applicable edition, amendments,
# aggregate-size adjustments and project-specific requirements
# before using for an actual mix design.
#
# Cementitious-material substitutions require additional checks;
# these limits alone do not establish IS compliance.

EXPOSURE_LIMITS = {
    "mild": {
        "pcc": {"min_binder": 220.0, "max_w_b": 0.60, "min_grade": 0},
        "rcc": {"min_binder": 300.0, "max_w_b": 0.55, "min_grade": 20},
    },
    "moderate": {
        "pcc": {"min_binder": 240.0, "max_w_b": 0.60, "min_grade": 15},
        "rcc": {"min_binder": 300.0, "max_w_b": 0.50, "min_grade": 25},
    },
    "severe": {
        "pcc": {"min_binder": 250.0, "max_w_b": 0.50, "min_grade": 20},
        "rcc": {"min_binder": 320.0, "max_w_b": 0.45, "min_grade": 30},
    },
    "very_severe": {
        "pcc": {"min_binder": 260.0, "max_w_b": 0.45, "min_grade": 20},
        "rcc": {"min_binder": 340.0, "max_w_b": 0.45, "min_grade": 35},
    },
    "extreme": {
        "pcc": {"min_binder": 280.0, "max_w_b": 0.40, "min_grade": 25},
        "rcc": {"min_binder": 360.0, "max_w_b": 0.40, "min_grade": 40},
    },
}

GRADE_STRENGTH = {
    "M10": 10,
    "M15": 15,
    "M20": 20,
    "M25": 25,
    "M30": 30,
    "M35": 35,
    "M40": 40,
    "M45": 45,
    "M50": 50,
    "M55": 55,
    "M60": 60,
    "M65": 65,
    "M70": 70,
    "M75": 75,
    "M80": 80,
}


def validate_engineering_constraints(
    mix: dict[str, Any],
    *,
    concrete_type: str,
    exposure: str,
    grade: str,
    nominal_aggregate_size_mm: int = 20,
) -> dict[str, Any]:
    """Run preliminary screening checks, not full code certification."""

    errors = []
    checks = []

    if concrete_type not in {"pcc", "rcc"}:
        raise ValueError("concrete_type must be 'pcc' or 'rcc'")

    if exposure not in EXPOSURE_LIMITS:
        raise ValueError(
            "Unsupported exposure. Choose mild, moderate, severe, "
            "very_severe, or extreme."
        )

    if grade not in GRADE_STRENGTH:
        raise ValueError("Unsupported concrete grade")

    if nominal_aggregate_size_mm != 20:
        raise ValueError(
            "This preliminary validator currently supports only "
            "20 mm nominal maximum aggregate size."
        )

    required = ("cement", "water", "blast_furnace_slag", "fly_ash")
    for name in required:
        value = mix.get(name, 0.0)
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value < 0
        ):
            errors.append(
                f"{name} must be a finite, non-negative number"
            )

    if errors:
        return {
            "valid": False,
            "checks": [],
            "errors": errors,
            "status": "failed",
            "notice": (
                "Preliminary screening only; this is not a certified "
                "IS 10262 / IS 456 mix design."
            ),
        }

    limits = EXPOSURE_LIMITS[exposure][concrete_type]
    cement = float(mix.get("cement", 0.0))
    water = float(mix.get("water", 0.0))
    slag = float(mix.get("blast_furnace_slag", 0.0))
    fly_ash = float(mix.get("fly_ash", 0.0))

    # Treat SCMs as binder only for this preliminary ratio calculation.
    # Their permitted contribution to code limits must be verified.
    binder = cement + slag + fly_ash

    ratio = water / binder if binder > 0 else None

    checks.append({
        "name": "minimum_binder_content",
        "value_kg_m3": binder,
        "limit_kg_m3": limits["min_binder"],
        "passed": binder >= limits["min_binder"],
    })

    checks.append({
        "name": "maximum_water_to_binder_ratio",
        "value": ratio,
        "limit": limits["max_w_b"],
        "passed": ratio is not None and ratio <= limits["max_w_b"],
    })

    grade_strength = GRADE_STRENGTH[grade]
    checks.append({
        "name": "minimum_grade_for_exposure",
        "value_mpa": grade_strength,
        "limit_mpa": limits["min_grade"],
        "passed": grade_strength >= limits["min_grade"],
    })

    failed_checks = [
        item["name"] for item in checks if not item["passed"]
    ]

    return {
        "valid": not failed_checks,
        "checks": checks,
        "errors": [
            f"Engineering screening failed: {name}"
            for name in failed_checks
        ],
        "status": (
            "screening_passed" if not failed_checks
            else "screening_failed"
        ),
        "notice": (
            "Preliminary screening only. Verify all applicable "
            "standard provisions, material qualifications, aggregate "
            "corrections and laboratory trial results. A pass does not "
            "certify IS 10262 / IS 456 compliance."
        ),
    }
