"""Offline genome interventions and independent twin replay."""
from copy import deepcopy
from pathlib import Path
import subprocess
import unittest

from . import artifacts as api
from .robot import catalog, compile_robot

ROOT = Path(__file__).resolve().parents[1]
ROBOTS = ROOT / "volumes/robots"
SOURCE = ROBOTS / "listening.json"
BOARD = ROBOTS / "listening.compiled.json"


def fork():
    dna = api.read(SOURCE)
    case = dna["cases"][0]
    # Keep the original frames, relax only checks deliberately changed by a cut.
    case["checks"] = case["checks"][:1]
    return dna, {g["id"]: g for g in dna["genes"]}


def replay(dna):
    c = dna["cases"][0]
    frames = [{**c["default"], **c["at"].get(str(t), {})} for t in range(c["ticks"])]
    board = compile_robot(dna)
    return list(api.stream(board["payload"], frames))


class LiveRobot(unittest.TestCase):
    def test_reference(self):
        self.assertEqual(api.read(BOARD), compile_robot(api.read(SOURCE)))
        subprocess.run(["node", "sphero/check_robot_live.mjs", BOARD], check=True, cwd=ROOT)

    def test_cuts(self):
        base = replay(api.read(SOURCE))
        dna, genes = fork()
        genes["park"]["inputs"]["set"] = False
        deaf = replay(dna)
        self.assertEqual([r["trace"] for r in deaf], [r["trace"] for r in base])
        self.assertEqual([i for i, (a,b) in enumerate(zip(deaf,base))
                          if a["drive_mps"] != b["drive_mps"]], [40,48])
        dna, genes = fork()
        genes["pulse"]["inputs"]["beat"] = False
        fixed = replay(dna)
        self.assertFalse(any(r["trace"]["pulse"]["edit"] for r in fixed))
        self.assertEqual([r["trace"]["ear"] for r in fixed], [r["trace"]["ear"] for r in base])
        self.assertEqual(next(i for i, (a,b) in enumerate(zip(fixed,base))
                              if a["drive_mps"] != b["drive_mps"]), 60)

    def test_copy_and_rewire(self):
        dna, genes = fork()
        copy = deepcopy(genes["pulse"])
        copy.update(id="other", inputs={"beat":False})
        dna["genes"].insert(0, copy)
        genes["push"]["inputs"]["tick"] = "other.tick"
        genes["ear"]["inputs"]["sensor"] = None
        dna["genes"].remove(genes["field"])
        dna["genes"].reverse()
        rows = replay(dna)
        self.assertEqual(rows[60]["trace"]["pulse"]["cells"], 6)
        self.assertEqual(rows[60]["trace"]["other"]["cells"], 4)
        self.assertEqual((rows[60]["drive_mps"], rows[64]["drive_mps"]), (0,.72))

    def test_reject(self):
        self.assertIn("adaptive_clock", catalog()["parts"])
        for src in ("@park","@knocks","ear.word","pulse.tick"):
            dna, genes = fork()
            genes["pulse"]["inputs"]["beat"] = src
            with self.subTest(src=src), self.assertRaises(ValueError):
                compile_robot(dna)
        dna, genes = fork()
        genes["ear"]["params"]["lessons"]["here"] = [[0,250,500,750]]*4
        with self.assertRaisesRegex(ValueError, "Unresolved lesson"):
            compile_robot(dna)
        altered = api.read(BOARD)
        altered["payload"]["references"]["engine.mjs"] = "changed"
        altered["sha256"] = api.digest(altered["payload"])
        with self.assertRaisesRegex(ValueError, "reference changed"):
            api.verify(altered)

    def test_reset(self):
        stop = {"x_m":1, "beat":True, "knocks":[0,250,500,1700]}
        rows = list(api.stream(api.read(BOARD)["payload"], [stop,None,{"x_m":1,"beat":True}]))
        self.assertEqual([r["drive_mps"] for r in rows], [0,.72])
        self.assertEqual(rows[0]["trace"]["pulse"],rows[1]["trace"]["pulse"])
