"""Check the B4 contract boundary without contacting Groq."""
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.analyzer import AnalysisError, analyze_code, redact_secrets, validate_file_content

ROOT = Path(__file__).resolve().parents[1]

class FakeClient:
    def __init__(self, answer):
        self.answer = answer
        self.messages = None
        self.messages_by_call = []
        self.calls = 0
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))
    def create(self, **kwargs):
        self.messages = kwargs["messages"]
        self.messages_by_call.append(kwargs["messages"])
        answer = self.answer[min(self.calls, len(self.answer) - 1)] if isinstance(self.answer, list) else self.answer
        self.calls += 1
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=answer), finish_reason="stop")])

class AnalyzerTests(unittest.TestCase):
    def test_redaction_and_vietnamese_prompt(self):
        self.assertNotIn("fake_secret_123", redact_secrets("secret_key = 'fake_secret_123'"))
        code = 'order["status"] = "PAID"'
        raw = json.dumps({"analysis_type": "static_code_review", "summary": "Cần xem xét", "findings": [{"id": "F1", "rule": "R6_RESULTCODE", "location": {"start_line": 1, "end_line": 1}, "claim": "Chưa thấy kiểm tra kết quả", "evidence_excerpt": code, "evidence_reason": "Dòng cập nhật trạng thái", "confidence": "medium", "confidence_reason": "Chỉ thấy một dòng", "suggested_fix": "Kiểm tra resultCode trước khi cập nhật", "needs_more_context": True}], "limitations": ["Chỉ phân tích tĩnh đoạn mã được cung cấp; chưa chạy thử chương trình."]}, ensure_ascii=False)
        client = FakeClient(raw)
        result = analyze_code("ipn_handler.py", code, client=client)
        self.assertEqual(result["analysis_type"], "static_code_review")
        self.assertIn("tiếng Việt", client.messages[0]["content"])
        self.assertEqual(result["source"], "web")
        self.assertEqual(result["findings"][0]["location"]["file"], "ipn_handler.py")

    def test_b6_name_must_match_exact_fixture(self):
        case_01 = (ROOT / "b5_b6/cases/case_01.py").read_text(encoding="utf-8")
        case_02 = (ROOT / "b5_b6/cases/case_02.py").read_text(encoding="utf-8")
        self.assertEqual(validate_file_content("case01", case_01), "case_01.py")
        self.assertEqual(validate_file_content("case_01.py", case_01.replace("\n", "\r\n")), "case_01.py")
        with self.assertRaises(AnalysisError) as error:
            validate_file_content("case01", case_02)
        self.assertEqual(error.exception.code, "file_content_mismatch")

    def test_retries_bad_citation_then_accepts_valid_response(self):
        code = 'order["status"] = "PAID"'
        report = {"analysis_type": "static_code_review", "summary": "Cần xem xét", "findings": [{"id": "F1", "rule": "R6_RESULTCODE", "location": {"start_line": 1, "end_line": 1}, "claim": "Chưa thấy kiểm tra kết quả", "evidence_excerpt": code, "evidence_reason": "Dòng cập nhật trạng thái", "confidence": "medium", "confidence_reason": "Chỉ thấy một dòng", "suggested_fix": "Kiểm tra resultCode", "needs_more_context": True}], "limitations": ["Chỉ phân tích tĩnh đoạn mã được cung cấp; chưa chạy thử chương trình."]}
        bad = json.loads(json.dumps(report))
        bad["findings"][0]["evidence_excerpt"] = "không có trong code"
        client = FakeClient([json.dumps(bad), json.dumps(report)])
        result = analyze_code("snippet.py", code, client=client)
        self.assertEqual(client.calls, 2)
        self.assertIn("trích dẫn sai", client.messages_by_call[1][-1]["content"])
        self.assertEqual(len(result["findings"]), 1)

    def test_rejects_bad_json_and_input(self):
        with self.assertRaises(AnalysisError):
            analyze_code("ipn_handler.py", "pass", client=FakeClient("not json"))
        with self.assertRaises(AnalysisError):
            analyze_code("ipn_handler.py", "", client=FakeClient("{}"))

    def test_http_endpoint(self):
        from app.main import app
        with TestClient(app) as web, patch("app.main.analyze_code", return_value={"analysis_type": "static_code_review", "summary": "Đã phân tích", "findings": [], "limitations": [], "source": "web"}):
            response = web.post("/api/analyze", json={"file_name": "ipn_handler.py", "code": "pass"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["summary"], "Đã phân tích")
        case_02 = (ROOT / "b5_b6/cases/case_02.py").read_text(encoding="utf-8")
        with TestClient(app) as web:
            mismatch = web.post("/api/analyze", json={"file_name": "case01", "code": case_02})
        self.assertEqual(mismatch.status_code, 400)
        self.assertEqual(mismatch.json()["detail"]["code"], "file_content_mismatch")

    def test_ai_failure_does_not_disable_shop(self):
        from app.main import app
        for code, status in (("rate_limited", 503), ("invalid_response", 502)):
            with self.subTest(code=code), TestClient(app) as web, patch(
                "app.main.analyze_code", side_effect=AnalysisError(code, "Dịch vụ AI chưa trả kết quả hợp lệ.")
            ):
                failed = web.post("/api/analyze", json={"file_name": "snippet.py", "code": "pass"})
                self.assertEqual(failed.status_code, status)
                self.assertEqual(failed.json()["detail"]["code"], code)
                shop = web.post("/api/demo/run", json={"scenario": "missing_signature"})
                self.assertEqual(shop.status_code, 200)
                self.assertEqual(shop.json()["results"]["fixed"]["after"], "PENDING")

if __name__ == "__main__":
    unittest.main()
