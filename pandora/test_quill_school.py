import unittest

from mendel import quill
from .quill_school import PLAN, call, room


class QuillSchool(unittest.TestCase):
    def test_genome(self):
        card = quill.school()
        card["contact"]["delay"] = 0
        with self.assertRaises(ValueError):
            quill.develop(card)

    def test_what_the_planner_sees(self):
        history = [dict(input=0, observed=False), dict(input=7, observed=True)]
        first = call(PLAN, history)
        history[-1]["observed"] = False
        self.assertNotEqual(first["next"], call(PLAN, history)["next"])

    def test_pending_contact_survives_restart(self):
        args = (quill.school(), 5123, 0, [0, 0], [0, 7])
        result = room(*args, train=True)
        self.assertEqual(result, room(*args, train=True, restart=False))
        self.assertLess(result["links"][0], 0)
        self.assertEqual(result["links"], room(*args, train=True)["links"])
        self.assertEqual(room(*args)["links"], [0, 0])

    def test_mirror_and_cut(self):
        def probe(mirror, memory, blind=False):
            return room(quill.school(), 8101, mirror, memory, [0, 7], blind=blind)["rows"]
        memory = [-.97,.97]
        self.assertEqual(probe(0,memory), probe(1,memory[::-1]))
        self.assertEqual(probe(0,memory,True),probe(0,[0,0]))
        self.assertNotEqual(probe(0,memory),probe(0,memory[::-1]))
