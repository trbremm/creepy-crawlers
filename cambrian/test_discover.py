import unittest

from .discover import learn
from .generation2 import partitions, consumer, verify
from .audit2 import audit


class Discovery(unittest.TestCase):
    def test_change_only_consumer(self):
        for code in (*partitions(),"deliveries"):
            m,_,data = learn(consumer(code,2))
            verify(m)
            self.assertLess(max(map(len,data)),7)
            expected = 3 if code=="deliveries" else 1 if code=="AAAA" else len(set(code))+2
            self.assertEqual(len(m.answers), expected)
            for i,a in enumerate("ABCD"):
                for j,b in enumerate("ABCD"):
                    self.assertEqual(m.state(a)==m.state(b),code=="deliveries" or code[i]==code[j])
            dummy = {(s,c):0 for s in (0,1) for c in "ABCD"}
            result = audit(code,2,m,dummy,data)
            self.assertEqual(result["discovered"]["shortest"],{})

    def test_depth(self):
        for d,expected in [(1,1),(2,12)]:
            m,_,_ = learn(consumer("ABCD",3),d)
            self.assertEqual(len(m.answers),expected)
            self.assertEqual(m("ABC"),d-1)
            self.assertEqual(m("AAC"),0)

    def test_one_alias_moves(self):
        for code in ("AABC","ABAC"):
            m,_,_ = learn(consumer(code,2))
            self.assertEqual(m("ABBB"),int(code=="ABAC"))
            self.assertEqual(m("BBBB"),0)
