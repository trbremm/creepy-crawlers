import json
import unittest
from pathlib import Path

from .siblings import (
    FRESH,
    LESSONS,
    PAIRS,
    compare,
    compile_contexts,
    grow,
    question,
    stream,
    suffix,
)


def audit(folder):
    data = stream(11)
    contexts = compile_contexts(grow(data[:384], data[384:512], "uniform"), data)
    records = json.loads((folder / "reads.json").read_text())
    calls = [json.loads(line) for line in (folder / "calls.jsonl").read_text().splitlines()]
    result = json.loads((folder / "result.json").read_text())
    sequence = ("before0", "before1", "child0", "same0", "twin0", "same1", "child1", "twin1")
    probes = [r for r in calls if r["role"] == "probe"]
    if len(probes) != 128 or len(calls) != 130:
        raise ValueError("Incomplete trial")
    for j, key in enumerate(sequence):
        base = int(key[-1])
        extra = (
            suffix(1 - base)
            if key.startswith("child")
            else suffix(base)
            if key.startswith("same")
            else ""
        )
        text = contexts[base]["prompt"] + extra
        reads = probes[j * 16 : j * 16 + 16]
        if reads[0]["timings"]["cache_n"] != result["snapshots"][base]["n_saved"]:
            raise ValueError("Incomplete reuse")
        for (x, y), reply, r in zip(PAIRS + FRESH, records[key], reads, strict=True):
            if (
                r["params"]["prompt"] != text + question(("", "field", "moss", x, y, None))
                or r["text"].strip() != reply
            ):
                raise ValueError("Prompt or answer mismatch")
    if result["results"] != compare(records):
        raise ValueError("Changed scores")
    return result["results"]


class Siblings(unittest.TestCase):
    def test_examples(self):
        self.assertFalse(set(PAIRS + FRESH) & set(LESSONS))
        self.assertEqual(len(set(PAIRS + FRESH)), 16)
        self.assertEqual(len(suffix(0)), len(suffix(1)))

    def test_pointer_swap(self):
        answers = [[str(p[i]) for p in PAIRS + FRESH] for i in range(2)]
        rows = {
            f"{role}{base}": answers[base ^ (role == "child")]
            for base in range(2)
            for role in ("before", "child", "same", "twin")
        }
        for r in compare(rows):
            if r["arm"] in ("append", "switch"):
                self.assertEqual((r["correct"], r["swapped"]), (32, 0))
        rows["twin1"] = answers[0]
        with self.assertRaises(ValueError):
            compare(rows)

    def test_archive(self):
        self.assertEqual(len(audit(Path(__file__).with_name("sibling_pilot"))), 8)
