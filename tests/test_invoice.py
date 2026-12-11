"""Invoice link tests — link server restart ke baad bhi khulna chahiye.

11 Dec 2026 ko purana in-memory invoice Render redeploy par mar gaya tha
(customer ko diya link 404). Ab invoice signed token me link ke andar hai.
"""
import base64
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.setdefault("TELEGRAM_BOT_TOKEN", "test-secret")

import support  # noqa: E402


class TestInvoiceLink(unittest.TestCase):
    def test_link_survives_restart(self):
        inv = support.create_invoice("Christmas Activity Pack", 149, "Test", "9999999999")
        support._INVOICES.clear()  # restart jaisa
        got = support.get_invoice(inv["token"])
        self.assertIsNotNone(got)
        self.assertEqual(got["amount"], 149)
        self.assertEqual(got["id"], inv["id"])

    def test_tampered_amount_rejected(self):
        inv = support.create_invoice("Christmas Activity Pack", 149)
        rid, payload, sig = inv["token"].split(".")
        data = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
        data["amount"] = 1
        fake = base64.urlsafe_b64encode(json.dumps(data).encode()).decode().rstrip("=")
        self.assertIsNone(support.get_invoice(f"{rid}.{fake}.{sig}"))

    def test_garbage_rejected(self):
        self.assertIsNone(support.get_invoice("MK-20261211-XXXXXX"))
        self.assertIsNone(support.get_invoice("nonsense"))


if __name__ == "__main__":
    unittest.main()
