
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from core import optimizer
from core.optimizer import optimize_mix, MATERIALS, LOWER_BOUNDS, UPPER_BOUNDS


def test_optimizer_returns_candidates():
    candidates = optimize_mix(
        pop_size=20,
        generations=5,
        seed=42,
    )

    assert len(candidates) > 0

    candidate = candidates[0]

    assert candidate["cement"] >= 100
    assert candidate["water"] >= 0
    assert candidate["fine_aggregate"] >= 0
    assert candidate["coarse_aggregate"] >= 0
    assert candidate["total_material"] > 0


def test_invalid_population_size():
    with pytest.raises(ValueError):
        optimize_mix(pop_size=1)


def test_invalid_generation_count():
    with pytest.raises(ValueError):
        optimize_mix(generations=0)


def test_candidates_meet_predicted_strength_target():
    target = 30.0

    candidates = optimize_mix(
        pop_size=40,
        generations=15,
        seed=42,
        target_strength=target,
        age_days=28,
    )

    assert candidates, "No candidates met the predicted-strength target"

    for candidate in candidates:
        assert candidate["predicted_strength_mpa"] >= target
        assert candidate["strength_target_met"] is True
        assert np.isfinite(candidate["predicted_strength_mpa"])


def test_candidate_materials_stay_within_search_bounds():
    candidates = optimize_mix(
        pop_size=40,
        generations=15,
        seed=42,
        target_strength=30.0,
        age_days=28,
    )

    assert candidates, "Expected at least one feasible candidate"

    for candidate in candidates:
        for index, material in enumerate(MATERIALS):
            assert LOWER_BOUNDS[index] <= candidate[material]
            assert candidate[material] <= UPPER_BOUNDS[index]


def test_invalid_target_strength():
    for target in [0, -5, float("nan"), float("inf")]:
        with pytest.raises(ValueError):
            optimize_mix(target_strength=target)


def test_invalid_age():
    for age in [0, 366, True]:
        with pytest.raises(ValueError):
            optimize_mix(age_days=age)
