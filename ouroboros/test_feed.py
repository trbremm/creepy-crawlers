from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from .feed import KEEP, Memory, evaluate, lesson, render, sample, step, WORDS
from .feed_pack import build


class Feed(unittest.TestCase):
    def test_programs(self):
        tree = (0,1,(2,1,1))
        self.assertEqual(evaluate(tree),0)
        self.assertEqual(render(tree,WORDS,"prefix"),"( and 1 ( xor 1 1 ) )")
        self.assertEqual(render(tree,WORDS,"postfix"),"( 1 ( 1 1 xor ) and )")
        for i in range(18):
            train, test = sample(i,False),sample(i,True)
            self.assertEqual(sum(train.values()),48)
            self.assertEqual(sum(test.values()),32)
            self.assertFalse(train.keys() & test.keys())

    def test_restart_and_rollover(self):
        import json
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            app = d/"feed.pyz"
            build(app)
            subprocess.check_output([sys.executable,"-I","-B","-S",str(app),tmp])
            one = json.loads((d/"latest.json").read_bytes())
            self.assertEqual(one["stable"]["prior_plus_batch"],one["stable"]["batch_only"])
            two = step(d)
            self.assertEqual(len(two["history"]),2)
            self.assertEqual(two["memory"]["documents"],2)
            exact = Memory()
            for i in (0,1):
                exact.feed(lesson(i))
            self.assertEqual(exact.summary(),two["memory"])
            # Jump to a rebuild boundary in this disposable fixture.
            two["batch"] = KEEP-1
            (d/"latest.json").write_text(json.dumps(two))
            self.assertEqual(step(d)["memory"]["documents"],KEEP//2+1)
