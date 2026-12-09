import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from core.monte_carlo import simulate_quantity


def test_simulation_returns_expected_fields():
    result = simulate_quantity(
        mean=350,
        std_dev=10,
        simulations=1000,
        seed=42,
    )

    assert set(result.keys()) == {
        "mean",
        "std_dev",
        "p05",
        "p50",
        "p95",
        "simulations",
    }
    assert result["simulations"] == 1000


def test_simulation_is_reproducible():
    first = simulate_quantity(350, 10, 1000, seed=42)
    second = simulate_quantity(350, 10, 1000, seed=42)

    assert first == second


def test_negative_mean_is_rejected():
    try:
        simulate_quantity(-10, 2)
        assert False, "Expected ValueError"
    except ValueError:
        pass
