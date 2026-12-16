"""The scripted readers here exercise plumbing only. See needs_study for Qwen."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from . import needs
from .catalog import ROOT, catalog
from .introspection import compare, read_run


def trial(goal="Reach eight", n=4):
    return {
        "goal": goal,
        "operation": "counter",
        "attempt": "Increment",
        "expected": {"count": 8},
        "measurements": {"count": n},
    }


def scripted(status="gap", related=0, relation="none", pick=0):
    def answer(system, prompt, limit):
        if "second" in json.loads(prompt):
            if "gap" in json.loads(prompt)["second"]:
                return "enables. Same dependency reversed."
            previous = json.loads(prompt)["second"]["goal"]
            different = related and previous != {1: "Reach eight", 2: "Other", 3: "Third"}[related]
            if "yes or no" in system:
                return (
                    "yes" if relation == "shared" and not different else "no"
                ) + ". Compare counts"
            if different:
                return "none. Different observation"
            return relation + " · Compare both counts"
        if "gap" in json.loads(prompt):
            return json.dumps(
                {
                    "candidate": pick,
                    "related": related,
                    "relation": relation,
                    "reason": "Compare both counts",
                }
            )
        return json.dumps(
            {
                "status": status,
                "evidence": "count",
                "need": "Increase count",
                "question": "How can I reach eight?",
                "test": "Count reaches eight",
            }
        )

    return answer


class Backlog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = catalog()

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        private = patch.object(needs, "location", return_value=self.root / "private.db")
        private.start()
        self.addCleanup(private.stop)
        store = needs.database()
        self.db = store.__enter__()
        self.addCleanup(store.__exit__, None, None, None)

    def add(self, obs, reader=None):
        key = needs.remember(self.db, obs)
        needs.inspect_need(self.db, None, key, reader or scripted())
        return key

    def test_persistence(self):
        k = self.add(trial())
        self.assertIn("How can", needs.request_text(self.db, k))
        self.assertEqual(self.add(trial(n=5)), k)
        needs.defer(self.db, k)
        with needs.database() as db:
            row = needs.report(db, k)[0]
            self.assertEqual((row["state"], row["attempts"]), ("dormant", 2))
            self.assertNotIn("request", row)
            needs.review(db, None, k, scripted())
            self.assertEqual(needs.get(db, k)["state"], "seeking help")
            self.assertEqual(needs.history(db, k)[0]["data"]["observation"], trial())

    def test_closure_and_reopen(self):
        k = self.add(trial())
        self.add(trial(n=6), scripted("met"))
        self.assertEqual(needs.get(self.db, k)["state"], "open")
        self.add(dict(trial(n=6), expected={"count": 6}), scripted("met"))
        self.assertEqual(needs.get(self.db, k)["state"], "open")
        self.add(trial(n=8), scripted("met"))
        self.assertEqual(needs.get(self.db, k)["state"], "resolved")
        self.add(trial(n=2))
        self.assertEqual(needs.get(self.db, k)["state"], "seeking help")

    def test_links_and_cycles(self):
        k = self.add(trial())
        m = self.add(trial("Other"), scripted(related=k, relation="requires"))
        n = self.add(trial("Third"), scripted(related=m, relation="requires"))
        self.assertEqual(needs.overview(self.db)[0]["blocked"], 2)
        needs.review(self.db, None, k, scripted(related=n, relation="requires"))
        self.assertTrue(needs.report(self.db, k)[0]["cycle"])
        self.assertEqual(len(needs.report(self.db, k)[0]["links"]), 1)
        self.add(trial(n=8), scripted("met"))
        self.assertTrue(needs.report(self.db, m)[0]["revisit"])

    def test_related_and_distinct(self):
        k = self.add(trial())
        m = self.add(trial("Different ambition"), scripted(related=k, relation="shared"))
        n = self.add(trial("Similar symptom"))
        self.assertEqual(needs.report(self.db, n)[0]["links"], [])
        self.assertEqual(needs.report(self.db, m)[0]["links"][0]["dependent"], k)
        self.assertEqual(len(needs.overview(self.db)), 3)

    def test_order_bias(self):
        self.add(trial())

        def biased(system, prompt, limit):
            if "different abilities" in system:
                return "requires. The first requires the second."
            return scripted()(system, prompt, limit)

        k = self.add(trial("Other"), biased)
        row = needs.report(self.db, k)[0]
        self.assertFalse(row["links"])
        self.assertIn("rejected", row["history"][-1]["data"]["comparison"]["comparisons"]["1"])

    def test_shelf_and_bad_selection(self):
        gap = {"need": "compute capabilities", "evidence": "unknown"}
        decision = compare(self.entries, "inspect this runtime", gap, [], scripted(pick=1))
        self.assertEqual(decision["candidate"]["name"], "pandora.it")
        self.assertIsNone(
            compare(None, "inspect this runtime", gap, [], scripted(pick=1))["candidate"]
        )
        with self.assertRaises(ValueError):
            compare(
                self.entries,
                "inspect this runtime",
                gap,
                [],
                scripted(pick=999),
            )

    def test_failed_reader_preserves_attempt(self):
        k = needs.remember(self.db, trial())
        for bad in ("?", '{"status":"met","evidence":"made up"}'):
            with self.assertRaises(ValueError):
                needs.inspect_need(self.db, None, k, lambda *_, bad=bad: bad)
            self.assertEqual(needs.get(self.db, k)["state"], "open")
            self.assertEqual(needs.history(self.db, k)[-1]["kind"], "review unavailable")

    def test_import_and_duplicate(self):
        folder = self.root / "run"
        folder.mkdir()
        (folder / "request.json").write_text(
            json.dumps({"request": "Reach eight", "operation": "counter", "expected": {"count": 8}})
        )
        (folder / "evidence.json").write_text('{"count":3}')
        row = needs.import_run(self.db, None, folder, ask=scripted())
        with self.assertRaises(ValueError):
            needs.import_run(self.db, None, folder, ask=scripted())
        with self.assertRaises(ValueError):
            needs.import_run(self.db, None, folder, row["id"], scripted())
        with self.assertRaises(ValueError):
            needs.remember(self.db, trial("Other goal"), key=row["id"])
        self.assertEqual(len(needs.report(self.db)), 1)

    def test_blind(self):
        obs = read_run(ROOT / "biped/results/pandora_growth_02")
        self.assertNotIn("untested", str(obs))
        self.assertNotIn("review", obs)
        self.assertIn("Spring support", str(obs))
        self.assertFalse(
            needs.confirmed(obs, None, [{"kind": "attempt", "data": {"observation": obs}}])
        )

    def test_interrupted_review(self):
        k = needs.remember(self.db, trial())

        def reader(*args):
            needs.defer(self.db, k)
            return scripted()(*args)

        with self.assertRaises(ValueError):
            needs.inspect_need(self.db, None, k, reader)
        self.assertEqual(needs.get(self.db, k)["state"], "dormant")

    def test_search_capture(self):
        self.assertIsNone(needs.observe_search("ok", "Found"))
        needs.observe_search("question", needs.NO_MATCH)
        self.assertEqual(needs.overview(self.db)[0]["state"], "open")

    def test_missing_supplier(self):
        from .__main__ import parser

        opts = parser().parse_args(
            ["grow", "Grow a cephalopod", "--out", str(self.root / "missing")]
        )
        with self.assertRaisesRegex(ValueError, "body adapter"):
            needs.run_observed(self.entries, opts)
        item = needs.report(self.db, 1)[0]
        self.assertEqual(item["goal"], opts.request)
        self.assertEqual(item["history"][-1]["kind"], "external error")
        self.assertNotIn("adapter", str(item["history"][0]))

    def test_revisit_fresh_folder(self):
        k = self.add(trial())
        folder = self.root / "retry"
        folder.mkdir()
        (folder / "request.json").write_text(
            json.dumps({"request": "Reach eight", "operation": "counter", "expected": {"count": 8}})
        )
        (folder / "evidence.json").write_text('{"count":8}')
        row = needs.import_run(self.db, None, folder, k, scripted("met"))
        self.assertEqual(row["state"], "resolved")
        self.assertEqual(needs.report(self.db, k)[0]["attempts"], 2)

    def test_template_is_not_a_request(self):
        k = needs.remember(self.db, trial())

        def echo(*args):
            return scripted()(*args).replace("Increase count", "what remains unknown or missing")

        with self.assertRaisesRegex(ValueError, "repeated"):
            needs.inspect_need(self.db, None, k, echo)
        self.assertNotIn("request", needs.report(self.db, k)[0])
