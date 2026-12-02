"""Shared static IPN review core for the web and a future CLI."""
from __future__ import annotations
import json
import os
import re
from pathlib import Path
from typing import Any
from groq import Groq
from b5_b6.run_b5 import LIMIT, check_report, mask_secrets, number_lines
from app.languages import detect_language

HERE = Path(__file__).resolve().parents[1] / "b5_b6"
MODEL = "openai/gpt-oss-20b"
MULTILANGUAGE_MODEL = "openai/gpt-oss-120b"
MAX_CODE_CHARS = 20_000
CASE_NAME = re.compile(r"case_?0?([1-6])(?:\.py)?$", re.IGNORECASE)

class AnalysisError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code

def redact_secrets(code: str) -> str:
    return mask_secrets(code)

def validate_file_content(file_name: str, code: str) -> str:
    name = Path(file_name.replace("\\", "/")).name
    match = CASE_NAME.fullmatch(name)
    if match:
        canonical = f"case_0{match.group(1)}.py"
        expected = (HERE / "cases" / canonical).read_text(encoding="utf-8")
        normalize = lambda value: value.replace("\r\n", "\n").rstrip("\n")
        if normalize(code) != normalize(expected):
            raise AnalysisError("file_content_mismatch", f"Tên {name} không khớp nội dung {canonical} trong bộ B6. Hãy dán đúng file hoặc đổi tên theo nội dung thực tế.")
        return canonical
    return name

def _request_review(client: Any, key: str | None, system: str, user: str, schema: dict, feedback: str = "", prior: dict | None = None, json_mode: bool = False, model: str = MODEL) -> dict:
    try:
        if json_mode:  # json_object khong rang buoc cau truc, nen dua schema vao prompt
            system = system + "\n\nSCHEMA JSON BẮT BUỘC:\n" + json.dumps(schema, ensure_ascii=False)
        messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        if feedback:
            if prior is not None:
                messages.append({"role": "assistant", "content": json.dumps(prior, ensure_ascii=False)})
            messages.append({"role": "user", "content": feedback})
        response = (client or Groq(api_key=key)).chat.completions.create(
            model=model,
            messages=messages,
            response_format={"type": "json_object"} if json_mode else {"type": "json_schema", "json_schema": {"name": "payguard_static_review", "strict": True, "schema": schema}},
            max_tokens=4000, temperature=0, extra_body={"reasoning_effort": "low"}, timeout=25,
        )
        if response.choices[0].finish_reason == "length":
            raise AnalysisError("invalid_response", "Phản hồi AI bị cắt.")
        return json.loads(response.choices[0].message.content or "")
    except json.JSONDecodeError as exc:
        raise AnalysisError("invalid_response", "AI trả JSON không đọc được.") from exc
    except AnalysisError:
        raise
    except Exception as exc:
        body = getattr(exc, "body", None)
        if getattr(exc, "status_code", None) == 400 and isinstance(body, dict) and body.get("error", {}).get("code") == "json_validate_failed":
            raise AnalysisError("provider_schema_error", "AI không tạo được JSON đúng cấu trúc; cần thử lại.") from exc
        if getattr(exc, "status_code", None) == 429:
            message = str(exc)
            wait = re.search(r"Please try again in ([\d.]+[smh](?:[\d.]+[smh])*)", message)
            detail = f" Groq đề nghị thử lại sau {wait.group(1)}." if wait else " Hãy thử lại sau."
            raise AnalysisError("rate_limited", "Dịch vụ AI đang hết hạn mức." + detail) from exc
        raise AnalysisError("service_error", "Không gọi được dịch vụ AI lúc này.") from exc

def _ensure_limit(value: Any) -> None:
    """Cau gioi han phan tich tinh la su that co dinh cua san pham; chuong trinh tu bao dam thay vi tu choi ca bao cao."""
    if isinstance(value, dict) and isinstance(value.get("limitations"), list) and not any("chưa chạy thử" in str(x) for x in value["limitations"]):
        value["limitations"].insert(0, LIMIT)

def analyze_code(file_name: str, code: str, *, language: str | None = None, source: str = "web", commit: str | None = None, client: Any = None) -> dict:
    if not isinstance(file_name, str) or not file_name.strip() or len(file_name) > 120 or any(c in file_name for c in "\r\n\t"):
        raise AnalysisError("invalid_input", "Tên file không hợp lệ.")
    if not isinstance(code, str) or not code.strip() or len(code) > MAX_CODE_CHARS:
        raise AnalysisError("invalid_input", f"Code phải có nội dung và không quá {MAX_CODE_CHARS} ký tự.")
    file_name = validate_file_content(file_name, code)
    try:
        detected_language = detect_language(file_name, language)
    except ValueError as exc:
        raise AnalysisError("invalid_input", "Tên ngôn ngữ không hợp lệ.") from exc
    selected_model = MODEL if detected_language == "Python" else MULTILANGUAGE_MODEL
    key = os.getenv("GROQ_API_KEY")
    if client is None and (not key or key.startswith("replace_with")):
        raise AnalysisError("not_configured", "Máy chủ chưa cấu hình khóa Groq.")
    safe_code = mask_secrets(code)
    system = (HERE / "prompt_system.txt").read_text(encoding="utf-8")
    template = (HERE / "prompt_user_template.txt").read_text(encoding="utf-8")
    schema = json.loads((HERE / "ai_output_schema.json").read_text(encoding="utf-8"))
    user = template.format(file=file_name, language=detected_language, numbered_code=number_lines(safe_code))
    last_error = None
    feedback = ""
    prior = None
    for _ in range(2):
        try:
            value = _request_review(client, key, system, user, schema, feedback, prior, json_mode=bool(last_error and last_error.code == "provider_schema_error"), model=selected_model)
            _ensure_limit(value)
            errors, warnings = check_report(value, safe_code)
            if errors:
                feedback = "JSON trước sai hợp đồng B4: " + "; ".join(errors) + ". Hãy xuất lại toàn bộ JSON đúng schema."
                prior = value
                raise AnalysisError("invalid_response", "AI trả kết quả không đúng hợp đồng B4: " + "; ".join(errors))
            if any(problems for _, problems in warnings):
                details = "; ".join(f"{fid}: {', '.join(problems)}" for fid, problems in warnings if problems)
                feedback = ("Phản hồi trước có trích dẫn sai: " + details + ". Hãy xuất lại toàn bộ JSON. "
                            "Mỗi evidence_excerpt phải chép nguyên văn đúng MỘT dòng code (bỏ tiền tố số dòng và khoảng trắng đầu dòng), "
                            "start_line và end_line phải bao gồm đúng dòng đó. Nếu không thể trích chính xác, bỏ finding đó và nêu giới hạn. "
                            "Không sửa mã nguồn và không tự tạo dòng code mới.")
                prior = value
                raise AnalysisError("invalid_citation", "AI dẫn sai đoạn mã hoặc thiếu bằng chứng.")
            break
        except AnalysisError as exc:
            if exc.code not in {"invalid_response", "invalid_citation", "provider_schema_error"}:
                raise
            if not feedback:
                feedback = "Phản hồi trước không phải JSON hợp lệ. Hãy xuất lại đúng schema B4, chỉ trả JSON."
            last_error = exc
    else:
        raise last_error
    for finding in value["findings"]:
        finding["location"]["file"] = file_name
    value["source"] = source
    if commit:
        value["commit"] = commit
    value["language"] = detected_language
    return value
