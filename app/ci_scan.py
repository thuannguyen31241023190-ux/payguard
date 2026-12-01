"""Trusted, fixture-only CI smoke check of the shared static review path."""
from __future__ import annotations

import os
from pathlib import Path

from app.analyzer import AnalysisError, analyze_code

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "b5_b6" / "cases" / "case_03.py"


def main() -> int:
    # Read the team's fixture as text. Never import or execute the inspected file.
    code = FIXTURE.read_text(encoding="utf-8")
    try:
        result = analyze_code(FIXTURE.name, code, source="ci", commit=os.getenv("GITHUB_SHA"))
    except AnalysisError as exc:
        message = f"CI static review: {exc.code}. No finding was published.\n"
        status = 1
    else:
        message = f"CI static review: completed; {len(result['findings'])} finding(s). The inspected code was not executed.\n"
        status = 0
    print(message, end="")
    summary = os.getenv("GITHUB_STEP_SUMMARY")
    if summary:
        with Path(summary).open("a", encoding="utf-8") as handle:
            handle.write("## PayGuard static review\n\n" + message)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
