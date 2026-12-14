import unittest

from .boards import BASE, poll, read, permit, transact
from .inquiry import Scientist
from .replay import BLIND, NAIVE, LOCAL, teacher
from .second import boundary


class ShelfTests(unittest.TestCase):
    def test_adapter(self):
        for words in ("A B add", "A total B union", "A B", "B total"):
            with self.assertRaises(ValueError):
                poll(words, 2)
        with self.assertRaises(ValueError):
            poll(BLIND, 3, BASE)

    def test_agreement_required(self):
        board = poll(BLIND, 1)
        with self.assertRaises(ValueError):
            read(board, [1], [-1], [0])
        with self.assertRaises(ValueError):
            read(board, [1], [1])
        self.assertEqual(read(board, [-1], [-1], [-1]), -1)

    def test_balanced_pair(self):
        b = poll(BLIND, 3)
        a = (1,-1,0)
        self.assertEqual(read(b,a,(1,0,-1),(0,0,0)), -1)
        self.assertEqual(read(b,a,(0,-1,1),(0,0,0)), 1)

    def test_three_answers(self):
        for words, expected in zip((BLIND, NAIVE, LOCAL), (-1,0,1)):
            self.assertEqual(read(poll(words,3), (0,0,1),(0,0,1),(-1,-1,0)),expected)

    def test_delayed_cancel(self):
        for actor in (1,2):
            b = permit()
            first = transact(b,"claim",actor)["token"]
            transact(b,"cancel",actor,first)
            new = transact(b,"claim",actor)["token"]
            self.assertEqual(transact(b,"cancel",actor,first)["owner"],actor)
            self.assertEqual(transact(b,"cancel",3-actor,new)["owner"],actor)
            self.assertEqual(transact(b,"cancel",actor,new)["owner"],0)

    def test_reset_counterexample(self):
        self.assertEqual(boundary()["after_stale"]["owner"],0)

    def test_diagnosis(self):
        s = Scientist(("x","y"))
        rows = {"same":dict(x=0,y=0), "a":dict(x=0,y=1), "b":dict(x=1,y=0)}
        self.assertEqual(s.choose(rows,dict(same=0,a=3,b=1)), "b")
        self.assertEqual(s.observe(rows["b"], 2), ())
        self.assertIsNone(s.choose(rows, {}))
        self.assertEqual([len(v) for v in teacher()["guided"].values()], [2]*4)
