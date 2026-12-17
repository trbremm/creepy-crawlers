from unittest import TestCase
from unittest.mock import patch

from . import spark_ii

from .seam_births import worker
from .spark_ii import gene


def packet(i):
    return dict(t=i*.1, light=25+i%2, velocity=[0,0],
                ports=dict(velocity=[0,0], applied_roll=[.02,0], accelerometer=[0,0,1]))


class SparkII(TestCase):
    def test_saved_request_and_genome(self):
        # Check the real replay preflight, including shared sources such as
        # voice.mjs. Leave the 45 full simulations to the offline audit.
        class StartTrial(Exception):
            pass

        folder = spark_ii.ROOT / "frankenbolt-spark-ii" / "paired"
        with patch.object(spark_ii, "run", side_effect=StartTrial):
            with self.assertRaises(StartTrial):
                spark_ii.verify(folder)

    def test_isolation(self):
        card = gene.write()
        board = gene.grow(card)
        card["inquiry"]["directions"] = 2
        with self.assertRaises(ValueError):
            gene.grow(card)
        samples = [packet(i) for i in range(16)]
        with worker("spark_adaptive") as call:
            old = call(gene.spark_episodic.spark_adaptive.grow(card["parent"]["parent"]), None, samples)
        with worker("spark_ii") as call:
            neutral = call(board, None, samples, bypass=True)
            for x in neutral["rows"]:
                x.pop("inquiry")
            self.assertEqual(old["rows"], neutral["rows"])
            frozen = call(board, None, samples, noWrite=True)
            self.assertFalse(frozen["state"]["inquiry"]["sites"])
            learned = call(board, None, samples)
            self.assertTrue(learned["state"]["inquiry"]["sites"])
            self.assertTrue(any(r["inquiry"]["pressure"] > 0 for r in learned["rows"]))
            resumed = call(board, learned["state"], [packet(16)])
            whole = call(board, None, samples+[packet(16)])
            self.assertEqual(resumed["state"], whole["state"])
            self.assertEqual(resumed["rows"][0], whole["rows"][-1])
        self.assertEqual(old["attempts"], 0)
