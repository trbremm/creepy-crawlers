import json
import unittest
from .bug_consequence import LAB, worker, world, learn, practice, birth, dna, check_restart


class Consequence(unittest.TestCase):
    def test_one_bit_changes_only_question_learning(self):
        old=birth(11)
        with worker(old) as c:
            initial=c(save=True)
            self.assertFalse(any(sum(initial["reader"]["keys"],[])))
            learn(c,list(practice(11,24)))
            saved=c(save=True)
            self.assertEqual(saved["tiles"],[])
            self.assertEqual(initial["reader"]["probes"],saved["reader"]["probes"])
            self.assertNotEqual(initial["reader"]["keys"],saved["reader"]["keys"])

    def test_opposite_credit_on_same_recall(self):
        states=[]
        for bit in (0,1):
            with worker(birth(11)) as c:
                answer=c(practice=[0,4,0,1],cue="K")
                c(bit=bit)
                states.append((answer,c(save=True)["reader"]["keys"]))
        self.assertEqual(states[0][0],states[1][0])
        self.assertEqual(states[0][1][0],[-x for x in states[1][1][0]])
        self.assertTrue(any(states[0][1][0]))
        self.assertFalse(any(states[0][1][1]))

    def test_physical_restart(self):
        state=json.loads((LAB/"11-ordinary.json").read_bytes())
        scene=dict(world(11,8),cue="K")
        with worker(state) as c:
            whole=c(arena=scene)["trace"]
            check_restart(state,c,scene,whole)
            original=c(arena=dict(scene,arm="original"))["trace"]
            self.assertEqual(original,c(arena=dict(scene,arm="memoryCut"))["trace"])
            self.assertNotEqual(original[-1]["head"],whole[-1]["head"])
            self.assertNotEqual(original[-1]["eye"],whole[-1]["eye"])

    def test_genome_rejects_answer(self):
        gene=dna.seebug(11)
        gene["insect"]["answer"]=0
        with self.assertRaises(ValueError):
            dna.grow(gene)
