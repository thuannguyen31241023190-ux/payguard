"""Sample shop and internal IPN comparison for PayGuard."""

from __future__ import annotations

import inspect
import secrets
from pathlib import Path
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from app.db import create_order, create_run, get_order, get_run, init_db, mark_paid_if_pending
from app.ipn_demo import process_ipn_fixed, process_ipn_flawed, sign_demo_ipn
from app.analyzer import AnalysisError, analyze_code
from app.ai_limit import allow_request


app = FastAPI(title="PayGuard")
init_db()

SHOP_NAME = "Cửa hàng Mây"
PRODUCT_NAME = "Sổ tay mẫu"
PRODUCT_PRICE = 100_000
PARTNER_CODE = "PAYGUARD_DEMO"
PAGE_PATH = Path(__file__).with_name("demo_page.html")
SAMPLE_DIR = Path(__file__).resolve().parents[1] / "b5_b6" / "cases"
SAMPLE_NAMES = ("case_01", "case_02", "case_03")  # danh sach co dinh, khong nhan ten file tu nguoi dung

SCENARIOS = {
    "missing_signature": {
        "name": "IPN thiếu chữ ký",
        "change": "Không có trường signature trong IPN.",
        "signature": "Thiếu",
        "safe_result": "Từ chối IPN; đơn vẫn chờ thanh toán.",
        "check": "Chữ ký phải có và được xác minh trước khi cập nhật đơn.",
        "fixed_marker": "if not verify_demo_signature(ipn, secret):",
    },
    "invalid_signature": {
        "name": "Chữ ký sai định dạng",
        "change": "Trường signature có giá trị 'invalid'.",
        "signature": "invalid",
        "safe_result": "Từ chối IPN; đơn vẫn chờ thanh toán.",
        "check": "Chữ ký phải đúng định dạng và được xác minh.",
        "fixed_marker": "if not verify_demo_signature(ipn, secret):",
    },
    "wrong_signature_digest": {
        "name": "Chữ ký sai giá trị",
        "change": "Chữ ký có 64 ký tự hex nhưng một ký tự đã bị đổi.",
        "signature": "64 ký tự hex, sai giá trị",
        "safe_result": "Từ chối IPN; đơn vẫn chờ thanh toán.",
        "check": "Chữ ký phải khớp với giá trị tính lại bằng khóa mô phỏng.",
        "fixed_marker": "if not verify_demo_signature(ipn, secret):",
    },
    "amount_mismatch": {
        "name": "Số tiền IPN không khớp đơn",
        "change": "IPN được ký hợp lệ với amount = 125.000, còn đơn lưu amount = 100.000.",
        "signature": "Hợp lệ cho IPN 125.000 đ",
        "safe_result": "Từ chối IPN; đơn vẫn chờ thanh toán.",
        "check": "Đối chiếu số tiền IPN với số tiền của đơn đã lưu, dù chữ ký hợp lệ.",
        "fixed_marker": "if any(ipn[key] != order[key] for key in (*required_order_fields, \"amount\")):",
    },
    "order_id_mismatch": {
        "name": "Mã đơn IPN không khớp đơn lưu",
        "change": "IPN được ký hợp lệ nhưng orderId khác mã đơn đang được xử lý.",
        "signature": "Hợp lệ cho IPN có orderId khác",
        "safe_result": "Từ chối IPN; đơn vẫn chờ thanh toán.",
        "check": "Đối chiếu orderId IPN với mã đơn đã lưu, dù chữ ký hợp lệ.",
        "fixed_marker": "if any(ipn[key] != order[key] for key in (*required_order_fields, \"amount\")):",
    },
    "valid": {
        "name": "IPN hợp lệ",
        "change": "Chữ ký hợp lệ và dữ liệu IPN khớp với đơn đã lưu.",
        "signature": "Hợp lệ",
        "safe_result": "Chấp nhận IPN; đơn chuyển sang đã thanh toán.",
        "check": "Xác minh chữ ký, đối chiếu dữ liệu và kiểm tra trạng thái đơn.",
        "fixed_marker": "if not verify_demo_signature(ipn, secret):",
    },
}


class DemoRequest(BaseModel):
    scenario: Literal[
        "missing_signature",
        "invalid_signature",
        "wrong_signature_digest",
        "amount_mismatch",
        "order_id_mismatch",
        "valid",
    ]


class AnalyzeRequest(BaseModel):
    file_name: str = "ipn_handler.py"
    code: str
    language: str | None = None


@app.post("/api/analyze")
def analyze(request: AnalyzeRequest, http_request: Request):
    if not allow_request(http_request.client.host if http_request.client else "unknown"):
        raise HTTPException(status_code=429, detail={"code": "local_rate_limited", "message": "Bạn đã gửi quá nhiều lượt phân tích. Hãy thử lại sau khoảng một phút."})
    try:
        return analyze_code(request.file_name, request.code, language=request.language)
    except AnalysisError as exc:
        status = 400 if exc.code in {"invalid_input", "file_content_mismatch"} else 503 if exc.code in {"not_configured", "rate_limited", "service_error"} else 502
        raise HTTPException(status_code=status, detail={"code": exc.code, "message": str(exc)}) from exc


def _run_result(run_id: str) -> dict:
    run = get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy lần thử")

    results = {}
    for variant in ("flawed", "fixed"):
        order = get_order(run[f"{variant}_order_id"])
        if order is None:
            raise HTTPException(status_code=500, detail="Thiếu đơn hàng của lần thử")
        results[variant] = {
            "order_id": order["order_id"],
            "sent_order_id": (
                f"OTHER-{order['order_id']}"
                if run["scenario"] == "order_id_mismatch"
                else order["order_id"]
            ),
            "before": "PENDING",
            "after": order["status"],
            "accepted": bool(run[f"{variant}_accepted"]),
            "reason": run[f"{variant}_reason"],
        }

    return {
        "run_id": run_id,
        "scenario": run["scenario"],
        "shop": SHOP_NAME,
        "product": PRODUCT_NAME,
        "stored_amount": PRODUCT_PRICE,
        "sent_amount": run["sent_amount"],
        "created_at": run["created_at"],
        "results": results,
        "test_case": {
            key: value
            for key, value in SCENARIOS[run["scenario"]].items()
            if key != "fixed_marker"
        },
    }


def _source(function, marker: str) -> dict:
    lines, first_line = inspect.getsourcelines(function)
    focus = next(
        (first_line + index for index, line in enumerate(lines) if marker in line),
        None,
    )
    if focus is None:
        raise RuntimeError(f"Missing demonstration source marker in {function.__name__}")
    return {
        "path": "app/ipn_demo.py",
        "first_line": first_line,
        "lines": [line.rstrip("\n") for line in lines],
        "focus_line": focus,
    }


@app.post("/api/demo/run")
def run_demo(request: DemoRequest):
    """Run one synthetic payload against separate flawed and fixed orders."""

    run_id = uuid4().hex
    sent_amount = PRODUCT_PRICE + 25_000 if request.scenario == "amount_mismatch" else PRODUCT_PRICE
    demo_secret = secrets.token_bytes(32)
    decisions = {}
    order_ids = {}

    for variant in ("flawed", "fixed"):
        order_id = f"ORDER-{uuid4().hex[:12].upper()}"
        request_id = f"REQ-{uuid4().hex[:12].upper()}"
        create_order(
            order_id=order_id,
            run_id=run_id,
            variant=variant,
            request_id=request_id,
            partner_code=PARTNER_CODE,
            amount=PRODUCT_PRICE,
        )
        order = get_order(order_id)
        if order is None:
            raise HTTPException(status_code=500, detail="Không tạo được đơn hàng mẫu")

        order_for_handler = {
            "partnerCode": order["partner_code"],
            "requestId": order["request_id"],
            "orderId": order["order_id"],
            "amount": order["amount"],
            "status": order["status"],
        }
        ipn = {
            "partnerCode": order["partner_code"],
            "requestId": order["request_id"],
            "orderId": order["order_id"],
            "amount": sent_amount,
            "resultCode": 0,
        }
        if request.scenario == "order_id_mismatch":
            ipn["orderId"] = f"OTHER-{order_id}"
        if request.scenario == "missing_signature":
            pass  # The synthetic IPN deliberately has no signature field.
        elif request.scenario == "invalid_signature":
            ipn["signature"] = "invalid"
        elif request.scenario == "wrong_signature_digest":
            valid_signature = sign_demo_ipn(ipn, demo_secret)
            replacement = "0" if valid_signature[0] != "0" else "1"
            ipn["signature"] = replacement + valid_signature[1:]
        else:
            ipn["signature"] = sign_demo_ipn(ipn, demo_secret)

        decision = (
            process_ipn_flawed(order_for_handler, ipn)
            if variant == "flawed"
            else process_ipn_fixed(order_for_handler, ipn, demo_secret)
        )
        if decision["accepted"]:
            mark_paid_if_pending(order_id)
        decisions[variant] = decision
        order_ids[variant] = order_id

    create_run(
        run_id=run_id,
        scenario=request.scenario,
        sent_amount=sent_amount,
        flawed_order_id=order_ids["flawed"],
        fixed_order_id=order_ids["fixed"],
        flawed_accepted=decisions["flawed"]["accepted"],
        fixed_accepted=decisions["fixed"]["accepted"],
        flawed_reason=decisions["flawed"]["reason"],
        fixed_reason=decisions["fixed"]["reason"],
    )
    return _run_result(run_id)


@app.get("/api/demo/runs/{run_id}")
def read_demo_run(run_id: str):
    return _run_result(run_id)


@app.get("/api/orders/{order_id}")
def read_order(order_id: str):
    order = get_order(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy đơn hàng")
    return {
        "order_id": order["order_id"],
        "amount": order["amount"],
        "status": order["status"],
        "created_at": order["created_at"],
        "paid_at": order["paid_at"],
    }


@app.get("/api/demo/source/{scenario}")
def read_demo_source(scenario: str):
    case = SCENARIOS.get(scenario)
    if case is None:
        raise HTTPException(status_code=404, detail="Không có tình huống này")
    return {
        "flawed": _source(process_ipn_flawed, 'if type(ipn.get("resultCode")) is int'),
        "fixed": _source(process_ipn_fixed, case["fixed_marker"]),
    }


@app.get("/api/samples/{name}")
def read_sample(name: str):
    if name not in SAMPLE_NAMES:
        raise HTTPException(status_code=404, detail="Không có mã mẫu này")
    return {"file_name": f"{name}.py", "code": (SAMPLE_DIR / f"{name}.py").read_text(encoding="utf-8")}


@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE_PATH.read_text(encoding="utf-8")

@app.get("/health")
def health():
    return {"status": "ok"}
