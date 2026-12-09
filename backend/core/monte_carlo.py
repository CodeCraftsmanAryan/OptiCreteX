import numpy as np


def simulate_quantity(
    mean: float,
    std_dev: float,
    simulations: int = 10_000,
    seed: int | None = None,
) -> dict:
    """Simulate uncertainty in a quantity using a normal distribution."""

    if mean < 0:
        raise ValueError("Mean cannot be negative")

    if std_dev < 0:
        raise ValueError("Standard deviation cannot be negative")

    if simulations <= 0:
        raise ValueError("Simulations must be greater than zero")

    rng = np.random.default_rng(seed)

    samples = rng.normal(
        loc=mean,
        scale=std_dev,
        size=simulations,
    )

    # Quantities cannot be negative.
    samples = np.maximum(samples, 0)

    return {
        "mean": float(np.mean(samples)),
        "std_dev": float(np.std(samples)),
        "p05": float(np.percentile(samples, 5)),
        "p50": float(np.percentile(samples, 50)),
        "p95": float(np.percentile(samples, 95)),
        "simulations": simulations,
    }