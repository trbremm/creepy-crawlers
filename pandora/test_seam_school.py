import json
import unittest

from .seam_school import LAB, session, partition, batch, dna, sizes, score
from .seam_cases import cases


class ReturnSchool(unittest.TestCase):
    def test_partition_and_camera(self):
        self.assertEqual(len(cases(3)),256)
        for seed in (11,29,47):
            training,test=partition(seed)
            self.assertEqual((len(training),len(test)),(48,16))
            self.assertEqual(len({tuple(row["observations"]) for row in training+test}),64)
            for packet in batch(test):
                self.assertEqual(set(packet),{"observations","count","reset"})

    def test_learning_restart_and_pruning(self):
        gene=dna.write()
        training,test=partition(11)
        lessons=batch(training,True)
        half=session(gene,lessons[:24])
        self.assertEqual(half["changes"],[])
        self.assertEqual(sizes(half["saved"]),[0]*3)
        second=session(gene,lessons[24:],half["saved"])
        whole=session(gene,lessons)
        self.assertEqual(second["saved"],whole["saved"])
        self.assertNotIn("practice",whole["saved"])
        self.assertEqual(len(whole["changes"]),1)
        self.assertTrue(all(x>0 for x in sizes(whole["saved"])))
        control=lessons[:24]*2
        loss=lessons[:24]+batch(training[:24],True,True)
        a=session(gene,control,whole["saved"])["saved"]
        b=session(gene,loss,whole["saved"])["saved"]
        self.assertEqual(a["links"][:2],b["links"][:2])
        self.assertTrue(a["links"][2])
        self.assertFalse(b["links"][2])
        restored=session(gene,lessons,b)["saved"]
        result=session(gene,batch(test),restored)
        self.assertEqual(score(test,result["results"])["whole"],16)

    def test_frozen_wave_and_cut(self):
        for seed in (11,29,47):
            saved=json.loads((LAB/f"state-{seed}.json").read_bytes())
            self.assertEqual(set(saved),{"gene","field","links"})
            self.assertEqual(set(saved["field"]),{"x","v","load"})
            gene=saved["gene"]
            read=dict(observations=[],count=2)
            result=session(gene,[read],saved)
            _,test=partition(seed)
            self.assertEqual(result["results"][0],test[0]["answers"])
            self.assertEqual(session(gene,[read],saved,cut=True)["results"][0],[[None]*3]*2)
            self.assertEqual(result["results"][0][1],
                             session(gene,[dict(read,delay=1)],saved)["results"][0][0])

    def test_switched_recall(self):
        for seed in (11,29,47):
            s=json.loads((LAB/f"joint/wave-{seed}.json").read_bytes())
            _,test=partition(seed)
            for delay in (0,1):
                packet=[dict(e,delay=delay) for e in batch(test)]
                r=session(s["gene"],packet,s)
                recorded=json.loads((LAB/f"joint/trial-{seed}.json").read_bytes())
                i=recorded["loss-again"]
                self.assertEqual(sizes(s),i["links"])
                self.assertEqual(score(test,r["results"])["whole"],16)

    def test_validate(self):
        g=dna.write()
        with self.assertRaises(ValueError):
            dna.grow(dict(g,interval=2))
        with self.assertRaises(ValueError):
            dna.grow(dict(g,answers=[]))
        with self.assertRaises(ValueError):
            dna.grow(dict(g,switch=1))
