import sys
from pathlib import Path
import pytest

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from core.is_validator import validate_mix


def test_valid_mix():
    mix = {
        "cement": 350,
        "water": 175,
        "fine_aggregate": 700,
        "coarse_aggregate": 1100,
    }

    result = validate_mix(mix)

    assert result["valid"] is True
    assert result["errors"] == []


def test_missing_component():
    mix = {
        "cement": 350,
        "water": 175,
        "fine_aggregate": 700,
    }

    result = validate_mix(mix)

    assert result["valid"] is False
    assert "Missing required component: coarse_aggregate" in result["errors"]


def test_negative_quantity():
    mix = {
        "cement": -350,
        "water": 175,
        "fine_aggregate": 700,
        "coarse_aggregate": 1100,
    }

    result = validate_mix(mix)

    assert result["valid"] is False
    assert "cement cannot be negative" in result["errors"]


@pytest.mark.parametrize(
    "invalid_value",
    [float("nan"), float("inf"), float("-inf")],
)
def test_non_finite_quantity(invalid_value):
    mix = {
        "cement": invalid_value,
        "water": 175,
        "fine_aggregate": 700,
        "coarse_aggregate": 1100,
    }

    result = validate_mix(mix)

    assert result["valid"] is False
    assert "cement must be a finite number" in result["errors"]


@pytest.mark.parametrize("invalid_value", [True, False])
def test_boolean_quantity(invalid_value):
    mix = {
        "cement": invalid_value,
        "water": 175,
        "fine_aggregate": 700,
        "coarse_aggregate": 1100,
    }

    result = validate_mix(mix)

    assert result["valid"] is False
    assert "cement must be a number" in result["errors"]