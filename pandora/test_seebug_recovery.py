import json
import unittest
from .seebug_recovery import old,train,practice,dna,worker,rotate,targets
from .recovery_followup import LAB
from .retrofit import compare


class Recovery(unittest.TestCase):
    def setUp(self):
        self.report=json.loads((LAB/"comparison.json").read_bytes())
        self.gauge=self.report["gauge"]

    def state(self,seed,mode="adaptive"):
        return dict(old(seed),gene=dna.recovery(seed,mode),gauge=self.gauge)

    def test_release_restart(self):
        rows=list(practice(4911,32))
        state=self.state(11)
        end,events,gates,_=train(state,rows)
        self.assertEqual([(e["index"],e["cue"],e["active"]) for e in events],
                         [(7,"M",True),(18,"M",False)])
        half=train(state,rows[:8])[0]
        self.assertEqual(half["regulators"][1]["active"],True)
        self.assertEqual(train(half,rows[8:])[0],end)
        # Check the immediate intervention. Later M scans consume a
        # different number of shared random draws before K practices.
        other=train(self.state(11,"severed"),rows[:8])[0]
        self.assertEqual(other["randomState"],half["randomState"])
        self.assertEqual(other["reader"]["keys"][0],half["reader"]["keys"][0])
        self.assertNotEqual(other["reader"]["keys"][1],half["reader"]["keys"][1])
        self.assertNotEqual(train(self.state(11,"severed"),rows)[0]["randomState"],
                            end["randomState"])
        self.assertEqual(sum(gates),sum(rotate(rows,gates)))

    def test_feedback_drives_timing(self):
        rows=list(practice(32503,40))
        state=self.state(47)
        self.assertFalse(any(train(state,rows)[2]))
        self.assertTrue(any(train(state,rows,switch=0)[2]))
        with worker(state) as c:
            stream,cue=rows[0]
            self.assertEqual(c(practice=stream,cue=cue),targets(stream,cue,True)[0])
        self.assertFalse(any(train(state,rows,drops=(0,))[2]))

    def test_frozen_arms(self):
        for name,arms in self.report["cases"].items():
            live=arms["adaptive"]
            self.assertEqual(sum(t["hit"] for t in live["walk"]),4)
            self.assertFalse(any(r["active"] for r in json.loads(
                (LAB/f"{name}.json").read_bytes())["regulators"]))
            if "rotate" in arms:
                self.assertEqual(arms["rotate"]["capped"],live["capped"])
                self.assertGreater(sum(live["fresh"]),sum(arms["rotate"]["fresh"]))

    def test_incomplete_pairs(self):
        with self.assertRaises(ValueError):
            compare({"A":True},{"B":True})
        with self.assertRaises(ValueError):
            compare({"A":True},{"A":None})

    def test_reject_injected_time(self):
        gene=dna.recovery(11)
        gene["recovery"]["start"]=8
        with self.assertRaises(ValueError):
            dna.grow(gene)
