import sys
import unittest
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from app import app

class TestOptiCreteXAPI(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    def test_home(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["project"], "OptiCreteX")

    def test_health(self):
        response = self.client.get("/api/v1/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "healthy")

    def test_valid_prediction(self):
        mix = {
            "cement": 350,
            "blast_furnace_slag": 0,
            "fly_ash": 0,
            "water": 185,
            "superplasticizer": 5,
            "coarse_aggregate": 1050,
            "fine_aggregate": 775,
            "age_days": 28,
        }

        response = self.client.post("/api/v1/predict", json=mix)

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "predicted_compressive_strength_mpa",
            response.json,
        )

    def test_missing_features(self):
        response = self.client.post(
            "/api/v1/predict",
            json={"cement": 350},
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("missing_features", response.json)

    def test_negative_quantity(self):
        mix = {
            "cement": -350,
            "blast_furnace_slag": 0,
            "fly_ash": 0,
            "water": 185,
            "superplasticizer": 5,
            "coarse_aggregate": 1050,
            "fine_aggregate": 775,
            "age_days": 28,
        }

        response = self.client.post("/api/v1/predict", json=mix)

        self.assertEqual(response.status_code, 400)

    
    def test_optimize_valid_request(self):
        response = self.client.post(
            "/api/v1/optimize",
            json={
                "target_strength": 30,
                "age_days": 28,
                "pop_size": 20,
                "generations": 5,
            },
        )

        self.assertEqual(response.status_code, 200)

        data = response.get_json()
        self.assertEqual(data["target_strength_mpa"], 30.0)
        self.assertEqual(data["age_days"], 28)
        self.assertGreater(data["candidate_count"], 0)
        self.assertEqual(
            data["candidate_count"],
            len(data["candidates"]),
        )

        for candidate in data["candidates"]:
            self.assertGreaterEqual(
                candidate["predicted_strength_mpa"], 30
            )
            self.assertTrue(candidate["strength_target_met"])

    def test_optimize_invalid_target_strength(self):
        response = self.client.post(
            "/api/v1/optimize",
            json={"target_strength": -10},
        )

        self.assertEqual(response.status_code, 400)

    def test_optimize_invalid_age(self):
        response = self.client.post(
            "/api/v1/optimize",
            json={"age_days": 366},
        )

        self.assertEqual(response.status_code, 400)

    def test_optimize_invalid_population_and_generations(self):
        invalid_requests = [
            {"pop_size": 1},
            {"generations": 0},
        ]

        for payload in invalid_requests:
            with self.subTest(payload=payload):
                response = self.client.post(
                    "/api/v1/optimize",
                    json=payload,
                )
                self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
