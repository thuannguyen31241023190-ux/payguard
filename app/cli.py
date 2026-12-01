"""Review explicitly selected Python files in the caller's project as text."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from app.analyzer import AnalysisError, MAX_CODE_CHARS, analyze_code


def scan_file(root: Path, file_name: str, *, review=analyze_code) -> dict:
    project = root.resolve(strict=True)
    target = (project / file_name).resolve(strict=True)
    try:
        relative = target.relative_to(project)
    except ValueError as exc:
        raise ValueError("file_outside_project") from exc
    if not target.is_file() or target.suffix.lower() != ".py":
        raise ValueError("expected_python_file")
    if target.stat().st_size > MAX_CODE_CHARS * 4:
        raise ValueError("file_too_large")
    try:
        code = target.read_text(encoding="utf-8")
    except UnicodeError as exc:
        raise ValueError("expected_utf8") from exc
    result = review(target.name, code)
    for finding in result["findings"]:
        finding["location"]["file"] = relative.as_posix()
    result["source"] = "cli"
    result["project_file"] = relative.as_posix()
    return result


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Rà tĩnh mã IPN Python trong dự án của bạn; file chỉ được đọc như văn bản.")
    parser.add_argument("scan", choices=["scan"])
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Thư mục gốc dự án (mặc định: thư mục hiện tại)")
    parser.add_argument("--file", action="append", required=True, dest="files", help="File Python tương đối với --root; lặp lại để quét nhiều file")
    parser.add_argument("--output", type=Path, help="Tùy chọn: ghi báo cáo JSON đầy đủ vào file này; có thể chứa trích đoạn mã")
    parser.add_argument("--fail-on-findings", action="store_true", help="Trả mã 1 nếu AI đưa ra phát hiện; vẫn cần người rà lại")
    args = parser.parse_args(argv)
    reports = []
    for file_name in args.files:
        try:
            report = scan_file(args.root, file_name)
        except (OSError, ValueError, AnalysisError) as exc:
            code = exc.code if isinstance(exc, AnalysisError) else str(exc) if isinstance(exc, ValueError) else "file_error"
            print(f"PayGuard: {file_name}: {code}", file=sys.stderr)
            return 2
        reports.append(report)
        print(f"PayGuard: {report['project_file']}: {len(report['findings'])} phát hiện; chỉ phân tích tĩnh, chưa chạy thử.")
        for finding in report["findings"]:
            line = finding["location"]["start_line"]
            print(f"  {finding['rule']} · dòng {line if line is not None else '?'} · {finding['confidence']}")
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(reports, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 1 if args.fail_on_findings and any(item["findings"] for item in reports) else 0


if __name__ == "__main__":
    raise SystemExit(main())
