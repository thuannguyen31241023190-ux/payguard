"""End-to-end checks for the local shop API and stored demo orders."""

import os
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient


class ShopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.previous_db_path = os.environ.get("PAYGUARD_DB_PATH")
        os.environ["PAYGUARD_DB_PATH"] = str(Path(cls.directory.name) / "orders.sqlite3")
        from app.main import app

        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        if cls.previous_db_path is None:
            os.environ.pop("PAYGUARD_DB_PATH", None)
        else:
            os.environ["PAYGUARD_DB_PATH"] = cls.previous_db_path
        cls.directory.cleanup()

    def test_shop_page_shows_demo_controls(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Cửa hàng Mây", response.text)
        self.assertIn("Trước IPN", response.text)
        self.assertIn("Sau IPN", response.text)
        self.assertIn('value="missing_signature"', response.text)
        self.assertIn('value="wrong_signature_digest"', response.text)

    def test_each_scenario_persists_two_independent_orders(self):
        expected = {
            "missing_signature": ("PAID", "PENDING", "invalid_signature"),
            "invalid_signature": ("PAID", "PENDING", "invalid_signature"),
            "wrong_signature_digest": ("PAID", "PENDING", "invalid_signature"),
            "amount_mismatch": ("PAID", "PENDING", "order_data_mismatch"),
            "valid": ("PAID", "PAID", "accepted"),
        }
        for scenario, (flawed_status, fixed_status, fixed_reason) in expected.items():
            with self.subTest(scenario=scenario):
                response = self.client.post("/api/demo/run", json={"scenario": scenario})
                self.assertEqual(response.status_code, 200)
                run = response.json()
                flawed = run["results"]["flawed"]
                fixed = run["results"]["fixed"]
                self.assertNotEqual(flawed["order_id"], fixed["order_id"])
                self.assertEqual((flawed["before"], fixed["before"]), ("PENDING", "PENDING"))
                self.assertEqual((flawed["after"], fixed["after"]), (flawed_status, fixed_status))
                self.assertEqual(fixed["reason"], fixed_reason)

                stored_run = self.client.get(f"/api/demo/runs/{run['run_id']}")
                self.assertEqual(stored_run.status_code, 200)
                self.assertEqual(stored_run.json(), run)
                for variant, expected_status in (("flawed", flawed_status), ("fixed", fixed_status)):
                    order_id = run["results"][variant]["order_id"]
                    stored_order = self.client.get(f"/api/orders/{order_id}")
                    self.assertEqual(stored_order.status_code, 200)
                    self.assertEqual(stored_order.json()["status"], expected_status)


if __name__ == "__main__":
    unittest.main()
