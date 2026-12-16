"""The body card on hidden fake balls: python -B -m unittest sphero.check_bodycard"""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from sphero import bodycard

ROOT = Path(__file__).resolve().parents[1]
RECORD = """
import {drawBody} from './sphero/fake_ball.mjs';
import {record, truth} from './sphero/fake_day.mjs';
const [dir, seed, floor] = process.argv.slice(-3);
const body = drawBody(Number(seed));
if (Number(floor)) body.floor = Number(floor);
console.log(JSON.stringify({...record(body, Number(seed), dir), truth: truth(body)}));
"""


def day(directory, seed, floor=""):
    reply = subprocess.check_output(["node", "--input-type=module", "-e", RECORD, directory, str(seed), floor],
                                    cwd=ROOT, text=True)
    return json.loads(reply)


class BodyCardChecks(unittest.TestCase):
    def test_card_finds_hidden_bodies(self):
        for seed in (3001, 3002, 3003):
            with self.subTest(seed=seed), TemporaryDirectory() as directory:
                made = day(directory, seed)
                card = bodycard.build([bodycard.read_push(f) for f in made["files"]],
                                      bodycard.read_listen(Path(directory) / "quiet.jsonl"), None, made["tape"])
                true = made["truth"]
                asked = card["units_offset"] + 0.15 * card["units_per_mps"]
                self.assertAlmostEqual(asked / (0.15 * true["units_per_mps"]), 1, delta=0.15)
                self.assertAlmostEqual(card["loop_delay_s"], true["loop_delay_s"], delta=0.03)
                self.assertAlmostEqual(card["stop_lag_s"], true["stop_lag_s"], delta=max(0.02, 0.15 * true["stop_lag_s"]))
                self.assertAlmostEqual(card["ruler"], true["ruler"], delta=0.05)
                self.assertLessEqual(true["floor_units"], card["floor_bracket"][1])
                self.assertEqual(card["nose_axis"], true["nose_axis"])
                axis = "xyz".index(true["nose_axis"])
                self.assertGreater(abs(card["push_direction"][axis]), 0.8)
                self.assertGreater(card["push_direction_agreement"], 0.8)
                self.assertGreater(card["push_direction_when_turned"], 0.6)

    def test_browser_fit_matches_python(self):
        script = """
          import {readFileSync} from 'node:fs';
          import {readPush, buildCard} from './docs/bolt/body/card.mjs';
          const pushes = process.argv.slice(-6).map(f => readPush(readFileSync(f, 'utf8').trim().split('\\n').map(l => JSON.parse(l))));
          console.log(JSON.stringify(buildCard(pushes)));
        """
        with TemporaryDirectory() as directory:
            made = day(directory, 3005)
            mine = bodycard.build([bodycard.read_push(f) for f in made["files"]])
            theirs = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", script, *made["files"]],
                                                        cwd=ROOT, text=True))
            for key in ("units_per_mps", "units_offset", "floor_units", "loop_delay_s", "lag_s", "stop_lag_s"):
                self.assertAlmostEqual(mine[key], theirs[key], places=6, msg=key)

    def test_no_push_moves_under_a_high_floor(self):
        with TemporaryDirectory() as directory:
            made = day(directory, 3004, "40")
            card = bodycard.build([bodycard.read_push(f) for f in made["files"]])
            self.assertNotIn("units_per_mps", card)
            self.assertIn("No push moved", card["warnings"][0])

    def test_guided_demo_ends_with_a_card_and_a_roll(self):
        with TemporaryDirectory() as directory:
            subprocess.run([sys.executable, str(ROOT / "sphero/day_one.py"), "--demo", "--seed", "11", "--folder", directory],
                           check=True, capture_output=True)
            folder = next(Path(directory).iterdir())
            notes = json.loads((folder / "notes.json").read_text(encoding="utf-8"))
            self.assertTrue((folder / "card.json").exists())
            self.assertLess(abs(notes["roll"]["stopped_cm"] - notes["roll"]["mark_cm"]), 2.5)


if __name__ == "__main__":
    unittest.main()
