"""Behavior checks for the internal flawed/fixed IPN comparison."""

import unittest

from app.ipn_demo import process_ipn_fixed, process_ipn_flawed, sign_demo_ipn


SECRET = "payguard-test-secret"


class DemoIPNTests(unittest.TestCase):
    def setUp(self):
        self.order = {
            "partnerCode": "DEMO_SHOP",
            "requestId": "REQ-1",
            "orderId": "ORDER-1",
            "amount": 1000,
            "status": "PENDING",
        }
        self.ipn = {
            key: self.order[key]
            for key in ("partnerCode", "requestId", "orderId", "amount")
        }
        self.ipn["resultCode"] = 0
        self.ipn["signature"] = sign_demo_ipn(self.ipn, SECRET)

    def test_valid_ipn_is_accepted_by_both_handlers(self):
        self.assertTrue(process_ipn_flawed(self.order, self.ipn)["accepted"])
        self.assertEqual(
            process_ipn_fixed(self.order, self.ipn, SECRET),
            {"accepted": True, "reason": "accepted", "new_status": "PAID"},
        )

    def test_bad_or_missing_signature_only_fools_flawed_handler(self):
        for signature in ("0" * 64, None):
            with self.subTest(signature=signature):
                ipn = dict(self.ipn)
                ipn["signature"] = signature
                self.assertEqual(process_ipn_flawed(self.order, ipn)["new_status"], "PAID")
                fixed = process_ipn_fixed(self.order, ipn, SECRET)
                self.assertEqual(fixed["reason"], "invalid_signature")
                self.assertEqual(fixed["new_status"], "PENDING")

    def test_absent_signature_only_fools_flawed_handler(self):
        ipn = dict(self.ipn)
        ipn.pop("signature")

        self.assertEqual(process_ipn_flawed(self.order, ipn)["new_status"], "PAID")
        fixed = process_ipn_fixed(self.order, ipn, SECRET)
        self.assertFalse(fixed["accepted"])
        self.assertEqual(fixed["reason"], "invalid_signature")
        self.assertEqual(fixed["new_status"], "PENDING")

    def test_wrong_hex_digest_only_fools_flawed_handler(self):
        ipn = dict(self.ipn)
        valid_signature = ipn["signature"]
        replacement = "0" if valid_signature[0] != "0" else "1"
        ipn["signature"] = replacement + valid_signature[1:]

        self.assertEqual(len(ipn["signature"]), 64)
        self.assertEqual(process_ipn_flawed(self.order, ipn)["new_status"], "PAID")
        fixed = process_ipn_fixed(self.order, ipn, SECRET)
        self.assertFalse(fixed["accepted"])
        self.assertEqual(fixed["reason"], "invalid_signature")
        self.assertEqual(fixed["new_status"], "PENDING")

    def test_signed_amount_or_order_id_mismatch_only_fools_flawed_handler(self):
        for field, value in (("amount", 2000), ("orderId", "ORDER-2")):
            with self.subTest(field=field):
                ipn = dict(self.ipn)
                ipn[field] = value
                ipn["signature"] = sign_demo_ipn(ipn, SECRET)
                self.assertEqual(process_ipn_flawed(self.order, ipn)["new_status"], "PAID")
                fixed = process_ipn_fixed(self.order, ipn, SECRET)
                self.assertEqual(fixed["reason"], "order_data_mismatch")
                self.assertEqual(fixed["new_status"], "PENDING")

    def test_unmodeled_authorization_result_is_not_treated_as_paid(self):
        ipn = dict(self.ipn)
        ipn["resultCode"] = 9000
        ipn["signature"] = sign_demo_ipn(ipn, SECRET)
        self.assertEqual(process_ipn_flawed(self.order, ipn)["reason"], "result_code_not_modeled")
        self.assertEqual(process_ipn_fixed(self.order, ipn, SECRET)["reason"], "result_code_not_modeled")

    def test_malformed_signed_fields_are_rejected_without_crashing(self):
        for field, value in (("amount", "1000"), ("resultCode", "0")):
            with self.subTest(field=field):
                ipn = dict(self.ipn)
                ipn[field] = value
                fixed = process_ipn_fixed(self.order, ipn, SECRET)
                self.assertEqual(fixed["reason"], "invalid_signature")
                self.assertEqual(fixed["new_status"], "PENDING")

    def test_paid_order_cannot_be_paid_again_by_fixed_handler(self):
        order = dict(self.order, status="PAID")
        self.assertEqual(process_ipn_fixed(order, self.ipn, SECRET)["reason"], "order_not_pending")


if __name__ == "__main__":
    unittest.main()
