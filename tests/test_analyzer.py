"""Check the B4 contract boundary without contacting Groq."""
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.analyzer import AnalysisError, analyze_code, redact_secrets, validate_file_content
from app.languages import detect_language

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
        self.last_model = kwargs["model"]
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

    def test_non_python_language_reaches_prompt_and_keeps_citation(self):
        code = 'order.status = "PAID";'
        report = {"analysis_type": "static_code_review", "summary": "Cần xem xét", "findings": [{"id": "F1", "rule": "R6_RESULTCODE", "location": {"start_line": 1, "end_line": 1}, "claim": "Chưa thấy kiểm tra kết quả", "evidence_excerpt": code, "evidence_reason": "Dòng cập nhật trạng thái", "confidence": "medium", "confidence_reason": "Chỉ thấy một dòng", "suggested_fix": "Kiểm tra resultCode", "needs_more_context": True}], "limitations": ["Chỉ phân tích tĩnh đoạn mã được cung cấp; chưa chạy thử chương trình."]}
        client = FakeClient(json.dumps(report, ensure_ascii=False))
        result = analyze_code("handler.ts", code, client=client)
        self.assertIn("Ngôn ngữ: TypeScript", client.messages[1]["content"])
        self.assertEqual(client.last_model, "openai/gpt-oss-120b")
        self.assertEqual(result["language"], "TypeScript")
        self.assertEqual(result["findings"][0]["evidence_excerpt"], code)
        self.assertEqual(detect_language("src/Handler.java"), "Java")
        self.assertEqual(detect_language("webhook.go"), "Go")
        self.assertEqual(detect_language("unusual.extension", "Elixir"), "Elixir")

    def test_non_python_secret_is_masked_and_api_language_is_forwarded(self):
        code = "const clientSecret = `FAKE_SECRET_JS_123456`;\norder.status = 'PAID';"
        client = FakeClient(json.dumps({"analysis_type": "static_code_review", "summary": "Không thấy lỗi trong phạm vi mã", "findings": [], "limitations": ["Chỉ phân tích tĩnh đoạn mã được cung cấp; chưa chạy thử chương trình."]}, ensure_ascii=False))
        analyze_code("handler.js", code, client=client)
        self.assertNotIn("FAKE_SECRET_JS_123456", client.messages[1]["content"])
        self.assertIn("Ngôn ngữ: JavaScript", client.messages[1]["content"])
        self.assertNotIn("FAKE_SECRET_GO_123456", redact_secrets('apiKey := "FAKE_SECRET_GO_123456"'))
        from app.main import app
        with TestClient(app) as web, patch("app.main.analyze_code", return_value={"findings": []}) as review:
            self.assertEqual(web.post("/api/analyze", json={"file_name": "handler.cs", "code": "pass", "language": "C#"}).status_code, 200)
            self.assertEqual(review.call_args.kwargs["language"], "C#")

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

    def test_retries_provider_schema_validation_error(self):
        answer = json.dumps({"analysis_type": "static_code_review", "summary": "Không thấy lỗi trong phạm vi mã", "findings": [], "limitations": ["Chỉ phân tích tĩnh đoạn mã được cung cấp; chưa chạy thử chương trình."]}, ensure_ascii=False)
        class SchemaClient(FakeClient):
            def create(self, **kwargs):
                if self.calls == 0:
                    self.calls += 1
                    error = RuntimeError("provider schema failure")
                    error.status_code = 400
                    error.body = {"error": {"code": "json_validate_failed"}}
                    raise error
                self.second_format = kwargs["response_format"]["type"]
                return super().create(**kwargs)
        client = SchemaClient(answer)
        self.assertEqual(analyze_code("handler.js", "const ok = true;", client=client)["language"], "JavaScript")
        self.assertEqual(client.calls, 2)
        self.assertEqual(client.second_format, "json_object")

    def test_json_object_retry_sends_schema(self):
        answer = json.dumps({"analysis_type": "static_code_review", "summary": "Không thấy lỗi trong phạm vi mã", "findings": [], "limitations": ["Chỉ phân tích tĩnh đoạn mã được cung cấp; chưa chạy thử chương trình."]}, ensure_ascii=False)
        class SchemaClient(FakeClient):
            def create(self, **kwargs):
                if self.calls == 0:
                    self.calls += 1
                    error = RuntimeError("provider schema failure")
                    error.status_code = 400
                    error.body = {"error": {"code": "json_validate_failed"}}
                    raise error
                return super().create(**kwargs)
        client = SchemaClient(answer)
        analyze_code("handler.py", "ok = True", client=client)
        self.assertIn("SCHEMA JSON BẮT BUỘC", client.messages[0]["content"])
        self.assertIn("evidence_excerpt", client.messages[0]["content"])

    def test_missing_static_limit_is_added_not_rejected(self):
        answer = json.dumps({"analysis_type": "static_code_review", "summary": "Không thấy lỗi trong phạm vi mã", "findings": [], "limitations": ["Không thấy toàn bộ dự án."]}, ensure_ascii=False)
        client = FakeClient(answer)
        result = analyze_code("handler.py", "ok = True", client=client)
        self.assertEqual(client.calls, 1)
        self.assertEqual(result["limitations"][0], "Chỉ phân tích tĩnh đoạn mã được cung cấp; chưa chạy thử chương trình.")
        self.assertIn("Không thấy toàn bộ dự án.", result["limitations"])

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
