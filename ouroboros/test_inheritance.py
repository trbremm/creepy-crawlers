"""Regression and controls for the inherited contact reader."""
import unittest
from .inheritance import balanced, cases, dna, extend, infer, school, tokens


class Genome(unittest.TestCase):
    def setUp(self):
        names=sorted({w for row in school() for w in tokens(row)}|{"beside","a","under"})
        self.ids=dict(zip(names,range(len(names))))
        self.encode=lambda s:[self.ids[w] for w in tokens(s)]
        self.rows=list(map(self.encode,school()))
        self.cards=list(infer(self.rows))

    def test_limit(self):
        self.assertEqual(len(self.rows),28)
        self.assertEqual(len(self.cards),2)
        left,right=self.cards
        self.assertEqual(dict(left,direction=-1),right)
        self.assertEqual(left["inlet"],self.ids["the"])
        self.assertEqual(left["veto"],self.ids["near"])
        self.assertEqual(set(left["pair"]),{self.ids["never"],self.ids["always"]})
        self.assertFalse(any(c in self.ids for c in ("moth","fish","bird")))

    def test_mendel(self):
        left=self.cards[0]
        self.assertEqual(left,dna.recover(dna.grow(left)))
        for bad in [dict(left,answer=1),dict(left,inlet=True),dict(left,direction=0),
                    dict(left,extra={"veto":left["inlet"]}),dict(left,layers=99)]:
            with self.assertRaises(ValueError):
                dna.grow(bad)

    def test_repair(self):
        old=self.cards[0]
        self.assertEqual(extend(old,self.rows),old)
        self.assertFalse(balanced(old,self.encode("the rat beside the cat never sleeps")))
        more=["the rat beside the cat never sleeps","the bat beside the bee always moves"]
        new=extend(old,self.rows+list(map(self.encode,more)))
        self.assertEqual(new["extra"],{"veto":self.ids["beside"]})
        self.assertFalse(balanced(new,self.encode("the rat under the cat never sleeps")))
        with self.assertRaises(ValueError):
            extend(old,self.rows+list(map(self.encode,["a rat never sleeps"]+more)))

    def test_evidence(self):
        import json
        from pathlib import Path
        evidence=[json.loads(line) for line in Path(__file__).with_name("inheritance.jsonl").read_text().splitlines()]
        self.assertEqual([r["seed"] for r in evidence],[127,131,137])
        for row in evidence:
            scores=row["scores"]
            self.assertEqual(sum(r["n"] for r in scores.values()),len(list(cases())))
            self.assertEqual(scores["beside"]["expanded"],12)
            self.assertEqual(scores["under"]["expanded"],2)
            self.assertEqual(scores["single"]["expanded"],4)
            self.assertEqual(scores["mixed"]["reverse"],124)
    def test_no_discovery_at_read_time(self):
        from pathlib import Path
        from unittest.mock import patch
        from . import inheritance
        with patch.object(inheritance,"school",side_effect=AssertionError("school leaked")):
            path=Path(__file__).with_name("english_card.json")
            answer=inheritance.example("A fox beside the fish never swims.","fox",source=path)
            self.assertEqual(answer,dict(intact="never",hold="unresolved",inhibition="unresolved"))
