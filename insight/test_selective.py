import subprocess
import sys
import unittest
from . import growth, harvest, selective
from . import load
from pandora.recipe_hive import compose


class SelectiveReaders(unittest.TestCase):
    def test_scheduler_import_without_site_packages(self):
        subprocess.run([sys.executable, "-B", "-S", "-c", "from insight.harvest import harvest"],
                       cwd=selective.ROOT, check=True)

    def test_shift_control(self):
        for goal, ops in selective.OPS.items():
            responses = [selective.probe(p) for p in compose(goal, ops)]
            self.assertEqual(responses.count(selective.TRUTH), 1)
            self.assertEqual(sum(r["append"] == 0 for r in responses), 1)

    def test_sources(self):
        rules = list(harvest.templates(load(growth.GROWN)))
        for goal, (anchors, ports) in selective.DOMAINS.items():
            def bind(sources):
                return harvest.bind(dict(kind="authored", parts=list(ports), sources=sources),rules)
            self.assertEqual(bind(anchors)["goal"], goal)
            for source in anchors:
                self.assertEqual(bind(anchors-{source})["status"],"unmapped")
            all_sources = set.union(*(a for a,_ in selective.DOMAINS.values()))
            self.assertEqual(bind(all_sources)["status"],"ambiguous")

    def test_process_restart(self):
        from pandora.selective import worker
        for goal,cues in (("position",["","A"]), ("relation",["K","M"])):
            state = selective.checkpoint(dict(goal=goal,seed=29))
            def ask(saved,stream,cut=False):
                return worker(saved["gene"],saved=saved,
                    episode=dict(stream=stream,cues=cues,cut=cut))
            first = ask(state,[0,4,7,6])
            after = ask(first["saved"],[5])
            self.assertEqual(after["answers"], [[1,1,1],[1,1,0]])
            self.assertEqual(after,ask(state,[0,4,7,6,5]))
            self.assertEqual(after,ask(after["saved"],[]))
            self.assertEqual(ask(after["saved"],[],True)["answers"],[[None]*3]*2)
