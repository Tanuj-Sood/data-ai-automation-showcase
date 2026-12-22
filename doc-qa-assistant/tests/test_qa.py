import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from qa import TfidfIndex, answer, chunk_text, load_index, tokenize  # noqa: E402

DOCS = Path(__file__).resolve().parents[1] / "data" / "docs"


class TestQa(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = load_index(DOCS)

    def test_tokenize_drops_stopwords(self):
        self.assertEqual(tokenize("What is the refund policy?"), ["refund", "policy"])

    def test_chunking_overlap(self):
        chunks = chunk_text(" ".join(f"w{i}" for i in range(130)), size=60, overlap=15)
        self.assertGreater(len(chunks), 1)

    def test_refund_question_cites_refund_doc(self):
        result = answer(self.index, "How many days do I have to request a refund?")
        self.assertIn("30 days", result["answer"])
        self.assertEqual(result["citations"][0]["source"], "refund-policy.txt")

    def test_shipping_question_cites_shipping_doc(self):
        result = answer(self.index, "How long does express delivery take?")
        self.assertEqual(result["citations"][0]["source"], "shipping-guide.txt")

    def test_unknown_question_is_honest(self):
        idx = TfidfIndex()
        idx.add_document("a.txt", "Cats sleep all day.")
        idx.build()
        result = answer(idx, "quantum chromodynamics lattice")
        self.assertEqual(result["citations"], [])


if __name__ == "__main__":
    unittest.main()
