import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from extractor import LLMExtractor, RuleBasedExtractor, validate  # noqa: E402

SAMPLE = (Path(__file__).resolve().parents[1] / "data" / "sample_invoice.txt").read_text()


class TestExtractor(unittest.TestCase):
    def setUp(self):
        self.data = RuleBasedExtractor().extract(SAMPLE)

    def test_header_fields(self):
        self.assertEqual(self.data["vendor"], "Nimbus Cloud Services Pvt Ltd")
        self.assertEqual(self.data["invoice_number"], "INV-2026-0042")
        self.assertEqual(self.data["currency"], "INR")

    def test_line_items_and_totals(self):
        self.assertEqual(len(self.data["line_items"]), 3)
        self.assertEqual(self.data["subtotal"], 6499.00)
        self.assertEqual(self.data["total"], 7668.82)

    def test_validation_passes(self):
        self.assertTrue(self.data["validation"]["passed"])

    def test_validation_catches_bad_total(self):
        bad = dict(self.data, total=9999.99)
        self.assertFalse(validate(bad)["checks"]["subtotal_plus_tax_equals_total"])

    def test_llm_adapter_is_explicit_stub(self):
        with self.assertRaises(NotImplementedError):
            LLMExtractor().extract(SAMPLE)


if __name__ == "__main__":
    unittest.main()
