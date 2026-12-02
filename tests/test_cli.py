"""The project integration reads selected files, never imports them."""
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from app.cli import main, markdown_summary, scan_file


class ProjectScanTests(unittest.TestCase):
    def test_cli_keeps_a_summary_when_one_file_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            summary = Path(folder) / "summary.md"
            def review(_root, name, **_kwargs):
                if name == "first.py":
                    raise ValueError("invalid_citation")
                return {"project_file": name, "findings": []}
            with patch("app.cli.scan_file", side_effect=review):
                code = main(["scan", "--root", folder, "--file", "first.py", "--file", "second.py", "--summary", str(summary)])
            self.assertEqual(code, 2)
            content = summary.read_text(encoding="utf-8")
            self.assertIn("first.py", content)
            self.assertIn("invalid_citation", content)
            self.assertIn("second.py", content)

    def test_markdown_summary_contains_review_evidence(self):
        report = {"project_file": "src/ipn.py", "findings": [{"rule": "R2_SIGNATURE", "location": {"start_line": 18}, "claim": "Thiếu xác minh chữ ký", "evidence_excerpt": "order.status = 'PAID'", "evidence_reason": "Cập nhật trước xác minh", "confidence": "high", "suggested_fix": "Xác minh trước khi cập nhật"}]}
        summary = markdown_summary([report])
        for expected in ("src/ipn.py", "dòng 18", "Thiếu xác minh chữ ký", "order.status = 'PAID'", "high"):
            self.assertIn(expected, summary)

    def test_reads_a_project_file_as_text_and_reports_project_path(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            target = root / "src" / "ipn.py"
            target.parent.mkdir()
            target.write_text("raise RuntimeError('must not execute')\n", encoding="utf-8")
            calls = []

            def review(name, code, *, language=None):
                calls.append((name, code, language))
                return {"findings": [{"location": {"start_line": 1, "end_line": 1, "file": name}}]}

            result = scan_file(root, "src/ipn.py", review=review)
            self.assertEqual(calls, [("ipn.py", "raise RuntimeError('must not execute')\n", None)])
            self.assertEqual(result["findings"][0]["location"]["file"], "src/ipn.py")

    def test_rejects_path_outside_project(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "project"
            root.mkdir()
            outside = Path(folder) / "outside.py"
            outside.write_text("pass\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "file_outside_project"):
                scan_file(root, "../outside.py", review=lambda *_: {})

    def test_reads_non_python_source_and_rejects_binary(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "handler.cs").write_text("order.Status = \"PAID\";\n", encoding="utf-8")
            seen = []

            def review(name, code, *, language=None):
                seen.append((name, code, language))
                return {"findings": []}

            scan_file(root, "handler.cs", language="C#", review=review)
            self.assertEqual(seen[0][0], "handler.cs")
            self.assertEqual(seen[0][2], "C#")
            (root / "binary.bin").write_bytes(b"a\x00b")
            with self.assertRaisesRegex(ValueError, "expected_text_file"):
                scan_file(root, "binary.bin", language="Other", review=review)


if __name__ == "__main__":
    unittest.main()
