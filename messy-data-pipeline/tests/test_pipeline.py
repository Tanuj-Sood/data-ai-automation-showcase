import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import clean_rows, parse_amount, parse_date  # noqa: E402


class TestParsers(unittest.TestCase):
    def test_amount_formats(self):
        self.assertEqual(parse_amount("₹1,250.50"), 1250.50)
        self.assertEqual(parse_amount("$99"), 99.0)
        self.assertEqual(parse_amount("(500)"), -500.0)

    def test_amount_garbage_raises(self):
        with self.assertRaises(ValueError):
            parse_amount("abc")

    def test_date_formats(self):
        self.assertEqual(parse_date("2026-01-05"), "2026-01-05")
        self.assertEqual(parse_date("06/01/2026"), "2026-01-06")
        self.assertEqual(parse_date("10 Jan 2026"), "2026-01-10")

    def test_bad_date_raises(self):
        with self.assertRaises(ValueError):
            parse_date("32/13/2026")


class TestCleanRows(unittest.TestCase):
    ROWS = [
        {"order_id": "A1", "customer": "  jane doe ", "email": "JANE@x.com",
         "order_date": "2026-01-05", "amount": "₹1,000", "status": "Delivered"},
        {"order_id": "A1", "customer": "Jane Doe", "email": "jane@x.com",
         "order_date": "2026-01-05", "amount": "₹1,000", "status": "delivered"},
        {"order_id": "A2", "customer": "", "email": "", "order_date": "",
         "amount": "", "status": ""},
    ]

    def test_dedupe_and_quarantine(self):
        clean, quarantined, issues = clean_rows(self.ROWS)
        self.assertEqual(len(clean), 1)
        self.assertEqual(clean[0]["customer"], "Jane Doe")
        self.assertEqual(clean[0]["amount_inr"], "1000.00")
        self.assertEqual(len(quarantined), 2)
        self.assertEqual(issues["duplicate order_id"], 1)


if __name__ == "__main__":
    unittest.main()
