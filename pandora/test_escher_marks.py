import json
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET

from mendel import drawing
from pandora.escher_marks import DIR, build, draw, perform


class MarkSchool(unittest.TestCase):
    def test_bounds(self):
        for change in (dict(points=[[0,0]]),dict(duration=64),dict(seed=True)):
            with self.assertRaises(ValueError):
                drawing.grow(dict(drawing.write(),**change))
        for row in (["self",0,0,1,1,0],["line",0,0,1,1,0,[33,0,0,0]],
                    ["path",0,0,1,1,0],["loop",0,0,1,float("nan"),0]):
            with self.assertRaises(ValueError):
                drawing.expand(dict(format="drawing-v1",root="self",forms={"self":[row]}))

    def test_blank_paper(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            report=build(out)
            for run in report["runs"]:
                self.assertTrue(run["restart"])
                self.assertLess(max(run["learned"].values()),.001)
                self.assertGreater(run["feedback_removed"]["loop"],1)
                self.assertLess(run["feedback_removed"]["line"],.03)
                for key in ["frozen","mute","split"]:
                    self.assertGreater(min(run[key].values()),.4)
            self.assertEqual([len(x["changed"]) for x in report["arm_edits"]],[8,0,8])
            self.assertEqual(len(report["eye_edit"]),6)
            for file in out.glob("*.svg"):
                self.assertEqual(file.read_text(),(DIR/file.name).read_text())
            marks=ET.parse(out/"panel.svg").findall(".//{*}polyline")
            self.assertEqual(len(marks),355)
            self.assertTrue(all(len(p.get("points").split())==33 for p in marks))

    def test_new_composition(self):
        pupil=json.loads((DIR/"11.json").read_bytes())
        card=dict(format="drawing-v1",root="fan",forms={
            "fan":[["ray",120,60,1,1,0,[9,0,0,40]]],
            "ray":[["wave",2,0,35,3,0],["loop",37,0,6,6,0]]})
        self.assertEqual(len(set(draw(card,pupil))),18)
        # Disconnection leaves every requested mark stationary, even a loop.
        for points in perform(pupil,drawing.expand(card),dict(split=True)):
            self.assertEqual(points,[[0,0]]*33)
