"""Run a harmless sample through the configured Groq account."""

import json
from pathlib import Path

from dotenv import load_dotenv

from app.analyzer import AnalysisError, analyze_code

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

CASES = {"can_xem_xet": '''def handle(ipn, order):
    if ipn.get("resultCode") == 0:
        order["status"] = "PAID"
''', "thieu_ngu_canh": '''def handle(ipn, order):
    if ready_to_confirm(ipn, order):
        order["status"] = "PAID"
'''}

for name, code in CASES.items():
    try:
        result = analyze_code("ipn_handler.py", code)
        print(json.dumps({"case": name, "result": result}, ensure_ascii=False, indent=2))
    except AnalysisError as exc:
        print(json.dumps({"case": name, "error": exc.code, "message": str(exc)}, ensure_ascii=False))
