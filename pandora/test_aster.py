"""Offline mechanism checks for the Aster deck entry."""
import unittest
from mendel import aster
from .aster import recipe, worker, twins
from .roam import reconnect


class Aster(unittest.TestCase):
    def test_closed_genome(self):
        gene=aster.write()
        self.assertEqual(aster.grow(gene),recipe("aster")[1])
        for bad in ({"normals":[1,1]}, {"heading":1}, {"order":True}, {"rate":float("nan")}):
            with self.assertRaises(ValueError):
                aster.grow(dict(gene,junction={**gene["junction"],**bad}))

    def test_transfer(self):
        name,board=recipe("aster")
        def pulse(i,x):
            return dict(t=i/10,light=20,velocity=[x,0],
                        ports=dict(velocity=[x,0],applied_roll=[.02,0]))
        with worker(name) as run:
            a=run(board,None,[pulse(i,0) for i in range(10)])
            state=a["state"]
            self.assertEqual(state["aster"]["writes"],9)
            # Same recalled forecast before opposed outcomes. The innovation
            # changes sign, while the prediction face receives the same write.
            def faces(x):
                s=run(board,state,[pulse(10,x)])["state"]["aster"]
                return [e[0]+o[0] for e,o in zip(s["even"],s["odd"])],s["even"]
            plus,other=faces(.01)
            minus,opposite=faces(-.01)
            self.assertNotEqual(other,opposite)
            for x,y in zip(plus,minus):
                self.assertAlmostEqual(x,y)
            sample=pulse(0,0)
            del sample["ports"]["applied_roll"]
            b=run(board,reconnect(state),[sample])
            self.assertEqual(b["state"]["aster"]["even"],state["aster"]["even"])
            self.assertEqual(b["rows"][0]["aster"]["pressure"],0)

    def test_no_feedback_recovers_parent(self):
        data=twins([27],steps=30,arms={"silent":{"silent":True},"strong":{}})
        self.assertEqual(data["silent"][0]["path"],data["strong"][0]["path"])
