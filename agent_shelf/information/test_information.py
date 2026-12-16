import json
import unittest
import numpy as np
from single import HOME, BASIS, CUBE
import score
import controls
import ladder


def saved(file):
    return json.loads((HOME/file).read_text())


class TestContext(unittest.TestCase):
    def test_cube(self):
        np.testing.assert_array_equal(BASIS@BASIS.T,8*np.eye(8))
        a,b,c = np.array(CUBE).T
        self.assertEqual(score.info(a,b),0)
        self.assertEqual(score.info(a^b,a+b),1)
        self.assertEqual(score.info(a^b,2*a+c),0)

    def test_replay(self):
        single = score.one()
        self.assertEqual(saved("report.json"),dict(single=single,mood=score.histories(single["cubes"]),
                         ladder=score.series(),pair=score.joins(single["cubes"])))
        self.assertEqual(saved("controls.json"),controls.replay())

    def test_histories(self):
        rows = saved("report.json")["ladder"]
        for s in ladder.sequences():
            self.assertIn(s[::-1],rows)
            self.assertEqual(len(ladder.messages(s,CUBE[0])),len(s)+1)
            self.assertEqual(rows[s]["length"],rows[s[::-1]]["length"])
        np.testing.assert_allclose(rows[""]["logit"],rows["reset"]["logit"],atol=.001)

    def test_patch(self):
        d = saved("patch1/raw.json")["rows"]
        for k,r in d.items():
            if "self" not in r:
                continue
            self.assertEqual(r["base"]["logit"],r["self"]["logit"])
            for arm,mask in [("first",2),("second",1)]:
                self.assertEqual(r[arm]["donor"],"X"+format(int(k[1:],2)^mask,"02b"))
            self.assertEqual(r["name"]["donor"],"Y"+k[1:])

    def test_message(self):
        r = saved("report.json")["pair"]["routes"]
        self.assertEqual(r["splitSB"]["message"],[2*a+c for a,b,c in CUBE])
        for route in r.values():
            for decoder in ("python","qwen","smol"):
                self.assertLessEqual(route[decoder]["hits"],route["max_xor_hits"])

    def test_strength(self):
        cubes = saved("report.json")["single"]["cubes"]
        smol = np.array([cubes["ABC_"+k]["bits"] for k in "AB"]).T
        for arm in saved("exchange.json").values():
            np.testing.assert_array_equal(np.array(arm["graded_straight"]["output"])>0, smol)

    def test_volume(self):
        for path in ["volume.json","delayed.json","warm.json"]:
            data = saved(path)
            self.assertEqual(set(data),set("0123"))
            for arm in data.values():
                for kind in ("hard","graded"):
                    self.assertEqual(arm[kind+"_straight"],arm[kind+"_two"])
            self.assertEqual(data["0"]["graded_one"]["disagreement_hits"],16)
            self.assertEqual(data["0"]["hard_straight"]["ties"],4)


if __name__=="__main__":
    unittest.main()

