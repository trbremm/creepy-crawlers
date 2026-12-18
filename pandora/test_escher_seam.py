"""Check the cost of seeing and verify a replay without a centre channel."""
import json
import unittest

from .escher_seam import ROOT, SEEDS, exam, offline

HOME=ROOT/"escher/seam"


def pupil(folder,seed):
    return json.loads((folder/f"seed-{seed}.json").read_bytes())


class Seam(unittest.TestCase):
    def test_isolated_change(self):
        for seed in SEEDS:
            a,b=[pupil(folder,seed) for folder in (HOME,HOME/"varied")]
            self.assertEqual(a["gene"],b["gene"])
            for name in ("blind","reader"):
                self.assertEqual(a["saved"][name],b["saved"][name])
            self.assertNotEqual(a["saved"]["eye"],b["saved"]["eye"])

    def test_no_hidden_channel(self):
        data=pupil(HOME/"varied",11)
        # Omit the shutter array entirely. A blind or denied trial must still run.
        examples=exam(1177)
        raw=[dict(a=s["a"],b=s["b"]) for s,*_ in examples]
        result,=offline(data["gene"],[dict(saved=data["saved"],scenes=raw,controls=["blind","denied"])])
        for mode,records in result["records"].items():
            for record,(_,kind,_,ends,_) in zip(records,examples,strict=True):
                first,sample,last=record
                self.assertIsNone(sample)
                self.assertEqual(first,last)
                if kind in ("line","twin"):
                    self.assertEqual(first,ends[0]+(5 if mode=="denied" else 0))

    def test_cost(self):
        for name in ("results","fresh"):
            table=json.loads((HOME/f"varied/{name}.json").read_bytes())
            def count(group,field):
                return sum(item[field] for item in group.values())
            for r in table["runs"]:
                self.assertEqual(count(r["intact"],"correct"),400)
                self.assertEqual(r["blind"]["twin"]["ink"],80)
                self.assertEqual(count(r["intact"],"requests"),count(r["intact"],"samples"))
                self.assertLess(count(r["intact"],"samples"),count(table["one_end"],"samples"))
                self.assertGreaterEqual(count(r["intact"],"samples"),count(table["reference"],"samples"))
                self.assertLess(count(r["stale"],"correct"),400)


if __name__=="__main__":
    unittest.main()
