
from core.is_validator import validate_batch_tolerances

target = {
    "cement": 350,
    "blast_furnace_slag": 0,
    "fly_ash": 0,
    "fine_aggregate": 775,
    "coarse_aggregate": 1050,
    "water": 185,
    "superplasticizer": 5,
}

actual = target.copy()
actual["cement"] = 360

result = validate_batch_tolerances(target, actual)

print("Overall result:", "PASS" if result["valid"] else "FAIL")

for item in result["results"]:
    if item["material"] == "cement":
        print("Cement deviation:", item["deviation_percent"], "%")
        print("Allowed tolerance:", item["tolerance_percent"], "%")
        print("Cement check:", "PASS" if item["passed"] else "FAIL")

print("Errors:", result["errors"])
