"""Sample shop and internal IPN comparison for PayGuard."""

from __future__ import annotations

import secrets
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from app.db import create_order, create_run, get_order, get_run, init_db, mark_paid_if_pending
from app.ipn_demo import process_ipn_fixed, process_ipn_flawed, sign_demo_ipn


app = FastAPI(title="PayGuard")
init_db()

SHOP_NAME = "Cửa hàng Mây"
PRODUCT_NAME = "Sổ tay mẫu"
PRODUCT_PRICE = 100_000
PARTNER_CODE = "PAYGUARD_DEMO"


class DemoRequest(BaseModel):
    scenario: Literal[
        "missing_signature",
        "invalid_signature",
        "wrong_signature_digest",
        "amount_mismatch",
        "valid",
    ]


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


@app.get("/", response_class=HTMLResponse)
def home():
    return """<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>PayGuard · Cửa hàng mẫu</title>
  <style>
    :root { font-family: system-ui, sans-serif; color: #192434; background: #f5f7fa; }
    body { margin: 0; }
    main { max-width: 900px; margin: 0 auto; padding: 28px 18px 64px; }
    h1 { margin: 0 0 8px; }
    h2 { font-size: 1.2rem; margin: 0 0 14px; }
    p { line-height: 1.55; }
    .intro { color: #526174; margin-top: 0; }
    .panel, .card { background: white; border: 1px solid #dbe2ea; border-radius: 12px; padding: 22px; }
    .panel { margin: 22px 0; }
    label { display: block; font-weight: 650; margin: 18px 0 8px; }
    select, button { font: inherit; padding: 10px 12px; border-radius: 8px; }
    select { width: 100%; border: 1px solid #aab8c7; background: white; }
    button { margin-top: 16px; color: white; background: #183c70; border: 0; cursor: pointer; }
    button:disabled { opacity: .6; cursor: wait; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 14px; }
    .card dl { display: grid; grid-template-columns: 120px 1fr; gap: 8px; margin-bottom: 0; }
    .card dt { color: #526174; }
    .card dd { margin: 0; font-weight: 650; overflow-wrap: anywhere; }
    .paid { color: #176445; }
    .pending { color: #8a4b0a; }
    .note { color: #526174; font-size: .92rem; }
    #message { min-height: 1.5em; }
  </style>
</head>
<body>
<main>
  <h1>PayGuard</h1>
  <p class="intro">Cửa hàng mẫu và phép thử IPN nội bộ. Không có thanh toán thật.</p>
  <section class="panel">
    <h2>Cửa hàng Mây</h2>
    <p><strong>Sổ tay mẫu · 100.000 đ</strong></p>
    <p>Máy chủ tạo hai đơn độc lập: một đơn dùng bản xử lý lỗi cố ý, một đơn dùng bản đã sửa. Cả hai nhận cùng loại tình huống IPN mô phỏng.</p>
    <label for="scenario">Tình huống</label>
    <select id="scenario">
      <option value="missing_signature">IPN thiếu chữ ký</option>
      <option value="invalid_signature">IPN có chữ ký sai định dạng</option>
      <option value="wrong_signature_digest">IPN có chữ ký sai giá trị</option>
      <option value="amount_mismatch">Chữ ký hợp lệ, số tiền không khớp</option>
      <option value="valid">IPN hợp lệ</option>
    </select>
    <button id="run" type="button">Tạo đơn và chạy thử</button>
    <p id="message" role="status"></p>
  </section>
  <section id="report" hidden>
    <h2>Trạng thái đơn trước và sau IPN</h2>
    <p id="summary"></p>
    <div class="grid">
      <div class="card">
        <h2>Bản xử lý lỗi cố ý</h2>
        <dl><dt>Mã đơn</dt><dd id="flawed-id"></dd><dt>Trước IPN</dt><dd id="flawed-before"></dd><dt>Sau IPN</dt><dd id="flawed-after"></dd><dt>Kết quả</dt><dd id="flawed-reason"></dd></dl>
      </div>
      <div class="card">
        <h2>Bản đã sửa</h2>
        <dl><dt>Mã đơn</dt><dd id="fixed-id"></dd><dt>Trước IPN</dt><dd id="fixed-before"></dd><dt>Sau IPN</dt><dd id="fixed-after"></dd><dt>Kết quả</dt><dd id="fixed-reason"></dd></dl>
      </div>
    </div>
    <p class="note">Tải lại trang để kiểm tra: mã đơn và trạng thái sau IPN được đọc lại từ cơ sở dữ liệu trên máy chủ. Chữ ký ở đây dùng định dạng và khóa riêng của bản mô phỏng, không phải chữ ký MoMo.</p>
  </section>
</main>
<script>
  const labels = {PENDING: 'Chờ thanh toán', PAID: 'Đã thanh toán'};
  const reasons = {accepted: 'Đã chấp nhận', invalid_signature: 'Từ chối: chữ ký sai', order_data_mismatch: 'Từ chối: dữ liệu đơn không khớp', payment_not_successful: 'Từ chối: giao dịch chưa thành công', result_code_not_modeled: 'Chưa mô phỏng mã kết quả này', order_not_pending: 'Từ chối: đơn không còn chờ', invalid_order: 'Từ chối: đơn không hợp lệ'};
  const scenarioLabels = {
    missing_signature: 'Thiếu chữ ký',
    invalid_signature: 'Chữ ký sai định dạng',
    wrong_signature_digest: 'Chữ ký sai giá trị',
    amount_mismatch: 'Số tiền không khớp',
    valid: 'IPN hợp lệ'
  };
  const message = document.getElementById('message');
  const button = document.getElementById('run');

  function show(data) {
    document.getElementById('report').hidden = false;
    document.getElementById('summary').textContent = `${scenarioLabels[data.scenario]} · Số tiền trong đơn: ${data.stored_amount.toLocaleString('vi-VN')} đ · Số tiền IPN: ${data.sent_amount.toLocaleString('vi-VN')} đ`;
    for (const variant of ['flawed', 'fixed']) {
      const result = data.results[variant];
      document.getElementById(`${variant}-id`).textContent = result.order_id;
      document.getElementById(`${variant}-before`).textContent = labels[result.before];
      const after = document.getElementById(`${variant}-after`);
      after.textContent = labels[result.after];
      after.className = result.after === 'PAID' ? 'paid' : 'pending';
      document.getElementById(`${variant}-reason`).textContent = reasons[result.reason];
    }
  }

  button.addEventListener('click', async () => {
    button.disabled = true;
    message.textContent = 'Đang tạo đơn và xử lý IPN mô phỏng…';
    try {
      const response = await fetch('/api/demo/run', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({scenario: document.getElementById('scenario').value})
      });
      if (!response.ok) throw new Error(`Máy chủ trả lỗi ${response.status}`);
      const data = await response.json();
      localStorage.setItem('payguard-last-run', data.run_id);
      show(data);
      message.textContent = 'Đã đọc trạng thái sau IPN từ máy chủ.';
    } catch (error) {
      message.textContent = `Không chạy được: ${error.message}`;
    } finally {
      button.disabled = false;
    }
  });

  const lastRun = localStorage.getItem('payguard-last-run');
  if (lastRun) {
    fetch(`/api/demo/runs/${encodeURIComponent(lastRun)}`)
      .then(response => { if (!response.ok) throw new Error('Không tìm thấy lần thử trước'); return response.json(); })
      .then(data => { show(data); message.textContent = 'Đã tải lại trạng thái đơn từ máy chủ.'; })
      .catch(() => { localStorage.removeItem('payguard-last-run'); });
  }
</script>
</body>
</html>"""


@app.get("/health")
def health():
    return {"status": "ok"}
