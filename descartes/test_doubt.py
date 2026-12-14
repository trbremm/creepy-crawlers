"""Run python -m unittest descartes.test_doubt from the lab root."""
from itertools import product
import unittest
import numpy as np
from .belief import confidence
from .reader import features
from .gate import Policy, gate
from .questions import fresh, plans, trial
from .sustained import load
from .tracking import worlds


class Doubt(unittest.TestCase):
    def test_exact_posterior(self):
        for m in load("beliefs").values():
            p, h = np.array(m["table"]), m["hazard"]
            a = np.array([[0,1,1,2,3,1,0,2]])
            y = np.array([[0,0,1,0,0,1,1,0]])
            ids = features(a,y)[0]
            total = np.zeros(2)
            for path in product((0,1), repeat=len(ids)):
                prob = .5
                for t,z in enumerate(path):
                    prob *= p[z,ids[t]]
                    if t:
                        prob *= 1-h if z == path[t-1] else h
                total[path[-1]] += prob
            self.assertAlmostEqual(confidence(m,a,y)[0,-1],total[1]/total.sum())

    def test_local_effect(self):
        data = fresh(20261224)
        a = data[0][:,0]
        rows = np.arange(len(a))
        idx = rows[:,None], data[-2][:,None]+np.arange(8)
        for k,m in load("beliefs").items():
            _, _, views = trial(m,data,"switch","random")
            old = views[data[-1],rows]
            previous = confidence(m,a,old)[idx[0],idx[1]-1]
            obs = features(a,old)[idx]
            no, yes = np.array(m["table"])[:,obs]
            def update(h):
                prior = h+(1-2*h)*previous
                return prior*yes/(prior*yes+(1-prior)*no)
            extra = load("timing_weights")[k]
            diff = update(extra["fast"]["hazard"])-update(extra["slow"]["hazard"])
            self.assertTrue(np.all(np.sign(diff)==np.sign(.5-previous)))
            self.assertTrue(diff.min()<0<diff.max())

    def test_live_and_prefix(self):
        data = [x[:16] for x in worlds()]
        for k,m in load("beliefs").items():
            def observe(inputs):
                return trial(m, inputs, "switch", "learned", plans(m),
                             controller=Policy(gate(load("sustained")[k]["level"])))
            calls, a, views = observe(data)
            prefix = [v[...,:63] for v in data[:3]]+data[3:]
            for x,y in zip((calls,a,views),observe(prefix)):
                np.testing.assert_array_equal(x[...,:63],y)
            flipped = observe(data[:-1]+[1-data[-1]])
            np.testing.assert_array_equal(a,flipped[1])
            np.testing.assert_array_equal(views[::-1],flipped[2])
            np.testing.assert_array_equal(np.array([0,2,1,3])[calls],flipped[0])
            self.assertEqual("".join(".LR?"[i] for i in calls[0,57:98]),
                             load("timing")[k]["matched"]["first"]["switch"])


if __name__ == "__main__":
    unittest.main()
