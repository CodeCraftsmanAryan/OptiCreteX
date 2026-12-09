
from flask import Flask, jsonify, request
from flask_cors import CORS

from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb

from core.optimizer import optimize_mix
from core.is_validator import validate_batch_tolerances


app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).resolve().parent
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

ALLOWED_STRUCTURES = {
    "Bridge",
    "Column",
    "Beam",
    "Slab",
    "Foundation",
    "Retaining Wall",
    "Road/Pavement",
    "Tunnel",
}

# Illustrative default material prices (INR per kg).
# Editable estimates, not verified market rates.
MATERIAL_PRICES = {
    "cement": 7.0,
    "blast_furnace_slag": 1.5,
    "fly_ash": 2.0,
    "water": 0.05,
    "superplasticizer": 80.0,
    "coarse_aggregate": 1.2,
    "fine_aggregate": 1.0,
}

# Illustrative embodied CO2 emission factors (kg CO2e per kg).
CO2_FACTORS = {
    "cement": 0.85,
    "blast_furnace_slag": 0.07,
    "fly_ash": 0.02,
    "water": 0.0003,
    "superplasticizer": 2.0,
    "coarse_aggregate": 0.005,
    "fine_aggregate": 0.004,
}

# Load the trained XGBoost model.
model = xgb.XGBRegressor()
model.load_model(str(MODEL_FILE))

def calculate_mix_impact(mix):
    """Estimate material cost and embodied CO2 per m3."""

    material_cost = sum(
        float(mix.get(material, 0)) * price
        for material, price in MATERIAL_PRICES.items()
    )

    co2_emissions = sum(
        float(mix.get(material, 0)) * factor
        for material, factor in CO2_FACTORS.items()
    )

    return {
        "estimated_cost_inr_per_m3": round(material_cost, 2),
        "estimated_co2_kg_per_m3": round(co2_emissions, 2),
    }


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "project": "OptiCreteX",
        "status": "running",
        "message": "Concrete Mix Intelligence API",
        "model": "XGBoost",
    }), 200


@app.route("/api/v1/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "healthy",
        "model": "XGBoost",
    }), 200


@app.route("/api/v1/predict", methods=["POST"])
def predict_strength():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must be a JSON object."
        }), 400

    missing = [
        feature for feature in FEATURES
        if feature not in data
    ]

    if missing:
        return jsonify({
            "error": "Missing required features.",
            "missing_features": missing,
        }), 400

    values = {}

    for feature in FEATURES:
        value = data[feature]

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
        ):
            return jsonify({
                "error": f"'{feature}' must be a number."
            }), 400

        if not np.isfinite(value) or value < 0:
            return jsonify({
                "error": (
                    f"'{feature}' must be a finite, "
                    "non-negative number."
                )
            }), 400

        values[feature] = value

    if values["age_days"] <= 0:
        return jsonify({
            "error": "'age_days' must be greater than zero."
        }), 400

    input_data = pd.DataFrame(
        [values],
        columns=FEATURES
    )

    prediction = float(model.predict(input_data)[0])

    return jsonify({
        "predicted_compressive_strength_mpa": round(
            prediction, 2
        ),
        "unit": "MPa",
        "model": "XGBoost",
        "notice": (
            "Prediction only; not a certified concrete mix design."
        ),
    }), 200


@app.route("/api/v1/validate-batch", methods=["POST"])
def validate_batch():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must be a JSON object."
        }), 400

    target = data.get("target")
    actual = data.get("actual")

    if (
        not isinstance(target, dict)
        or not isinstance(actual, dict)
    ):
        return jsonify({
            "error": (
                "Both 'target' and 'actual' "
                "must be JSON objects."
            )
        }), 400

    result = validate_batch_tolerances(target, actual)

    return jsonify(result), 200



@app.route("/api/v1/optimize", methods=["POST"])
def optimize_concrete_mix():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must be a JSON object."
        }), 400

    target_strength = data.get("target_strength", 30.0)
    age_days = data.get("age_days", 28)
    pop_size = data.get("pop_size", 40)
    generations = data.get("generations", 50)

    concrete_type = data.get("concrete_type", "rcc")
    exposure = data.get("exposure", "moderate")
    grade = data.get("grade", "M30")

    structure_type = data.get("structure_type", "Bridge")

    if (
        not isinstance(structure_type, str)
        or structure_type not in ALLOWED_STRUCTURES
    ):
        return jsonify({
            "error": (
                "Invalid structure_type. Choose one of: "
                + ", ".join(sorted(ALLOWED_STRUCTURES))
            )
        }), 400

    if (
        isinstance(target_strength, bool)
        or not isinstance(target_strength, (int, float))
        or not np.isfinite(target_strength)
        or target_strength <= 0
    ):
        return jsonify({
            "error": (
                "'target_strength' must be a finite, "
                "positive number."
            )
        }), 400

    if (
        isinstance(age_days, bool)
        or not isinstance(age_days, int)
        or not 1 <= age_days <= 365
    ):
        return jsonify({
            "error": (
                "'age_days' must be an integer "
                "between 1 and 365."
            )
        }), 400

    if (
        isinstance(pop_size, bool)
        or not isinstance(pop_size, int)
        or pop_size < 2
    ):
        return jsonify({
            "error": "'pop_size' must be an integer of at least 2."
        }), 400

    if (
        isinstance(generations, bool)
        or not isinstance(generations, int)
        or generations < 1
    ):
        return jsonify({
            "error": "'generations' must be a positive integer."
        }), 400

    # Validate the original concrete mix.
    original_mix = data.get("original_mix")

    if not isinstance(original_mix, dict):
        return jsonify({
            "error": "'original_mix' must be a JSON object."
        }), 400

    for material in MATERIAL_PRICES:
        value = original_mix.get(material)

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not np.isfinite(value)
            or value < 0
        ):
            return jsonify({
                "error": (
                    f"original_mix['{material}'] "
                    "must be a finite, non-negative number."
                )
            }), 400

    # Calculate original mix cost and CO2.
    original_impact = calculate_mix_impact(original_mix)

    try:
        candidates = optimize_mix(
            target_strength=target_strength,
            age_days=age_days,
            pop_size=pop_size,
            generations=generations,
            concrete_type=concrete_type,
            exposure=exposure,
            grade=grade,
        )

    except ValueError as exc:
        return jsonify({
            "error": str(exc)
        }), 400

    except Exception:
        app.logger.exception(
            "Concrete mix optimization failed"
        )
        return jsonify({
            "error": (
                "Optimization failed due to an "
                "internal server error."
            )
        }), 500

    return jsonify({
        "target_strength_mpa": float(target_strength),
        "age_days": age_days,
        "candidate_count": len(candidates),
        "original_impact": original_impact,
        "material_prices": MATERIAL_PRICES,
        "co2_factors": CO2_FACTORS,
        "candidates": candidates,
        "notice": (
            "Model predictions only; engineering checks and "
            "laboratory validation are required. These are "
            "not certified mix designs. Cost and CO2 values "
            "are estimates based on illustrative factors."
        ),
    }), 200



@app.route("/api/v1/analyze-cad", methods=["POST"])
def analyze_cad_drawing():
    """Inspect a DXF drawing and estimate concrete quantities.

    This is a preliminary quantity estimate, not a structural
    design or certified concrete mix recommendation.
    """
    upload = request.files.get("file")

    if upload is None or not upload.filename:
        return jsonify({
            "error": (
                "Upload a DXF drawing using the 'file' field."
            )
        }), 400

    if Path(upload.filename).suffix.lower() != ".dxf":
        return jsonify({
            "error": (
                "Only .dxf files are supported directly. "
                "Export DWG drawings to DXF from AutoCAD first."
            )
        }), 400

    try:
        thickness_m = float(
            request.form.get("thickness_m", "0.15")
        )
        age_days = int(
            request.form.get("age_days", "28")
        )
        drawing_units = request.form.get(
            "drawing_units", "mm"
        ).lower()

    except (TypeError, ValueError):
        return jsonify({
            "error": (
                "Thickness and concrete age must be valid numbers."
            )
        }), 400

    if (
        not np.isfinite(thickness_m)
        or not 0 < thickness_m <= 10
    ):
        return jsonify({
            "error": (
                "thickness_m must be greater than 0 "
                "and no more than 10 metres."
            )
        }), 400

    if not 1 <= age_days <= 365:
        return jsonify({
            "error": (
                "age_days must be an integer from 1 to 365."
            )
        }), 400

    unit_scale = {
        "mm": 0.001,
        "cm": 0.01,
        "m": 1.0,
        "in": 0.0254,
        "ft": 0.3048,
    }

    if drawing_units not in unit_scale:
        return jsonify({
            "error": (
                "drawing_units must be one of: mm, cm, m, in, ft."
            )
        }), 400

    temp_path = None

    try:
        import ezdxf
        import math
        import os
        import tempfile
        from collections import Counter

        # Save the upload to a temporary DXF file.
        # Close the file before ezdxf reads it on Windows.
        try:
            with tempfile.NamedTemporaryFile(
                suffix=".dxf",
                delete=False
            ) as temp_file:
                temp_path = temp_file.name

            upload.save(temp_path)
            doc = ezdxf.readfile(temp_path)

        finally:
            if temp_path and os.path.exists(temp_path):
                os.unlink(temp_path)
                temp_path = None

        msp = doc.modelspace()

        entity_counts = Counter()
        layer_counts = Counter()
        extracted_text = []
        closed_polyline_areas = []
        xs, ys = [], []

        def add_xy(x, y):
            if (
                math.isfinite(float(x))
                and math.isfinite(float(y))
            ):
                xs.append(float(x))
                ys.append(float(y))

        for entity in msp:
            kind = entity.dxftype()

            entity_counts[kind] += 1
            layer_counts[str(entity.dxf.layer)] += 1

            try:
                if kind == "LINE":
                    for point in (
                        entity.dxf.start,
                        entity.dxf.end
                    ):
                        add_xy(point.x, point.y)

                elif kind == "CIRCLE":
                    center = entity.dxf.center
                    radius = float(entity.dxf.radius)

                    add_xy(
                        center.x - radius,
                        center.y - radius
                    )
                    add_xy(
                        center.x + radius,
                        center.y + radius
                    )

                elif kind == "ARC":
                    center = entity.dxf.center
                    radius = float(entity.dxf.radius)

                    add_xy(
                        center.x - radius,
                        center.y - radius
                    )
                    add_xy(
                        center.x + radius,
                        center.y + radius
                    )

                elif kind in ("LWPOLYLINE", "POLYLINE"):
                    is_closed = bool(entity.closed)

                    if kind == "LWPOLYLINE":
                        points = [
                            (float(p[0]), float(p[1]))
                            for p in entity.get_points()
                        ]
                    else:
                        points = [
                            (
                                float(vertex.dxf.location.x),
                                float(vertex.dxf.location.y)
                            )
                            for vertex in entity.vertices
                        ]

                    for x, y in points:
                        add_xy(x, y)

                    # Preliminary area estimate for straight segments.
                    # Curved bulges, holes, and overlaps are not resolved.
                    if is_closed and len(points) >= 3:
                        area = abs(
                            sum(
                                points[i][0]
                                * points[(i + 1) % len(points)][1]
                                - points[(i + 1) % len(points)][0]
                                * points[i][1]
                                for i in range(len(points))
                            ) / 2.0
                        )

                        if area > 0:
                            closed_polyline_areas.append(area)

                elif kind in (
                    "TEXT", "MTEXT", "ATTRIB", "ATTDEF"
                ):
                    if kind in ("TEXT", "ATTRIB", "ATTDEF"):
                        raw = entity.dxf.text
                    else:
                        raw = entity.text

                    cleaned = " ".join(
                        str(raw).replace("\\P", " ").split()
                    )

                    if cleaned:
                        extracted_text.append({
                            "layer": str(entity.dxf.layer),
                            "text": cleaned[:500],
                        })

                    if kind == "TEXT":
                        point = entity.dxf.insert
                        add_xy(point.x, point.y)

                elif kind == "INSERT":
                    point = entity.dxf.insert
                    add_xy(point.x, point.y)

            except (
                AttributeError,
                TypeError,
                ValueError,
                ZeroDivisionError
            ):
                continue

        if not entity_counts:
            return jsonify({
                "error": (
                    "The DXF modelspace contains no entities "
                    "to analyze."
                )
            }), 400

        scale = unit_scale[drawing_units]
        extents = None

        if xs and ys:
            extents = {
                "min_x_m": round(min(xs) * scale, 4),
                "min_y_m": round(min(ys) * scale, 4),
                "max_x_m": round(max(xs) * scale, 4),
                "max_y_m": round(max(ys) * scale, 4),
                "width_m": round(
                    (max(xs) - min(xs)) * scale, 4
                ),
                "height_m": round(
                    (max(ys) - min(ys)) * scale, 4
                ),
            }

        plan_area_m2 = (
            sum(closed_polyline_areas) * (scale ** 2)
            if closed_polyline_areas
            else None
        )

        concrete_volume_m3 = (
            plan_area_m2 * thickness_m
            if plan_area_m2 is not None
            else None
        )

        recipe_per_m3 = {
            "cement": 350.0,
            "blast_furnace_slag": 0.0,
            "fly_ash": 0.0,
            "water": 185.0,
            "superplasticizer": 5.0,
            "coarse_aggregate": 1050.0,
            "fine_aggregate": 775.0,
        }

        materials = None
        predicted_strength = None

        if (
            concrete_volume_m3 is not None
            and concrete_volume_m3 > 0
        ):
            materials = {
                key: round(
                    value * concrete_volume_m3, 2
                )
                for key, value in recipe_per_m3.items()
            }

            model_input = pd.DataFrame(
                [{
                    **recipe_per_m3,
                    "age_days": age_days,
                }],
                columns=FEATURES,
            )

            predicted_strength = round(
                float(model.predict(model_input)[0]),
                2,
            )

        return jsonify({
            "filename": Path(upload.filename).name,
            "format": "DXF",
            "drawing_units": drawing_units,
            "entity_count": int(sum(entity_counts.values())),
            "entity_counts": dict(
                sorted(entity_counts.items())
            ),
            "layers": [
                {
                    "name": name,
                    "entity_count": count,
                }
                for name, count in sorted(layer_counts.items())
            ],
            "text_annotations": extracted_text[:300],
            "extents": extents,
            "closed_polyline_count": len(
                closed_polyline_areas
            ),
            "estimated_plan_area_m2": (
                round(plan_area_m2, 3)
                if plan_area_m2 is not None
                else None
            ),
            "assumed_thickness_m": thickness_m,
            "estimated_concrete_volume_m3": (
                round(concrete_volume_m3, 3)
                if concrete_volume_m3 is not None
                else None
            ),
            "estimated_material_requirements_kg": materials,
            "reference_mix_per_m3_kg": recipe_per_m3,
            "predicted_compressive_strength_mpa": predicted_strength,
            "strength_age_days": age_days,
            "warnings": [
                (
                    "Preliminary drawing takeoff only. Confirm "
                    "drawing units, scale, closed boundaries, "
                    "slab thickness, openings, and overlapping "
                    "or nested polylines."
                ),
                (
                    "Material quantities use OptiCreteX's "
                    "reference mix per cubic metre; they are "
                    "not extracted specifications from the drawing."
                ),
                (
                    "Strength is an ML prediction for the reference "
                    "mix at the selected age, not a structural "
                    "capacity calculation or certified mix design."
                ),
                (
                    "The tool does not calculate reinforcement, "
                    "formwork, foundations, beams/columns, load "
                    "capacity, or code compliance."
                ),
            ],
            "notice": (
                "Have a qualified structural engineer verify "
                "drawings, loads, material grades, and quantities "
                "before construction."
            ),
        }), 200

    except ImportError:
        return jsonify({
            "error": (
                "DXF support is not installed. Install backend "
                "requirements with: pip install -r requirements.txt"
            )
        }), 500

    except Exception:
        app.logger.exception("CAD drawing analysis failed")
        return jsonify({
            "error": (
                "Could not parse this DXF. Export it as a "
                "standard 2D DXF and try again."
            )
        }), 400


@app.route("/api/v1/debug-routes", methods=["GET"])
def debug_routes():
    """List all routes registered with Flask."""
    return jsonify([
        {
            "rule": str(rule),
            "endpoint": rule.endpoint,
            "methods": sorted(rule.methods),
        }
        for rule in app.url_map.iter_rules()
    ]), 200




if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
    )
