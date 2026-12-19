import json
import unittest
from .seebug_truth import ROOT, dna, initial, encounter, responses, outcome_twins


def read(name):
    return json.loads((ROOT/(name+".json")).read_bytes())


class Truth(unittest.TestCase):
    def test_reject_answer_in_gene(self):
        gene=dna.inquiry(29,"guard")
        gene["inquiry"]["answer"]=[1,0,1]
        with self.assertRaises(ValueError):
            dna.grow(gene)

    def test_familiarity_and_evidence(self):
        data=read("witness")
        learn=data["learn"]
        self.assertTrue(all(e["real"] for e in learn["warm"]))
        trial=learn["cases"]["changed"]
        first=trial["events"][:3]
        self.assertTrue(all(e["decision"]["confidence"]>.95 for e in first))
        self.assertEqual(first[-1]["decision"]["misses"],3)
        self.assertEqual(first[-1]["decision"]["successes"],8)
        self.assertEqual(trial["after"],[[[1,0,0]],[[0,1,1]]])
        for control in ("stable","burst","zero"):
            self.assertEqual(learn["cases"][control]["after"],learn["before"])
        for arm in ("observe","prior"):
            self.assertEqual(data[arm]["cases"]["changed"]["after"],learn["before"])
        fake=learn["cases"]["deceptive"]["events"]
        self.assertTrue(outcome_twins(trial["events"],fake))
        self.assertNotEqual(trial["events"][-1]["real"],fake[-1]["real"])

    def test_forced_attempt_isolation(self):
        state=initial("changed","guard")
        warm,_=encounter(state,"stable",0,8)
        doubtful,_=encounter(warm,"changed",0,3)
        after,events=encounter(doubtful,"changed",3,1)
        self.assertTrue(events[0]["decision"]["testing"])
        self.assertEqual(doubtful["reader"],after["reader"])
        self.assertEqual(doubtful["law"],after["law"])
        self.assertNotEqual(doubtful["trials"],after["trials"])

    def test_guard_controls(self):
        records=read("guard/comparison")
        for suffix in ("","-new"):
            for name in ("silent","noise"):
                self.assertFalse(records[name+suffix]["guard"]["writes"])
            for name in ("weak","changed"):
                row=records[name+suffix]["guard"]
                self.assertEqual(len(row["walk"]),4)
                for event in row["writes"]:
                    self.assertGreaterEqual(event["decision"]["wins"],2)

    def test_reader_owns_frozen_answer(self):
        state=read("guard/weak")
        before=responses(state,[[0,4,4],[0,3,3]])
        bare=dict(state)
        bare.pop("trials")
        self.assertEqual(before,responses(bare,[[0,4,4],[0,3,3]]))

    def test_candidate_evidence(self):
        cases=read("paths")
        self.assertEqual(len(cases),16)
        for row in cases:
            self.assertTrue(all(e["real"] for e in row["prefix"]))
            self.assertNotEqual(row["old"],row["new"])
            first=row["changed"]["events"][:3]
            self.assertTrue(all(e["reply"]==row["old"] and e["confidence"]>.9
                                and not e["feedback"] for e in first))
            self.assertEqual(row["changed"]["answers"],row["expected"])
            for case in ("burst","zero","scout"):
                self.assertEqual(row[case]["answers"][0],row["old"])
                self.assertTrue(row[case]["same_k"])
            writes=[e["decision"] for e in row["changed"]["events"]
                    if (e["decision"] or {}).get("write")]
            self.assertEqual(len(writes),1)
            self.assertGreaterEqual(writes[0]["wins"],2)
            self.assertTrue(row["changed"]["same_k"])

    def test_transfer_is_not_a_saved_reply(self):
        for name in ("weak","changed","noise","silent"):
            state=read("transfer/"+name)
            self.assertEqual(state["gene"]["inquiry"]["mode"],"search")
            restored=dict(state)
            restored.pop("trials")
            streams=[[0,4,4],[0,3,3],[0,1,4],[4,5,0,4]]
            self.assertEqual(responses(state,streams),responses(restored,streams))

    def test_reset_after_writes(self):
        rows=read("stability")
        self.assertEqual(len(rows),32)
        for before,after in zip(rows[::2],rows[1::2]):
            self.assertEqual(before["stream"],after["stream"])
            self.assertEqual(before["log"][:before["write"]],after["log"][:after["write"]])
            self.assertTrue(after["retained"])
        renewed=read("renew/comparison")
        self.assertEqual(len(renewed["changed"]["walk"]),4)
        self.assertFalse(renewed["noise"]["writes"])
        self.assertFalse(renewed["silent"]["writes"])
