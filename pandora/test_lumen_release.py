"""Fork one blocked history and change only the returned motion."""
from unittest import TestCase
from math import degrees

from mendel import lumen_release as gene
from .seam_births import worker
from .test_spark_ii import packet


def sample(i, x=0, y=0):
    p = packet(i)
    p["velocity"] = p["ports"]["velocity"] = [x, y]
    p["ports"]["applied_roll"] = [.024, 0] if i else [0, 0]
    return p


def probe():
    board = gene.grow(gene.write())
    with worker("lumen_release") as call:
        start = call(board, None, [sample(i) for i in range(8)])["state"]
        for x, y in ((0, 0), (0, .012), (-.012, 0), (.012, 0), (.024, 0)):
            forks = [call(board, start, [sample(8, x, y)], noRelease=cut)
                     for cut in (False, True)]
            mass = [sum(r["state"]["recoil"]["trace"]) for r in forks]
            headings = [round(degrees(r["rows"][0]["heading"])) % 360 for r in forks]
            yield (x, y), mass, headings


class Release(TestCase):
    def test_return(self):
        rows = list(probe())
        for _, (live, old), angles in rows[:3]:
            self.assertEqual(live, old)
            self.assertEqual(angles[0], angles[1])
        _, (live, old), angles = rows[3]
        self.assertAlmostEqual(live/old, .55)
        self.assertNotEqual(*angles)
        self.assertLess(rows[-1][1][0], live)

    def test_parent_and_write_cut(self):
        card = gene.write()
        board = gene.grow(card)
        old = gene.lumen.grow(card["parent"])
        samples = [sample(i) for i in range(8)] + [sample(i, .012) for i in range(8, 14)]
        with worker("lumen") as call:
            reference = call(old, None, samples)
        with worker("lumen_release") as call:
            self.assertEqual(reference, call(board, None, samples, noRelease=True))
            blocked = call(board, None, samples[:8])
            self.assertEqual(blocked["rows"], reference["rows"][:8])
            self.assertGreater(sum(blocked["state"]["recoil"]["trace"]), 0)
            frozen = call(board, blocked["state"], samples[8:], noWrite=True)
            self.assertEqual(blocked["state"]["recoil"]["trace"], frozen["state"]["recoil"]["trace"])
        card["release"]["fraction"] = 2
        with self.assertRaises(ValueError):
            gene.grow(card)


if __name__ == "__main__":
    for velocity, mass, headings in probe():
        print(velocity, "retained relative to Lumen", round(mass[0]/mass[1], 4),
              "headings in degrees", headings)
