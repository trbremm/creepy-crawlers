"""Run with the lab Python. No new language model calls."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import creature as c, hive


class CreaturePath(unittest.TestCase):
    def test_decision_reaches_real_body(self):
        from biped import toddler_genome as project
        from volumes.field_board import relay_board
        board = relay_board(json.loads((c.ROOT/"volumes/boards/relay.json").read_bytes()))
        with c.colony(29) as (info, signal), patch.object(c, "TICKS", 8):
            def play(choice, arm="live"):
                key = hive.selection(choice, project.OBJECTIVES)
                channel = tuple(project.OBJECTIVES).index(key)
                return c.trial(project.Body(29), board, signal, channel, arm)
            rows = {arm: play("motion" if arm == "swap" else "pressure", arm) for arm in c.ARMS}
            c.check(rows, info)
            for name in c.ARMS[1:]:
                with self.subTest(disconnected=name), self.assertRaises(ValueError):
                    c.check({**rows, name: rows["live"]}, info)
            with self.assertRaises(ValueError):
                c.check(rows, dict(info, copies=0))
            with self.assertRaises(ValueError):
                c.check({"live": rows["live"]}, info)
            # Decorative relay: compute normally but inject another torque at the body.
            advance = project.Body.advance
            def bypass(body, drive):
                return advance(body, [0.25]*body.width)
            with patch.object(project.Body, "advance", bypass), self.assertRaisesRegex(ValueError, "consume"):
                play("pressure")

    def test_audit_rejects_bad_records(self):
        from biped import toddler_genome as project
        from .catalog import catalog
        goal = "Grow a toddler"
        entries = catalog()
        with tempfile.TemporaryDirectory() as tmp, patch.object(hive, "model_hash", return_value="fixture"), \
                patch.object(hive, "consult", side_effect=["motion", "Review"]), \
                patch.object(c, "SEEDS", (29,)), patch.object(c, "TICKS", 8):
            folder = Path(tmp)/"run"
            hive.run(entries, c.target(goal), goal, folder, experiment=True)
            self.assertEqual(hive.verify(folder)["behavior"], "untested")
            for name, changes in (("plan", {"answer": "pressure"}), ("request", {"request": "new goal"}),
                                  ("review", {"answer": ""}), ("traces", {"29": {}}),
                                  ("verified", {"behavior": "walking"})):
                path = folder/(name+".json")
                original = path.read_bytes()
                path.write_text(json.dumps({**json.loads(original), **changes}))
                with self.subTest(name=name), self.assertRaises(ValueError):
                    hive.verify(folder)
                path.write_bytes(original)
            with patch.object(project, "SOURCES", ()), self.assertRaisesRegex(ValueError, "Supplier"):
                hive.verify(folder)
            with patch.object(c, "measure", return_value=({}, {})), self.assertRaisesRegex(ValueError, "replay"):
                hive.verify(folder)

