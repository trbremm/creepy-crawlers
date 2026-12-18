import json
import unittest

from .convergence import split, packets, session, exam, dna
from .convergence_trial import replay, FOUNDERS
from .convergence_length import curriculum
from .convergence_report import LAB
from .seam_port import edit_stream


class Convergence(unittest.TestCase):
    def test_partition(self):
        for seed in FOUNDERS:
            training,held=split(seed)
            self.assertEqual(list(map(len,held)),[16,128])
            for train,test in ((training,held),curriculum(seed)):
                rows=train+sum(test,[])
                self.assertEqual(len(rows),len({tuple(r["observations"]) for r in rows}))
                self.assertEqual(sum(r["count"] for r in packets(train,dna.mixed(seed))),960)
                for r in rows:
                    edits=["EW"[e//2]+str(e%2) for e in r["edits"]]
                    self.assertEqual(edit_stream(format(r["start"],"02b"),edits),r["observations"])

    def test_reader(self):
        for seed in (11,101):
            state=json.loads((LAB/f"{seed}-quiet-wave.json").read_bytes())
            report=json.loads((LAB/f"{seed}-quiet-trial.json").read_bytes())
            gene=state["gene"]
            _,held=split(seed)
            self.assertEqual(exam(state,held),report["held"])
            self.assertEqual(exam(state,held,hold=True),report["held_links"])
            cold,results=replay(state,held[1][0])
            self.assertEqual(cold,state)
            self.assertEqual(results,report["restart"]["actual"])
            self.assertEqual(set(cold),{"links","gene","field"})

    def test_no_answer_channel(self):
        examples=split(11)[1][1][:4]
        gene=dna.mixed(11,"quiet","spread")
        live=packets(examples,gene)
        for e in live:
            self.assertNotIn("labels",e)
        result=session(gene,live)
        self.assertTrue(all(v is None for group in result["results"] for r in group for v in r))
        self.assertEqual(result["changes"],[])

    def test_genome(self):
        gene=dna.mixed(11,"quiet","spread")
        with self.assertRaises(ValueError):
            dna.grow(dict(gene,interval=2))
        with self.assertRaises(ValueError):
            dna.grow(dict(gene,strain=dict(gene["strain"],on=0)))
        spread=dna.grow(gene)["brain"]["spread"]
        self.assertEqual(sorted(i for i,_ in spread),list(range(81)))
        self.assertTrue(all(sign in (1,-1) for _,sign in spread))

    def test_long_reader(self):
        for arm in ("switch","quiet"):
            rows=curriculum(11)[1]
            state=json.loads((LAB.parent/f"long/11-{arm}-pupil.json").read_bytes())
            stats=json.loads((LAB.parent/f"long/11-{arm}-report.json").read_bytes())
            self.assertEqual(exam(state,rows),stats["extended"]["scores"])
            self.assertNotIn("practice",state)
