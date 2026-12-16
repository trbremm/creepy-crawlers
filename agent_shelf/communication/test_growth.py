import tempfile
import unittest
from pathlib import Path

from .growth import (
    SEED,
    START,
    checkpoint,
    emit,
    fingerprint,
    inspect,
    step,
    transcript,
)


class RecordingSlot:
    def __init__(self):
        self.calls = []

    def size(self, text):
        return len(text)

    def generate(self, prompt, limit):
        self.calls.append(prompt)
        return {"text": "guess" if limit == 24 else "Remember the last example."}


class Growth(unittest.TestCase):
    def test_recorded_branches(self):
        shelf = Path(__file__).with_name("first_growth")
        parent = checkpoint(shelf / "parent")
        for name in ("numeric", "corrected"):
            child = checkpoint(shelf / name)
            self.assertEqual(child["history"][:-1], parent["history"])
            self.assertEqual(child["restore"]["n_restored"], parent["saved"]["n_saved"])
            self.assertTrue(child["prompt"].startswith(parent["prompt"]))

    def test_inheritance(self):
        slot = RecordingSlot()
        event = {"question": "First?", "answer": "secret", "correction": "Look left"}
        original = step([], event, slot)
        self.assertNotIn("secret", slot.calls[0])
        self.assertNotIn("Look left", slot.calls[0])
        self.assertIn("secret", slot.calls[1])
        child = step(original, {"question": "Second?", "answer": "12"}, slot)
        self.assertTrue(slot.calls[2].startswith(transcript(original)))
        self.assertIn("Remember the last example.", slot.calls[2])
        self.assertNotIn("Second?", transcript(original))
        self.assertTrue(transcript(child).startswith(transcript(original)))
        self.assertTrue(all(b.startswith(a) for a, b in zip(slot.calls, slot.calls[1:])))

    def test_long_stream(self):
        slot = RecordingSlot()
        rows = []
        for i in range(60):
            rows = step(rows, {"question": f"Question {i}?", "answer": "42"}, slot)
        self.assertGreater(len(rows), 1)
        self.assertLess(len(rows), 60)
        self.assertIn("Question 59?", transcript(rows))
        self.assertNotIn("Question 0?", transcript(rows))
        self.assertTrue(transcript(rows).startswith(START))
        self.assertLess(max(map(len, slot.calls)), 2048)

    def test_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            slot = out / "context.bin"
            slot.write_bytes(b"abc")
            rows = step([], {"question": "a", "answer": "b"}, RecordingSlot())
            state = {
                "age": 1,
                "seed": SEED,
                "history": rows,
                "prompt": transcript(rows),
                "digest": fingerprint(slot),
                "saved": {"n_saved": 42},
            }
            emit(out / "head.json", state)
            self.assertEqual(inspect(out)["saved"], 42)
            slot.write_bytes(b"xyz")
            with self.assertRaises(ValueError):
                inspect(out)
            self.assertEqual(checkpoint(out)["history"], rows)
            state["history"][0]["rule"] = "changed"
            emit(out / "head.json", state)
            with self.assertRaises(ValueError):
                checkpoint(out)

    def test_boundary(self):
        for bad in ("", "<|im_end|>", "a" * 2100):
            with self.assertRaises(ValueError):
                step([], {"question": bad, "answer": "b"}, RecordingSlot())
