"""Exercise the hardware transition on temporary histories, without radio access."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from .voice_port import activate, branch, grow, load, packet, worker, write_state
from .yang import session, ROOT


class Port(unittest.TestCase):
    def test_existing_histories(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root/"yang"
            core, board, parent, folder = branch("spark", root)
            folder.mkdir()
            with worker(core) as run:
                state = run(board, None, [packet(0, [0,0])])["state"]
            spark = write_state(folder/"window-01.json", board, state, parent["checksum"])
            from .roam import rows
            sample = next(r for r in rows(ROOT/"pandora/sprk-first.jsonl") if r["event"]=="sample")
            with session("test", home) as sense:
                sense(sample)
            original = (home/"memory.json").read_bytes()
            out = root/"stage"
            grow("preserve", out, base=root, home=home)
            self.assertEqual(original, (home/"memory.json").read_bytes())
            with session("test", home) as sense:
                sense(sample)
            with self.assertRaisesRegex(ValueError, "Stale"):
                activate(out, base=root, home=home)
            self.assertEqual(branch("spark", root)[2]["checksum"], spark["checksum"])
            (home/"memory.json").write_bytes(original)
            activate(out, base=root, home=home)
            self.assertEqual(branch("spark", root)[0], "voice_spark")
            self.assertEqual((home/"previous.json").read_bytes(), original)
            with session("test", home) as sense:
                sense(sample)
            self.assertIn("voice", sample)
            self.assertEqual(load(home/"memory.json")["parent"], load(out/"yang.json")["checksum"])
