"""Offline checks for the archived address experiment."""

import json
import unittest
from pathlib import Path

from .active_address import FRESH, OFFERS, load_models, plan
from .address_bud import SEEDS, dataset, predict
from .blind import cases, question
from .blind_score import audit, report, retry
from .fringes import compile_contexts, grow, stream
from .growth import fingerprint

ROOT = Path(__file__).with_name("address_pilot")


def read(path):
    return json.loads((ROOT / path).read_text())


class AddressTest(unittest.TestCase):
    def test_blind(self):
        scores = audit(ROOT / "memory")
        self.assertEqual(scores["bare"]["choices"]["A"], 47)
        self.assertEqual(scores["exact"]["unique"]["correct"], 24)

    def test_readers(self):
        reads = read("memory/training.json")["reads"]
        reserved = {tuple(sorted(map(int, v))) for v in zip(*reads)} | {(2, 4), (5, 6)}
        train, test = dataset(reserved)
        self.assertEqual((len(train), len(test)), (1224, 234))
        for row in train.tolist():
            self.assertNotIn(tuple(sorted((row[1], row[3]))), reserved)
        for seed, model in zip(SEEDS, load_models(ROOT / "bud"), strict=True):
            rows = list(cases(reads))
            saved = read(f"bud/decisions-{seed}.json")
            self.assertEqual(predict(model, rows), saved["choices"])
            guessed = model(test[:, :5])[:, -1, :3].argmax(1)
            self.assertEqual(int((guessed == test[:, 5]).sum()), saved["stats"][1]["correct"])
            scored = [dict(r, choice=c) for r, c in zip(rows, saved["choices"], strict=True)]
            self.assertEqual([sum(c.values()) for c in retry(scored)], [24, 24])
            self.assertEqual(
                report(scored, read("memory/exam.json")["answers"])["all"]["correct"],
                {11: 36, 29: 41, 47: 42}[seed],
            )

    def test_active(self):
        frozen = read("active/plan.json")
        result = read("active/result.json")
        self.assertEqual(fingerprint(ROOT / "active/plan.json"), result["frozen"])
        replay = plan(load_models(ROOT / "bud"), frozen["reads"])
        data = stream(11)
        contexts = compile_contexts(grow(data[:384], data[384:512], "uniform"), data)
        calls = iter(
            json.loads(line) for line in (ROOT / "active/calls.jsonl").read_text().splitlines()
        )

        def check(slot, pairs, answers):
            for i, ((x, y), answer) in enumerate(zip(pairs, answers, strict=True)):
                call = next(calls)
                self.assertEqual(
                    call["params"]["prompt"],
                    contexts[slot]["prompt"] + question(("", "field", "moss", x, y, None)),
                )
                self.assertEqual(call["text"].strip(), answer)
                if i == 0:
                    self.assertEqual(
                        call["timings"]["cache_n"],
                        read("memory/training.json")["snapshots"][slot]["tokens"],
                    )

        for slot, answers in enumerate(frozen["reads"]):
            check(slot, OFFERS, answers)
        correct = 0
        for row, saved, answers in zip(replay, frozen["routes"], result["replies"], strict=True):
            for a, b in zip(row.pop("scores"), saved.pop("scores"), strict=True):
                self.assertAlmostEqual(a, b, places=5)
            self.assertEqual(row, saved)
            self.assertEqual(row["first"], "?")
            self.assertEqual(row["physical"], row["goal"])
            check(row["physical"], FRESH, answers)
            correct += sum(
                a == str(pair[row["goal"]]) for a, pair in zip(answers, FRESH, strict=True)
            )
        self.assertIsNone(next(calls, None))
        self.assertEqual(
            (len(replay), correct, result["correct"], result["total"]), (8, 24, 24, 32)
        )
