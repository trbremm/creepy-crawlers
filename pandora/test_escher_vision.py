import json
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET

from escher.strokes import marks, mask, paths, silhouette
from mendel import escher
from pandora.escher_vision import camera, DIR, session, practice, digest


class StrokeSchool(unittest.TestCase):
    def test_bounds(self):
        gene=escher.retina()
        with self.assertRaises(ValueError):
            escher.grow(dict(gene,actions=6))
        with self.assertRaises(ValueError):
            escher.grow(dict(gene,animal="fish"))
        board=escher.grow(gene)
        board["sites"].reverse()
        with self.assertRaises(ValueError):
            session(board,[])
        with self.assertRaises(ValueError):
            list(marks([5]*7200))
        with tempfile.TemporaryDirectory() as d:
            bad=Path(d)/"image.pgm"
            bad.write_bytes(b"P5")
            with self.assertRaises(ValueError):
                camera(bad)

    def test_primitive(self):
        frame=[0]*7200
        frame[121]=1
        self.assertEqual(mask(frame),{3*240+i for i in [1,2,3,4,5]})
        frame[121]=3
        self.assertEqual(mask(frame),{i*240+3 for i in [1,2,3,4,5]})

    def test_retina_and_output(self):
        out=DIR/"drawings"
        report=json.loads((out/"report.json").read_bytes())
        motors=json.loads((out/"motors.json").read_bytes())
        frames=[camera(DIR/"retinas"/(name+".pgm")) for name in motors]
        self.assertEqual(digest(frames),report["frames"])
        board,t,_,stats=practice(11)
        saved=json.loads((out/"11.json").read_bytes())
        self.assertEqual(t["state"],saved["state"])
        self.assertEqual(stats["trained"],600)
        self.assertEqual(stats["mute"],stats["constant"])
        # Exam has only luminance, never a body plan, filename or vector.
        live,split=session(board,[dict(saved=saved["state"],frames=frames),
                                  dict(saved=saved["state"],frames=[frames[0]],cut=dict(split=True))])
        self.assertEqual(live["state"],saved["state"])
        self.assertEqual(split["drawings"],[[0]*7200])
        for (name,actions),actual in zip(motors.items(),live["drawings"],strict=True):
            self.assertEqual(actions,actual)
            doc=ET.parse(out/(name+".svg")).getroot()
            self.assertEqual([x.tag.split("}")[-1] for x in doc],["rect","path"])
            self.assertEqual(doc[1].get("d"),paths(actual))
            self.assertGreater(sum(bool(a) for a in actual),100)
        mixed=json.loads((out/"mixed.json").read_bytes())
        result,=session(board,[dict(saved=mixed["state"],frames=[silhouette(frames[1])])])
        self.assertEqual(paths(result["drawings"][0]),ET.parse(out/"fish-rim.svg").getroot()[1].get("d"))
        for r in report["runs"]:
            self.assertGreater(r["intervention"]["changed_commands"],0)
            self.assertEqual(r["intervention"]["outside"],0)
            for s in r["images"].values():
                self.assertGreater(s["learned"],max(s["turned"],s["frozen"],s["shuffled"]))

    def test_polarity(self):
        from pandora.escher_polarity import run
        from pandora.escher_vision import bars
        from escher.strokes import pen
        out=DIR/"drawings"
        self.assertEqual(run(out),json.loads((out/"polarity.json").read_bytes()))
        rows=json.loads((out/"contrast.json").read_bytes())
        a,b=[list(bars(2121,600,True,True,reverse)) for reverse in [False,True]]
        self.assertTrue(all(x==y for (_,x),(_,y) in zip(a,b)))
        for key in ["shared","separate"]:
            saved=json.loads((out/(key+".json")).read_bytes())
            pupil=escher.grow(saved["gene"])
            exam=dict(saved=saved["state"],probes=[p for p,t in a+b],
                      frames=[camera(DIR/"retinas"/"pillbug1.pgm")])
            result,=session(pupil,[exam])
            predictions=list(map(pen,result["tests"]))
            both=sum(predictions[i]==predictions[i+600]==t!=0 for i,(_,t) in enumerate(a))
            self.assertEqual(both,rows[0][key]["both"])
            if key=="separate":
                plan=list(map(pen,result["drawings"][0]))
                self.assertEqual(paths(plan),ET.parse(out/"contrast/pillbug1.svg").getroot()[1].get("d"))
        for r in rows:
            self.assertGreater(r["separate"]["both"],max(r["shared"]["both"],r["scrambled"]["both"]))
