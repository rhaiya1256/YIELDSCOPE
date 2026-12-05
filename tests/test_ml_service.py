import json
from pathlib import Path
import unittest

from fastapi.testclient import TestClient
from python_service.app import app

ROOT = Path(__file__).resolve().parents[1]


class MlServiceTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        payload = json.loads((ROOT / "examples/predict_yield_input.json").read_text())
        self.payload = {key: value for key, value in payload.items() if not key.startswith("_")}

    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "UP")

    def test_estimate_endpoint_returns_interval(self):
        response = self.client.post("/api/v1/yield-estimates", json=self.payload)
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertIn("predicted_weighted_average_yield_pct", body)
        self.assertLess(
            body["exploratory_90_percent_interval_yield_pct"]["lower"],
            body["exploratory_90_percent_interval_yield_pct"]["upper"],
        )
        self.assertEqual(body["status"], "EXPLORATORY_ONLY")

    def test_invalid_required_input_is_rejected(self):
        response = self.client.post("/api/v1/yield-estimates", json={"previous_yield_pct": "bad"})
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
