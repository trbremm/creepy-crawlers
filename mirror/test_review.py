import io
import unittest
from contextlib import redirect_stdout

from mirror.review import QUESTIONS, review


class TestReview(unittest.TestCase):
    def test_boundaries(self):
        card = dict(claim="a", supplied="b", next="c")
        for key in QUESTIONS:
            card[key] = dict(status="supported", reason="observed", finding="first")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(review(card, {"first"}), 0)
            self.assertEqual(review(card, set()), 1)
            for key in QUESTIONS:
                for status in ("open", "refuted", "unknown", ""):
                    card[key]["status"] = status
                    self.assertEqual(review(card, {"first"}), 1)
                card[key]["status"] = "supported"
            del card["supplied"]
            self.assertEqual(review(card, {"first"}), 1)
            self.assertEqual(review({}, {"first"}), 1)
