import copy, importlib.util, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
CFG = {"partner_code": "PAYGUARD_DEMO", "access_key": "DEMO_ACCESS_KEY", "secret_key": "DEMO_SECRET_KEY_KHONG_DUNG_THAT"}
def load(n):
    spec = importlib.util.spec_from_file_location(n, HERE / "cases" / f"{n}.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
signer = load("case_03")
BASE = {"partnerCode": "PAYGUARD_DEMO", "orderId": "MAY-0001", "requestId": "REQ-MAY-0001", "amount": 100000,
        "orderInfo": "Tra sua", "orderType": "momo_wallet", "transId": 1000000001, "resultCode": 0,
        "message": "Successful.", "payType": "qr", "responseTime": 1795800000000, "extraData": ""}
def signed(**kw):
    p = dict(BASE, **kw); p["signature"] = signer.build_signature(p, CFG["access_key"], CFG["secret_key"]); return p
S = {
 "hop_le_rc0": signed(),
 "hop_le_rc9000": signed(resultCode=9000),
 "thieu_chu_ky": {k: v for k, v in signed().items() if k != "signature"},
 "chu_ky_rong": dict(signed(), signature=""),
 "chu_ky_sai": dict(signed(), signature="0" * 64),
 "sai_so_tien": signed(amount=1000),
 "sai_partner": signed(partnerCode="OTHER_PARTNER"),
 "that_bai_1006": signed(resultCode=1006),
}
SAFE = {"hop_le_rc0", "hop_le_rc9000"}
for n in ["case_01", "case_02", "case_03", "case_05", "case_06"]:
    m = load(n); wrong = []
    for s, p in S.items():
        orders = {"MAY-0001": {"amount": 100000, "status": "PENDING"}}
        m.handle_ipn(copy.deepcopy(p), orders, CFG)
        paid = orders["MAY-0001"]["status"] == "PAID"
        if paid != (s in SAFE): wrong.append(s + ("→PAID" if paid else "→PENDING"))
    print(f"{n}: {'AN TOÀN – xử lý đúng mọi kịch bản' if not wrong else 'SAI ở: ' + ', '.join(wrong)}")
