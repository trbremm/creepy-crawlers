import json
import unittest

from .meaning import LAB, SILENCE, fit, singles
from .test_selective import episode


class Meaning(unittest.TestCase):
    def setUp(self):
        self.p,self.other=[json.loads((LAB/f"11-{arm}.json").read_bytes())
                           for arm in ("ordinary","reverse")]

    def test_refit_and_transfer(self):
        self.assertEqual(fit(11,basis="even"),self.p)
        self.assertEqual(singles(self.p),[48,16])
        self.assertEqual(singles(fit(11,basis="full")),[48,12])

    def test_exchange_keys_only(self):
        a,b=[episode(p,[0,4,7,6],list("KMPR")) for p in (self.p,self.other)]
        self.assertEqual(a["saved"]["tiles"],b["saved"]["tiles"])
        self.assertEqual(a["answers"],[[1,0,1],[1,1,0],[1,1,0],[1,0,1]])
        self.assertEqual(b["answers"],[a["answers"][j] for j in (1,0,3,2)])
        a["saved"]["reader"]["keys"]=b["saved"]["reader"]["keys"]
        self.assertEqual(episode(a["saved"],[],list("KMPR")),b)

    def test_append_and_absence(self):
        a=episode(self.p,[0,4,7,6],["K","M"])
        b=episode(a["saved"],[5],["K","M"])
        self.assertEqual(b["answers"],[[1,1,1],[1,1,0]])
        self.assertNotEqual(b["answers"][0],a["answers"][0])
        self.assertEqual(episode(self.p,[0,0,1,0],["K","M"])["answers"],
                         [SILENCE,[0,0,0]])

    def test_same_suffix_and_timing(self):
        for start,end,expected in [(2,6,[0,1,0]),(4,7,[1,0,1])]:
            result=episode(self.p,[start,end]+[6]*20,["K","M","K"])
            self.assertEqual(result["answers"],[expected,[1,1,0],expected])
            self.assertEqual(episode(result["saved"],[],["K","M","K"]),result)
