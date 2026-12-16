import unittest
import json
import numpy as np
from mendel import question_pruning
from volumes.question_pruning import spare, QuestionSleeper
from .sleep_compare import OUT, restore, quiet


class Questions(unittest.TestCase):
    def test_exact_greedy(self):
        rng = np.random.default_rng(16)
        source = rng.normal(size=(17,6))
        for q in (source.T,rng.normal(size=(5,17))):
            answer = q @ source
            rows = list(range(17))
            while len(rows)>2:
                def error(index):
                    keep = [j for j in rows if j!=index]
                    return np.linalg.norm(answer-q[:,keep] @ source[keep])
                rows.remove(min(rows,key=error))
                np.testing.assert_array_equal(rows,spare(source,q,len(rows)))

    def test_address(self):
        # Same weights, opposite question emphasis.
        source = np.eye(4)
        q = np.diag([1.,2.,3.,4.])
        np.testing.assert_array_equal(spare(source,q,2),[2,3])
        np.testing.assert_array_equal(spare(source,q[:,::-1],2),[0,1])

    def test_resume_learning(self):
        card = question_pruning.write(json.loads((OUT/"late.json").read_bytes())["genome"])
        with self.assertRaises(ValueError):
            question_pruning.grow(dict(card,labels=[1,0]))
        board = question_pruning.grow(card)
        reader,_ = restore(board,OUT/"checkpoints/906_0_288.npz",QuestionSleeper)
        r = quiet(reader,"questions",True)
        r.sense((.04,.01))
        r.ask((.12,0.),np.array([.9,.2]))
        before = r.memory.copy()
        r.advance((np.array([.9,.2]),np.array([.5,.1])))
        self.assertEqual(r.memory.shape,(2,768,48))
        self.assertFalse(np.array_equal(before*.999,r.memory))
