import json
import unittest
from .retention import (HERE, NAMES, PAIRS, cases, census, edit,
                        experiment, extend, join, program, read)


class Retention(unittest.TestCase):
    def test_edit(self):
        for u,v in PAIRS:
            packet = join(u,v)
            self.assertEqual(join(*packet),(u,v))
            self.assertEqual(join(*edit(packet,"physical")),(1-u,1-v))
            self.assertEqual(join(*edit(packet,"flip")),(1-u,v))
            self.assertEqual(join(*edit(packet,"reset")),(0,v))
        self.assertEqual(census(),dict(maps=256,difference=84,difference_and_reset=24,
                                       both=24,exposed=8,local=8,exposed_local=0))

    def test_replay(self):
        report = experiment()
        self.assertEqual(json.loads(json.dumps(report)),json.loads((HERE/"retention.json").read_text()))
        previous = json.loads((HERE/"report.json").read_text())
        for group,r in report["groups"].items():
            old = previous["groups"][group]["arms"]
            for key,source in (("isolated","isolated"),("last","review"),("shared","shared")):
                score = r["scores"][key]
                self.assertEqual(score["joint"],old[source]["correct"])
                self.assertEqual(score["oracle"],old[source]["ceiling"])
            a,b = r["same_world"]
            self.assertEqual(dict(a["scene"]),dict(b["scene"]))
            self.assertEqual(a["answers"][:3],b["answers"][:3])
            self.assertNotEqual(a["answers"][3:],b["answers"][3:])
            for name, result in r["extension"].items():
                decoded = [result["codebook"][i] for i in result["ids"]]
                expected = [extend(group,s,duplicate=name=="duplicate") for _,s in cases(group)]
                self.assertEqual(decoded,expected)
                self.assertTrue(all(i < 2**result["bits"] for i in result["ids"]))
            self.assertEqual(r["extension"]["placed"]["classes"],[8,5,4][NAMES.index(group)])
            self.assertEqual(r["extension"]["duplicate"]["classes"],[4,3,3][NAMES.index(group)])
            self.assertEqual(r["extension"]["duplicate"]["correct"],old["isolated"]["correct"])

    def test_frozen_join(self):
        import torch
        from transformer_shelf.radial import radial
        torch.set_num_threads(1)
        for seed in (11,29,47):
            selector = radial("branch",seed)
            def xor(u,v):
                return int(selector.bits(torch.tensor([[u,v,1-v]])).item())
            for group in NAMES:
                for bits,scene in cases(group):
                    original = read(group,scene,program())
                    self.assertEqual(join(*join(*original,xor),xor),original)
                    packet = extend(group,scene,xor)
                    self.assertEqual(packet[:2],original)
                    self.assertEqual(packet,extend(group,scene))
