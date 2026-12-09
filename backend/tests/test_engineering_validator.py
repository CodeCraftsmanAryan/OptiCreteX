import sys
from pathlib import Path

import pytest

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from core.engineering_validator import validate_engineering_constraints

def make_mix(
    cement=320,
    water=160,
    blast_furnace_slag=0,
    fly_ash=0,
):
    return {
        "cement": cement,
        "water": water,
        "blast_furnace_slag": blast_furnace_slag,
        "fly_ash": fly_ash,
    }


def test_valid_preliminary_screening():
    result = validate_engineering_constraints(
        make_mix(),
        concrete_type="rcc",
        exposure="moderate",
        grade="M25",
    )

    assert result["valid"] is True
    assert result["status"] == "screening_passed"


def test_fails_when_binder_content_is_too_low():
    result = validate_engineering_constraints(
        make_mix(cement=200, water=100),
        concrete_type="rcc",
        exposure="moderate",
        grade="M25",
    )

    assert result["valid"] is False
    assert any(
        check["name"] == "minimum_binder_content"
        and not check["passed"]
        for check in result["checks"]
    )


def test_fails_when_water_binder_ratio_is_too_high():
    result = validate_engineering_constraints(
        make_mix(cement=300, water=200),
        concrete_type="rcc",
        exposure="moderate",
        grade="M25",
    )

    assert result["valid"] is False
    assert any(
        check["name"] == "maximum_water_to_binder_ratio"
        and not check["passed"]
        for check in result["checks"]
    )


def test_rejects_unsupported_aggregate_size():
    with pytest.raises(ValueError):
        validate_engineering_constraints(
            make_mix(),
            concrete_type="rcc",
            exposure="moderate",
            grade="M25",
            nominal_aggregate_size_mm=10,
        )


def test_rejects_invalid_exposure():
    with pytest.raises(ValueError):
        validate_engineering_constraints(
            make_mix(),
            concrete_type="rcc",
            exposure="unknown",
            grade="M25",
        )


def test_rejects_negative_material_quantity():
    result = validate_engineering_constraints(
        make_mix(cement=-1),
        concrete_type="rcc",
        exposure="moderate",
        grade="M25",
    )

    assert result["valid"] is False
    assert result["status"] == "failed"
