import json
import random
import unittest

from .selective import LAB, train, worker, history, dna


def episode(state, stream, cues):
    return worker(state["gene"],saved=state,episode=dict(stream=stream,cues=cues))


class Selective(unittest.TestCase):
    def setUp(self):
        self.a,self.b = [json.loads((LAB/f"11-{name}.json").read_bytes()) for name in ("AB","BA")]

    def test_refit(self):
        self.assertEqual(train(11,False)["saved"],self.a)
        self.assertEqual(train(11,True)["saved"],self.b)
        self.assertEqual(self.a["reader"]["probes"],self.b["reader"]["probes"])
        self.assertNotEqual(self.a["reader"]["hop"],self.b["reader"]["hop"])

    def test_same_cue_opposite_lessons(self):
        # E1 W1 E0. Two older replies differ despite the same observation stream.
        a,b = [episode(p,[0,4,7,2],["A","B",""]) for p in (self.a,self.b)]
        self.assertEqual(a["saved"]["tiles"],b["saved"]["tiles"])
        self.assertEqual(a["answers"],[[1,0,1],[0,0,0],[1,1,0]])
        self.assertEqual(b["answers"],[[0,0,0],[1,0,1],[1,1,0]])

    def test_shift_and_cold(self):
        stream,answers = history(random.Random(393),20)
        state = episode(self.a,stream[:-1],[])["saved"]
        out = episode(state,[],["A"*i for i in range(20)])
        self.assertEqual(out["answers"],answers[1:]+[[None]*3])
        self.assertEqual(out["saved"],state)
        final = episode(out["saved"],stream[-1:],["A"*i for i in range(20)])
        self.assertEqual(final["answers"],answers)
        self.assertEqual(final["saved"]["reader"],self.a["reader"])

    def test_no_response_without_history(self):
        self.assertEqual(episode(self.a,[0],["","A"])["answers"],[[None]*3]*2)

    def test_invalid_motor(self):
        with self.assertRaises(ValueError):
            dna.grow(dict(self.a["gene"],ports=9))
