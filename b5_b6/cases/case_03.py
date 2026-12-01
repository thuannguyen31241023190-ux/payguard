import hashlib
import hmac

SIGN_KEYS = ["amount", "extraData", "message", "orderId", "orderInfo", "orderType",
             "partnerCode", "payType", "requestId", "responseTime", "resultCode", "transId"]


def build_signature(payload, access_key, secret_key):
    raw = "accessKey=" + access_key + "&" + "&".join(f"{k}={payload[k]}" for k in SIGN_KEYS)
    return hmac.new(secret_key.encode(), raw.encode(), hashlib.sha256).hexdigest()


def handle_ipn(payload, orders, config):
    try:
        expected = build_signature(payload, config["access_key"], config["secret_key"])
    except KeyError:
        return 400, "missing field"
    if not hmac.compare_digest(expected, str(payload.get("signature", ""))):
        return 400, "invalid signature"
    order = orders.get(payload["orderId"])
    if order is None:
        return 404, "order not found"
    if payload["partnerCode"] != config["partner_code"]:
        return 400, "partner mismatch"
    if int(payload["amount"]) != order["amount"]:
        return 400, "amount mismatch"
    if int(payload["resultCode"]) in (0, 9000):
        order["status"] = "PAID"
        order["trans_id"] = payload["transId"]
    return 204, ""
