import copy
import unittest
from .dream_search import dream_search, offline, FAMILY, SCHOOL, actions


class Search(unittest.TestCase):
    def setUp(self):
        self.b=dream_search.grow(dream_search.write(11))
        self.start,=offline(self.b,[dict(rows=[list(map(int,r)) for r in SCHOOL])])

    def test_contract(self):
        bad=copy.deepcopy(self.b)
        bad["search"]["prior"]=2
        with self.assertRaises(ValueError):
            offline(bad,[])
        with self.assertRaises(AssertionError):
            offline(self.b,[dict(rooms=FAMILY)])

    def test_twin(self):
        def probe(w,cut):
            return dict(saved=self.start,budget=6,rooms=w,cut=cut)
        a,b,c,d=offline(self.b,[probe([r]*4,cut) for cut in ({},{"silent":True})
                                  for r in ("111","010")],True)
        self.assertEqual(actions(a)[:4],actions(b)[:4])
        self.assertNotEqual(actions(a)[4:],actions(b)[4:])
        self.assertEqual(actions(c),actions(d))
        self.assertEqual(a["saved"]["links"],self.start["links"])
        self.assertEqual(b["saved"]["links"],self.start["links"])
        self.assertEqual([x["error"] for x in a["log"]],[0]*6)
        self.assertEqual([x["error"] for x in b["log"]],[1]*6)

    def test_no_hidden_evidence(self):
        # Even with four taps in every room, identity-sensitive causes
        # can disagree on a novel physical subset with the same width.
        run,=offline(self.b,[dict(saved=self.start,budget=12,rooms=FAMILY)],True)
        qs=[dict(i=0,keys=[0,1]),dict(i=0,keys=[2,3])]
        self.assertEqual(offline(self.b,[dict(saved=run["saved"],questions=qs)]),[[1,1]])

    def test_self_school(self):
        from .dream_transfer import LATE
        pilot=dict(saved=self.start,episodes=[LATE],cut={"rate":True})
        experience,=offline(self.b,[pilot],"transfer")
        # A fresh body inherits only six updates from actually sensed replies.
        expected=copy.deepcopy(self.start)
        errors=[0]*4
        for a in experience["logs"][0]:
            i,k=a["i"],len(a["keys"])-2
            expected["links"][k][errors[i]][a["error"]]+=1
            errors[i]=a["error"]
        self.assertEqual(expected,experience["saved"])
