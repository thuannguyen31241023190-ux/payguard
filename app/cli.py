"""Review explicitly selected source files in the caller's project as text."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from app.analyzer import AnalysisError, MAX_CODE_CHARS, analyze_code
from app.languages import EXTENSIONS


def markdown_summary(reports: list[dict]) -> str:
    lines = ["# Kết quả rà mã PayGuard", "", "Chỉ phân tích tĩnh; nhận định cần được người đọc kiểm tra lại.", ""]
    for report in reports:
        lines.extend([f"## {report['project_file']}", ""])
        if report.get("error"):
            lines.extend([f"Không có báo cáo: {report['error']}. Cần chạy lại file này.", ""])
            continue
        findings = report["findings"]
        if not findings:
            lines.extend(["Không có phát hiện trong lượt phân tích này; không thể suy ra mã an toàn tuyệt đối.", ""])
            continue
        for finding in findings:
            location = finding.get("location", {})
            line = location.get("start_line")
            lines.append(f"### {finding.get('rule', 'Chưa phân loại')} · dòng {line if line is not None else '?'}")
            for label, key in (("Nhận định", "claim"), ("Trích đoạn", "evidence_excerpt"), ("Lý do", "evidence_reason"), ("Mức tin cậy", "confidence"), ("Gợi ý", "suggested_fix")):
                value = finding.get(key)
                if value:
                    lines.append(f"- {label}: {str(value).replace(chr(10), ' ')}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def scan_file(root: Path, file_name: str, *, language: str | None = None, review=analyze_code) -> dict:
    project = root.resolve(strict=True)
    target = (project / file_name).resolve(strict=True)
    try:
        relative = target.relative_to(project)
    except ValueError as exc:
        raise ValueError("file_outside_project") from exc
    if not target.is_file():
        raise ValueError("expected_source_file")
    if target.suffix.lower() not in EXTENSIONS and not language:
        raise ValueError("unsupported_source_type_use_language")
    if target.stat().st_size > MAX_CODE_CHARS * 4:
        raise ValueError("file_too_large")
    try:
        code = target.read_text(encoding="utf-8")
    except UnicodeError as exc:
        raise ValueError("expected_utf8") from exc
    if "\x00" in code:
        raise ValueError("expected_text_file")
    result = review(target.name, code, language=language)
    for finding in result["findings"]:
        finding["location"]["file"] = relative.as_posix()
    result["source"] = "cli"
    result["project_file"] = relative.as_posix()
    return result


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Rà tĩnh mã IPN trong dự án của bạn; file chỉ được đọc như văn bản.")
    parser.add_argument("scan", choices=["scan"])
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Thư mục gốc dự án (mặc định: thư mục hiện tại)")
    parser.add_argument("--file", action="append", required=True, dest="files", help="File mã nguồn tương đối với --root; lặp lại để quét nhiều file")
    parser.add_argument("--language", help="Tên ngôn ngữ khi phần mở rộng không nhận diện được; áp dụng cho các file đã chọn")
    parser.add_argument("--output", type=Path, help="Tùy chọn: ghi báo cáo JSON đầy đủ vào file này; có thể chứa trích đoạn mã")
    parser.add_argument("--summary", type=Path, help="Ghi tóm tắt Markdown cho GitHub Job Summary; có thể chứa trích đoạn mã")
    parser.add_argument("--fail-on-findings", action="store_true", help="Trả mã 1 nếu AI đưa ra phát hiện; vẫn cần người rà lại")
    args = parser.parse_args(argv)
    reports = []
    errors = []
    for file_name in args.files:
        try:
            report = scan_file(args.root, file_name, language=args.language)
        except (OSError, ValueError, AnalysisError) as exc:
            code = exc.code if isinstance(exc, AnalysisError) else str(exc) if isinstance(exc, ValueError) else "file_error"
            print(f"PayGuard: {file_name}: {code}", file=sys.stderr)
            errors.append(code)
            reports.append({"project_file": file_name, "findings": [], "error": code})
            continue
        reports.append(report)
        print(f"PayGuard: {report['project_file']}: {len(report['findings'])} phát hiện; chỉ phân tích tĩnh, chưa chạy thử.")
        for finding in report["findings"]:
            line = finding["location"]["start_line"]
            print(f"  {finding['rule']} · dòng {line if line is not None else '?'} · {finding['confidence']}")
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(reports, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.summary:
        args.summary.parent.mkdir(parents=True, exist_ok=True)
        args.summary.write_text(markdown_summary(reports), encoding="utf-8")
    if errors:
        return 2
    return 1 if args.fail_on_findings and any(item["findings"] for item in reports) else 0


if __name__ == "__main__":
    raise SystemExit(main())
