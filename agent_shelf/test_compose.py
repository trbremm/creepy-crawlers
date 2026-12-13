import unittest
from agent_shelf.compose import ROOT, compose


class Wiring(unittest.TestCase):
    def test_shared_prefix(self):
        boards = [compose((ROOT / f"{name}.board").read_text(encoding="utf-8"))
                  for name in ("play", "investigate", "together")]
        self.assertGreaterEqual(len(boards), 3)
        self.assertEqual(len({b.split("\n## ", 3)[1] for b in boards}), 1)
        self.assertEqual(len({b.split("\n## ", 3)[2] for b in boards}), 1)
        self.assertEqual(len(set(boards)), len(boards))

    def test_invalid(self):
        for wiring, reason in [("", "Reply"), ("g aim request", "Reply"),
                               ("g aim record", "expects"), ("g aim", "expects"),
                               ("g aim request\ng aim request", "Already wired"),
                               ("g aim future\nfuture aim request", "Unwired"),
                               ("g aim request\nm notice record g", "expects")]:
            with self.subTest(wiring=wiring), self.assertRaisesRegex(ValueError, reason):
                compose(wiring)
