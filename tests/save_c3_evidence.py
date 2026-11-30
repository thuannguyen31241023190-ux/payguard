"""Save reproducible C3 results from the internal shop API and SQLite orders."""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from fastapi.testclient import TestClient


SCENARIOS = ("missing_signature", "invalid_signature", "wrong_signature_digest")
OUTPUT = Path(__file__).resolve().parents[1] / "evidence" / "c3-results.json"


def main() -> None:
    with tempfile.TemporaryDirectory() as directory:
        previous_db_path = os.environ.get("PAYGUARD_DB_PATH")
        os.environ["PAYGUARD_DB_PATH"] = str(Path(directory) / "c3.sqlite3")
        try:
            from app.main import app

            results = []
            with TestClient(app) as client:
                for scenario in SCENARIOS:
                    response = client.post("/api/demo/run", json={"scenario": scenario})
                    response.raise_for_status()
                    run = response.json()

                    stored = client.get(f"/api/demo/runs/{run['run_id']}")
                    stored.raise_for_status()
                    stored_run = stored.json()

                    observed = {}
                    for variant in ("flawed", "fixed"):
                        reported = stored_run["results"][variant]
                        order_response = client.get(f"/api/orders/{reported['order_id']}")
                        order_response.raise_for_status()
                        observed[variant] = {
                            "before": reported["before"],
                            "after": order_response.json()["status"],
                            "accepted": reported["accepted"],
                            "reason": reported["reason"],
                        }

                    passed = (
                        run == stored_run
                        and observed["flawed"]["before"] == "PENDING"
                        and observed["fixed"]["before"] == "PENDING"
                        and observed["flawed"]["after"] == "PAID"
                        and observed["flawed"]["accepted"]
                        and observed["fixed"]["after"] == "PENDING"
                        and not observed["fixed"]["accepted"]
                        and observed["fixed"]["reason"] == "invalid_signature"
                    )
                    results.append(
                        {
                            "scenario": scenario,
                            "run_id": run["run_id"],
                            "stored_run_reloaded": run == stored_run,
                            "observed": observed,
                            "passed": passed,
                        }
                    )

            evidence = {
                "task": "C3",
                "executed_at_utc": datetime.now(timezone.utc).isoformat(),
                "environment": "FastAPI TestClient with temporary local SQLite database",
                "scope": "PayGuard internal simulated IPN; no external URL or real MoMo payment",
                "results": results,
                "all_passed": all(item["passed"] for item in results),
            }
            OUTPUT.parent.mkdir(parents=True, exist_ok=True)
            OUTPUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            if not evidence["all_passed"]:
                raise SystemExit("C3 evidence includes a failed scenario")
            print(f"Saved {len(results)} passing C3 scenarios to {OUTPUT}")
        finally:
            if previous_db_path is None:
                os.environ.pop("PAYGUARD_DB_PATH", None)
            else:
                os.environ["PAYGUARD_DB_PATH"] = previous_db_path


if __name__ == "__main__":
    main()
