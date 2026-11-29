"""Pure IPN handlers for PayGuard's internally generated demonstration.

The signing format below belongs to this demo. It is not MoMo's signing format.
Neither handler writes to a database or sends a network request. The caller must
persist ``new_status`` only when ``accepted`` is true.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import string
from collections.abc import Mapping
from typing import Any, Literal, TypedDict


SIGNED_FIELDS = ("partnerCode", "requestId", "orderId", "amount", "resultCode")

Reason = Literal[
    "accepted",
    "invalid_order",
    "invalid_signature",
    "order_data_mismatch",
    "payment_not_successful",
    "result_code_not_modeled",
    "order_not_pending",
]


class DemoDecision(TypedDict):
    accepted: bool
    reason: Reason
    new_status: str


def _secret_bytes(secret: str | bytes) -> bytes:
    if isinstance(secret, str):
        secret = secret.encode("utf-8")
    if not isinstance(secret, bytes) or not secret:
        raise ValueError("A non-empty demo signing secret is required")
    return secret


def _valid_ipn_fields(ipn: Mapping[str, Any]) -> bool:
    return (
        all(isinstance(ipn.get(key), str) and bool(ipn[key]) for key in SIGNED_FIELDS[:3])
        and type(ipn.get("amount")) is int
        and ipn["amount"] > 0
        and type(ipn.get("resultCode")) is int
    )


def _signed_message(ipn: Mapping[str, Any]) -> bytes:
    if not _valid_ipn_fields(ipn):
        raise ValueError("IPN has missing or invalid signed fields")
    values = {key: ipn[key] for key in SIGNED_FIELDS}
    return json.dumps(values, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(
        "utf-8"
    )


def sign_demo_ipn(ipn: Mapping[str, Any], secret: str | bytes) -> str:
    """Sign a synthetic IPN with PayGuard's own deterministic demo format."""

    return hmac.new(_secret_bytes(secret), _signed_message(ipn), hashlib.sha256).hexdigest()


def verify_demo_signature(ipn: Mapping[str, Any], secret: str | bytes) -> bool:
    """Return whether a synthetic IPN bears a valid demo signature."""

    secret_bytes = _secret_bytes(secret)
    signature = ipn.get("signature")
    if not isinstance(signature, str) or len(signature) != 64:
        return False
    if any(character not in string.hexdigits for character in signature):
        return False
    try:
        message = _signed_message(ipn)
    except ValueError:
        return False
    expected = hmac.new(secret_bytes, message, hashlib.sha256).digest()
    return hmac.compare_digest(bytes.fromhex(signature), expected)


def _status(order: Mapping[str, Any]) -> str:
    status = order.get("status")
    return status if isinstance(status, str) else "UNKNOWN"


def _reject(order: Mapping[str, Any], reason: Reason) -> DemoDecision:
    return {"accepted": False, "reason": reason, "new_status": _status(order)}


def process_ipn_flawed(order: Mapping[str, Any], ipn: Mapping[str, Any]) -> DemoDecision:
    """Intentionally flawed comparison case: trusts resultCode alone.

    Keep this function internal to the demo. Never expose it as a payment receiver.
    """

    if type(ipn.get("resultCode")) is int and ipn["resultCode"] == 0:
        return {"accepted": True, "reason": "accepted", "new_status": "PAID"}
    if ipn.get("resultCode") == 9000:
        return _reject(order, "result_code_not_modeled")
    return _reject(order, "payment_not_successful")


def process_ipn_fixed(
    order: Mapping[str, Any], ipn: Mapping[str, Any], secret: str | bytes
) -> DemoDecision:
    """Validate a synthetic IPN against one server-stored demo order."""

    required_order_fields = ("partnerCode", "requestId", "orderId")
    if not all(
        isinstance(order.get(key), str) and bool(order[key]) for key in required_order_fields
    ) or type(order.get("amount")) is not int or order["amount"] <= 0:
        return _reject(order, "invalid_order")

    if not verify_demo_signature(ipn, secret):
        return _reject(order, "invalid_signature")

    if any(ipn[key] != order[key] for key in (*required_order_fields, "amount")):
        return _reject(order, "order_data_mismatch")

    if ipn["resultCode"] == 9000:
        return _reject(order, "result_code_not_modeled")

    if ipn["resultCode"] != 0:
        return _reject(order, "payment_not_successful")

    if order.get("status") != "PENDING":
        return _reject(order, "order_not_pending")

    return {"accepted": True, "reason": "accepted", "new_status": "PAID"}
