"""End-to-end checks for the local shop API and stored demo orders."""

import os
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]


class ShopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.previous_db_path = os.environ.get("PAYGUARD_DB_PATH")
        os.environ["PAYGUARD_DB_PATH"] = str(Path(cls.directory.name) / "orders.sqlite3")
        from app.main import app
        from app.db import init_db

        init_db()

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
        self.assertIn("Bài kiểm thử diễn ra như thế nào?", response.text)
        self.assertIn("Dữ liệu được đưa vào phép thử", response.text)
        self.assertIn("Kết quả thực tế sau khi chạy mã", response.text)
        self.assertIn("Mã nguồn tạo ra kết quả", response.text)
        self.assertIn("Nhận định AI trên mã nguồn của bạn", response.text)
        self.assertIn("Hai nguồn bằng chứng riêng", response.text)
        self.assertIn("ANALYSIS_TIMEOUT_MS = 60000", response.text)
        self.assertIn('id="file-name" value="snippet.txt" readonly', response.text)
        self.assertIn('id="source-file" type="file"', response.text)
        self.assertIn('value="missing_signature"', response.text)
        self.assertIn('value="wrong_signature_digest"', response.text)
        self.assertIn('value="order_id_mismatch"', response.text)
        self.assertIn('id="sample-select"', response.text)
        self.assertIn("Các mã R1–R6 nghĩa là gì?", response.text)
        self.assertIn("github.com/thuannguyen31241023190-ux/payguard/actions/runs/", response.text)

    def test_sample_endpoint_serves_only_fixed_cases(self):
        response = self.client.get("/api/samples/case_01")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["file_name"], "case_01.py")
        self.assertEqual(response.json()["code"], (ROOT / "b5_b6" / "cases" / "case_01.py").read_text(encoding="utf-8"))
        self.assertEqual(self.client.get("/api/samples/case_04").status_code, 404)
        self.assertEqual(self.client.get("/api/samples/..%2Fmain").status_code, 404)

    def test_source_endpoint_matches_running_handlers(self):
        for scenario, expected_check in (
            ("missing_signature", "verify_demo_signature"),
            ("amount_mismatch", '"amount"'),
            ("order_id_mismatch", '"amount"'),
        ):
            with self.subTest(scenario=scenario):
                response = self.client.get(f"/api/demo/source/{scenario}")
                self.assertEqual(response.status_code, 200)
                source = response.json()
                self.assertEqual(source["flawed"]["path"], "app/ipn_demo.py")
                for variant in ("flawed", "fixed"):
                    block = source[variant]
                    self.assertGreaterEqual(block["focus_line"], block["first_line"])
                    self.assertLess(block["focus_line"], block["first_line"] + len(block["lines"]))
                fixed = source["fixed"]
                focused = fixed["lines"][fixed["focus_line"] - fixed["first_line"]]
                self.assertIn(expected_check, focused)

    def test_each_scenario_persists_two_independent_orders(self):
        expected = {
            "missing_signature": ("PAID", "PENDING", "invalid_signature"),
            "invalid_signature": ("PAID", "PENDING", "invalid_signature"),
            "wrong_signature_digest": ("PAID", "PENDING", "invalid_signature"),
            "amount_mismatch": ("PAID", "PENDING", "order_data_mismatch"),
            "order_id_mismatch": ("PAID", "PENDING", "order_data_mismatch"),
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
                for variant in ("flawed", "fixed"):
                    result = run["results"][variant]
                    if scenario == "order_id_mismatch":
                        self.assertNotEqual(result["sent_order_id"], result["order_id"])
                    else:
                        self.assertEqual(result["sent_order_id"], result["order_id"])
                self.assertIn("safe_result", run["test_case"])
                self.assertIn("signature", run["test_case"])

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
