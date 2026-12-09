
from sklearn.utils import validation
from pathlib import Path
from core.is_validator import validate_mix
from core.engineering_validator import (
    validate_engineering_constraints,
    EXPOSURE_LIMITS,
    GRADE_STRENGTH,
)

import numpy as np
import pandas as pd
import xgboost as xgb
from pymoo.core.problem import ElementwiseProblem
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.optimize import minimize


BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_FILE = BASE_DIR / "models" / "xgb_28d.json"

FEATURES = [
    "cement",
    "blast_furnace_slag",
    "fly_ash",
    "water",
    "superplasticizer",
    "coarse_aggregate",
    "fine_aggregate",
    "age_days",
]

MATERIALS = FEATURES[:-1]

# Observed minimum and maximum values in the training dataset.
# These are search bounds, NOT certified engineering limits.
LOWER_BOUNDS = np.array([
    102.0, 0.0, 0.0, 121.75, 0.0, 801.0, 594.0
])

UPPER_BOUNDS = np.array([
    540.0, 359.4, 200.1, 247.0, 32.2, 1145.0, 992.6
])


def load_strength_model():
    """Load the trained XGBoost model using original, unscaled features."""
    if not MODEL_FILE.is_file():
        raise FileNotFoundError(
            f"Trained XGBoost model not found: {MODEL_FILE}"
        )

    model = xgb.XGBRegressor()
    model.load_model(str(MODEL_FILE))
    return model



class ConcreteMixProblem(ElementwiseProblem):
    """Optimize material quantities subject to strength and engineering screening."""

    def __init__(
        self,
        model,
        target_strength,
        age_days,
        concrete_type="rcc",
        exposure="moderate",
        grade="M30",
    ):
        self.model = model
        self.target_strength = float(target_strength)
        self.age_days = int(age_days)
        self.concrete_type = concrete_type
        self.exposure = exposure
        self.grade = grade

        limits = EXPOSURE_LIMITS[exposure][concrete_type]
        self.min_binder = limits["min_binder"]
        self.max_w_b = limits["max_w_b"]

        super().__init__(
            n_var=len(MATERIALS),
            n_obj=2,
            n_ieq_constr=3,
            xl=LOWER_BOUNDS,
            xu=UPPER_BOUNDS,
        )

    def _evaluate(self, x, out, *args, **kwargs):
        input_values = {
            material: float(value)
            for material, value in zip(MATERIALS, x)
        }
        input_values["age_days"] = self.age_days

        input_data = pd.DataFrame(
            [[input_values[feature] for feature in FEATURES]],
            columns=FEATURES,
        )

        predicted_strength = float(
            self.model.predict(input_data)[0]
        )

        cement = input_values["cement"]
        slag = input_values["blast_furnace_slag"]
        fly_ash = input_values["fly_ash"]
        water = input_values["water"]

        binder = cement + slag + fly_ash
        water_binder_ratio = water / binder if binder > 0 else float("inf")

        out["F"] = [float(np.sum(x)), cement]

        # Pymoo inequality constraints must be <= 0.
        out["G"] = [
            self.target_strength - predicted_strength,
            self.min_binder - binder,
            water_binder_ratio - self.max_w_b,
        ]


def optimize_mix(
     pop_size=40,
    generations=50,
    seed=42,
    target_strength=30.0,
    age_days=28,
    concrete_type="rcc",
    exposure="moderate",
    grade="M30",
):
    """Return candidates meeting the model-predicted strength target."""

    if isinstance(pop_size, bool) or not isinstance(pop_size, int):
        raise ValueError("Population size must be an integer")
    if pop_size < 2:
        raise ValueError("Population size must be at least 2")

    if isinstance(generations, bool) or not isinstance(generations, int):
        raise ValueError("Generations must be an integer")
    if generations < 1:
        raise ValueError("Generations must be at least 1")

    if (
        isinstance(target_strength, bool)
        or not isinstance(target_strength, (int, float))
        or not np.isfinite(target_strength)
        or target_strength <= 0
    ):
        raise ValueError("Target strength must be finite and positive")

    if (
        isinstance(age_days, bool)
        or not isinstance(age_days, int)
        or not 1 <= age_days <= 365
    ):
        raise ValueError("Age must be an integer between 1 and 365 days")

    model = load_strength_model()

    problem = ConcreteMixProblem(
    model=model,
    target_strength=target_strength,
    age_days=age_days,
    concrete_type=concrete_type,
    exposure=exposure,
    grade=grade,
)
    result = minimize(
        problem,
        NSGA2(pop_size=pop_size),
        termination=("n_gen", generations),
        seed=seed,
        verbose=False,
    )

    if result.X is None:
        return []

    mixes = np.atleast_2d(result.X)
    candidates = []

    for mix in mixes:
        input_values = {
            material: float(value)
            for material, value in zip(MATERIALS, mix)
        }
        input_values["age_days"] = age_days

        input_data = pd.DataFrame(
            [[input_values[feature] for feature in FEATURES]],
            columns=FEATURES,
        )

        predicted_strength = float(model.predict(input_data)[0])

        # Do not return candidates that miss the predicted target.
        if predicted_strength < target_strength:
            continue

        validation = validate_mix(input_values)
        if not validation["valid"]:
            continue

        engineering_validation = validate_engineering_constraints(
        input_values,
        concrete_type=concrete_type,
        exposure=exposure,
        grade=grade,
        )

        if not engineering_validation["valid"]:
            continue
        

        candidates.append({
            **input_values,
            "total_material": float(np.sum(mix)),
            "cement_objective": float(input_values["cement"]),
            "predicted_strength_mpa": predicted_strength,
            "target_strength_mpa": float(target_strength),
            "strength_target_met": True,
            "engineering_validation": engineering_validation,
            "age_days": age_days,
            "notice": (
                "Model prediction only; not a certified concrete "
                "mix design."
            ),
        })

    return candidates
