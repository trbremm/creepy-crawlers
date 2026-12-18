"""Boundaries between research, suggested comparisons and project changes."""
import unittest
from copy import deepcopy

from .relations import connect, decision, pulse, verify


def group(name, *members):
    return dict(id=name, members=list(members), question="Which side moves after the push?",
                check="Reverse the push and repeat the trial.")


def body(*groups):
    return dict(kind="research-body", layers=["studies","contacts","comparisons"],
                version=1, groups=list(groups))


def studies():
    return {k:dict(related=[]) for k in "abcd"}


class Research(unittest.TestCase):
    def test_islands(self):
        layout = body(group("one","a","b"),group("two","c","d"))
        with self.assertRaisesRegex(ValueError, "isolated"):
            connect(studies(),layout)
        layout["groups"].append(group("join","b","c"))
        genes = studies()
        connect(genes,layout)
        self.assertEqual(genes["b"]["related"], ["a","c"])
        self.assertEqual(pulse(layout,"a","join"), {"a","b"})
        self.assertEqual(pulse(layout,"d","join"), {"c","d"})
        layout["groups"].reverse()
        self.assertEqual(pulse(layout,"d"), set(genes))

    def test_invalid(self):
        good = group("one",*"abcd")
        for bad in [dict(members=["a","a"]),dict(members=["a","x"]),
                    dict(members=["a","b"]),dict(question="TODO"),dict(check=good["question"]),
                    dict(script="run"),dict(id="../escape")]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                connect(studies(),body(good|bad))
        with self.assertRaises(ValueError):
            connect(studies(),body(good,deepcopy(good)))
        with self.assertRaises(ValueError):
            connect(studies(),body(good)|dict(layers=["contacts","studies","comparisons"]))


class Decisions(unittest.TestCase):
    def setUp(self):
        self.file = "librarian/decisions/demo.json"
        self.work = {"log/one.md","pandora/tool.py","oppenheimer/memory/demo.json","docs/test.html"}
        self.targets = {"baseline":[]}
        self.row = dict(kind="challenge",target="baseline",paths=sorted(self.work),
                        because="A changed input can leave the same output.",
                        check="Swap one address and repeat the original trial.")

    def test_must_cover_all_levels(self):
        paths = self.work | {self.file}
        self.assertEqual(verify(paths,set(),self.targets,lambda _:self.row),4)
        for missing in self.work:
            with self.assertRaisesRegex(ValueError, "decision"):
                verify(paths,set(),self.targets,lambda _:self.row|dict(paths=sorted(self.work-{missing})))
        with self.assertRaisesRegex(ValueError,"historical"):
            verify(paths,{self.file},self.targets,lambda _:self.row)
        with self.assertRaisesRegex(ValueError,"decision"):
            verify(self.work,set(),self.targets,lambda _:self.row)

    def test_token_link_cannot_pass(self):
        for bad in [dict(kind="random"),dict(target="missing"),dict(because="same"),
                    dict(check="TODO add some details later"),dict(paths=[]),
                    dict(paths=["experiments/baseline.json"])]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                decision(self.row|bad,self.work|{"experiments/baseline.json"},self.targets)
