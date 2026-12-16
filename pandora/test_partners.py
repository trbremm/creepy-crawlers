import json
import math
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory
import unittest

from .partners import example
from .bolt_catalogue import recipe
from .seam_births import worker
from .yang import ROOT, session, yang, CUT, reconnect


class Partners(unittest.TestCase):
    def test_yang(self):
        seq = example()
        b = yang()
        with worker("yang") as run:
            whole = run(b, None, seq, **CUT)
            part = run(b, None, seq[:40], **CUT)
        with worker("yang") as run:
            tail = run(b, part["state"], seq[40:], **CUT)
            self.assertEqual(tail["rows"], whole["rows"][40:])
            self.assertEqual(tail["state"], whole["state"])
            saved = reconnect(whole["state"])
            again = run(b, saved, seq, **CUT)
            def error(result):
                return mean(r["aster"]["error"] for r in result["rows"][1:])
            self.assertLess(error(again), error(whole))
            for cut in ("forecast","silent","drive","motor","freeze"):
                result = run(b, saved, seq, **CUT, **{cut:True})
                if cut == "motor":
                    self.assertTrue(all(r["speed"]==0 for r in result["rows"]))
                elif cut == "freeze":
                    self.assertEqual(result["state"]["aster"]["writes"],49)
                else:
                    self.assertNotEqual([r["heading"] for r in result["rows"]],
                                        [r["heading"] for r in again["rows"]])
            self.assertEqual(again,run(b,saved,seq,**CUT))

    def test_persistence(self):
        rows = [r for r in map(json.loads,(ROOT/"pandora/sprk-first.jsonl").read_bytes().splitlines())
                if r["event"]=="sample"]
        with TemporaryDirectory() as d:
            for key in ("brain","repeat"):
                with session("test",Path(d)) as sense:
                    for r in rows:
                        self.assertEqual(sense(r),r[key])

    def test_yin(self):
        seq = [dict(t=i*.1,light=0,ports={},velocity=[.04,0]) for i in range(20)]
        with worker("effort") as run:
            def responses(key, **cut):
                return run(recipe(key)[1],None,seq,**cut)["rows"]
            fast, base = responses("spark"), responses("effort")
            self.assertEqual(fast[0],base[0])
            self.assertGreater(fast[1]["familiar"],base[1]["familiar"])
            def crossing(rows):
                return next(i for i,r in enumerate(rows) if math.cos(r["heading"])<0)
            self.assertEqual((crossing(fast),crossing(base)),(5,8))
            self.assertEqual(responses("spark",memory=True),responses("effort",memory=True))
