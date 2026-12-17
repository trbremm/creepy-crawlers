import json
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET

from mendel import escher
from pandora.escher_school import build, ROOT


class Escher(unittest.TestCase):
    def test_bounds(self):
        for mutation in (dict(seed=True), dict(actions=17), dict(answers=[1]), dict(clock=6)):
            with self.assertRaises(ValueError):
                escher.grow(dict(escher.write(), **mutation))
        board = escher.grow(escher.write())
        board["motors"].reverse()
        with self.assertRaises(ValueError):
            escher.say_back(board)

    def test_offline_print(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            result = build(out)
            self.assertEqual((result["distinct"], result["total"]), (13,640))
            self.assertEqual(result["copy_first"]["cards"],1)
            for pupil in result["pupils"]:
                self.assertEqual(pupil["learned"], dict(ticks=640,cards=20,visible_exact=19))
                self.assertEqual(pupil["learned"], result["direct"])
                self.assertEqual(pupil["frozen"]["cards"],0)
                self.assertEqual(pupil["reversed_inputs"]["ticks"],552)
                self.assertEqual(pupil["alphabet"], list(range(16)))
                self.assertEqual([p["actions"] for p in pupil["controls"]["probes"]],
                                 [list(range(16)), list(range(4))*4, [0]*16, [0]*16, list(range(16))])
            missing = []
            for r in json.loads((out/"panel.json").read_bytes()):
                file = out/(r["id"]+".svg")
                svg = ET.parse(file).getroot()
                self.assertEqual(svg.get("viewBox"),"0 0 240 120")
                lines = svg.findall(".//{*}polyline")
                self.assertEqual(len(lines),3)
                for j,line in enumerate((lines[0],lines[-1])):
                    self.assertEqual(line.get("points").split(),
                                     [f"{12+7*i},{84-17*b[j]}" for i,b in enumerate(r["bins"])])
                if all(x == y for x,y in r["bins"]):
                    self.assertGreater(max(abs(x-y) for x,y in zip(r["original"],r["omitted"])),.09)
                    missing.append(r["id"])
            self.assertEqual(missing,["gate_flee_es_v2_s1"])
            for file in out.glob("*.svg"):
                self.assertEqual(file.read_text(encoding="utf8"),
                                 (ROOT/"escher/results"/file.name).read_text(encoding="utf8"))
