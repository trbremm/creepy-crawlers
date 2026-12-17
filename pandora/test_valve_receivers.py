"""Cross-check the shared replay, then compare receiver preferences by board."""
import json
from pathlib import Path
from unittest import TestCase

LOG = Path(__file__).resolve().parents[1] / "pandora/results/valves"


def read(name):
    return json.loads((LOG / (name + ".json")).read_bytes())


def keyed(rows):
    return {row['seed']: row for row in rows}


def f1(events):
    hits = 2 * events["hit"]
    return hits / (hits + events["missed"] + events["extra"])


class ReceiverComparison(TestCase):
    def test_matched_walks_and_separate_schedules(self):
        base = keyed(read("branch-valves"))
        local = keyed(read("valve_cajal")["boards"])
        timing = read("valve_mozart")
        pairs = keyed(read("valve_rivers"))
        stream = keyed(read("valve_chorus"))
        seeds = set(range(237, 261))
        for panel in (local, pairs, stream):
            self.assertEqual(set(panel), seeds)
        self.assertEqual(set(map(int, timing)), seeds)
        opened = []
        for seed in sorted(seeds):
            with self.subTest(seed=seed):
                arms = pairs[seed]["arms"]
                for name in ("forward", "valve", "flip", "open"):
                    self.assertEqual(arms[name]["both"], base[seed]["arms"][name].get("both", 0))
                strict = arms["valve"]["both"]
                self.assertEqual(strict, local[seed]["counts"]["strict"])
                times = timing[str(seed)]
                for mode in ("valve/1/1/2", "valve/2/2/4"):
                    self.assertEqual(strict, times[mode].get("both", 0))
                self.assertEqual(arms["flip"]["both"], times["valve/1/2/2"].get("both", 0))
                self.assertGreater(arms["flip"]["two_aligned"], arms["valve"]["two_aligned"])
                # Different schedules. Pair by board only, never by event.
                reports = stream[seed]["results"]
                opened.append((arms["open"]["both"] - strict,
                               f1(reports["open_site"]) - f1(reports["valve_site"])))
        self.assertEqual(sum(a > 0 for a, _ in opened), 19)
        self.assertTrue(all(b < 0 for _, b in opened))

    def test_spacing_keeps_the_same_pairs(self):
        from .valve_chorus import PATHS, traffic

        def relative(requests):
            return [[(port, t - pair[0][1], key) for port, t, key in pair]
                    for pair, gap in requests]

        for row in json.loads(PATHS.read_bytes()):
            if 237 <= row["seed"] <= 260:
                regular = traffic(row, True)[1]
                spaced = traffic(row, True, spacing=48)[1]
                self.assertEqual(relative(regular), relative(spaced))
                self.assertEqual([pair[0][1] for pair, gap in spaced], list(range(0, 256*48, 48)))

        rows = read("valve_spaced")
        self.assertEqual(set(keyed(rows)), set(range(237, 261)))
        diff = [f1(r["results"]["open_site"]) - f1(r["results"]["valve_site"]) for r in rows]
        self.assertEqual((sum(d > 0 for d in diff), diff.count(0), sum(d < 0 for d in diff)), (3, 18, 3))
