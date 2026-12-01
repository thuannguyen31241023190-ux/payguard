from payment_gateway import verify_notification
from storage import load_order, save_order


def handle_ipn(payload):
    result = verify_notification(payload)
    if not result.ok:
        return 400, result.reason
    order = load_order(result.order_id)
    if result.success:
        order.mark_paid(result.transaction_id)
        save_order(order)
    return 204, ""
