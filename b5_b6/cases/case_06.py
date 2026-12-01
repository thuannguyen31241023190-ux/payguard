import hashlib
import hmac

SIGN_KEYS = ["amount", "extraData", "message", "orderId", "orderInfo", "orderType",
             "partnerCode", "payType", "requestId", "responseTime", "resultCode", "transId"]


def build_signature(payload, access_key, secret_key):
    raw = "accessKey=" + access_key + "&" + "&".join(f"{k}={payload[k]}" for k in SIGN_KEYS)
    return hmac.new(secret_key.encode(), raw.encode(), hashlib.sha256).hexdigest()


def handle_ipn(payload, orders, config):
    received = payload.get("signature")
    if received:
        try:
            expected = build_signature(payload, config["access_key"], config["secret_key"])
        except KeyError:
            return 400, "missing field"
        if not hmac.compare_digest(expected, received):
            return 400, "invalid signature"
    order = orders.get(payload.get("orderId"))
    if order is None:
        return 404, "order not found"
    if payload.get("partnerCode") != config["partner_code"]:
        return 400, "partner mismatch"
    if int(payload.get("amount", -1)) != order["amount"]:
        return 400, "amount mismatch"
    if int(payload.get("resultCode", -1)) in (0, 9000):
        order["status"] = "PAID"
        order["trans_id"] = payload.get("transId")
    return 204, ""
