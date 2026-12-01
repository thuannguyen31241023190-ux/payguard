"""S1–S5 boundaries for user code, outbound AI payloads and request limits."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.ai_limit import GLOBAL, PER_CLIENT, _all, _clients, _lock, allow_request
from app.analyzer import analyze_code, redact_secrets
from app.main import app
from app import ci_scan


class RecordingClient:
    def __init__(self):
        self.messages = None
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.messages = kwargs["messages"]
        answer = {"analysis_type": "static_code_review", "summary": "Không thấy lỗi trong phạm vi mã", "findings": [], "limitations": ["Chỉ phân tích tĩnh đoạn mã được cung cấp; chưa chạy thử chương trình."]}
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(answer, ensure_ascii=False)), finish_reason="stop")])


class SafetyTests(unittest.TestCase):
    def test_user_code_is_text_and_url_is_not_requested(self):
        with tempfile.TemporaryDirectory() as folder:
            marker = Path(folder) / "should_not_exist"
            code = f'import urllib.request\nurllib.request.urlopen("https://example.invalid/test")\nopen({str(marker)!r}, "w").write("executed")'
            client = RecordingClient()
            with patch("urllib.request.urlopen", side_effect=AssertionError("unexpected outbound request")):
                analyze_code("snippet.py", code, client=client)
            self.assertFalse(marker.exists())
            self.assertIn("example.invalid", client.messages[1]["content"])

    def test_fake_credentials_are_redacted_before_ai_call(self):
        tokens = ["fake_secret_123456", "FAKE_BEARER_123456", "gsk_FAKE_TEST_KEY_123456789"]
        code = "secret_key = 'fake_secret_123456'\n# Authorization: Bearer FAKE_BEARER_123456\nvalue = 'gsk_FAKE_TEST_KEY_123456789'"
        client = RecordingClient()
        analyze_code("snippet.py", code, client=client)
        sent = client.messages[1]["content"]
        for token in tokens:
            self.assertNotIn(token, sent)
        self.assertIn("[ĐÃ CHE]", sent)
        self.assertEqual(redact_secrets(code).count("[ĐÃ CHE]"), 3)

    def test_burst_limit_and_expiry(self):
        with _lock:
            _clients.clear()
            _all.clear()
        for n in range(PER_CLIENT):
            self.assertTrue(allow_request("test-one", now=float(n)))
        self.assertFalse(allow_request("test-one", now=5.5))
        self.assertTrue(allow_request("test-one", now=61.0))
        with _lock:
            _clients.clear()
            _all.clear()
        for n in range(GLOBAL):
            self.assertTrue(allow_request(f"client-{n}", now=100.0))
        self.assertFalse(allow_request("extra", now=100.0))

    def test_local_limit_does_not_block_shop(self):
        with TestClient(app) as web, patch("app.main.allow_request", return_value=False):
            response = web.post("/api/analyze", json={"file_name": "snippet.py", "code": "pass"})
            self.assertEqual(response.status_code, 429)
            self.assertEqual(response.json()["detail"]["code"], "local_rate_limited")
            self.assertEqual(web.post("/api/demo/run", json={"scenario": "valid"}).status_code, 200)

    def test_ci_reads_team_fixture_as_text_and_writes_no_code_to_summary(self):
        with tempfile.TemporaryDirectory() as folder:
            summary = Path(folder) / "summary.md"
            with patch.dict("os.environ", {"GITHUB_STEP_SUMMARY": str(summary), "GITHUB_SHA": "fake-commit"}), patch(
                "app.ci_scan.analyze_code", return_value={"findings": []}
            ) as review:
                self.assertEqual(ci_scan.main(), 0)
            self.assertEqual(review.call_args.args[0], "case_03.py")
            self.assertIn("def handle_ipn", review.call_args.args[1])
            self.assertEqual(review.call_args.kwargs["source"], "ci")
            self.assertEqual(review.call_args.kwargs["commit"], "fake-commit")
            self.assertNotIn("def handle_ipn", summary.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
