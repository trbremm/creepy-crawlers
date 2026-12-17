import json
from types import SimpleNamespace
import unittest

from chomsky.grammar import Grammar
from chomsky.language import LANG, lex, lower, execute, compare
from pandora import chomsky_school as school
from mendel import chomsky


def compile_formal(source, types=None):
    tokens = lex(source)
    result = LANG.parse([t[0] for t in tokens])
    return lower(result["tree"], tokens, types)


class Compiler(unittest.TestCase):
    def test_nullable_and_follow(self):
        g = Grammar([["s", "xs", "end"], ["xs", "x", "xs"], ["xs"]])
        self.assertEqual(g.report()["nullable"], ["xs"])
        self.assertEqual(g.first["s"], {"x", "end"})
        self.assertEqual(g.follow["xs"], {"end"})
        samples = [["end"], ["x", "x", "end"], ["x"]]
        for words, got in zip(samples, school.parse_with_pupil(g, samples, 11, True), strict=True):
            expected = g.parse(words)
            self.assertEqual(got["ok"], expected["ok"])
            self.assertEqual(got.get("tree"), expected.get("tree"))

    def test_conflict(self):
        g = Grammar([["s", "s", "or", "s"], ["s", "a"]])
        self.assertEqual(g.conflicts[0]["token"], "or")
        with self.assertRaises(ValueError):
            school.lessons(11, g)
        self.assertEqual(len(Grammar([["s", "x"], ["s", "y"], ["x", "a"], ["y", "a"]]).conflicts), 1)
        for rules in ([], [["s", "$"]], [["s", 2]], [["@start"]]):
            with self.assertRaises(ValueError):
                Grammar(rules)

    def test_types_and_scope(self):
        ir = compile_formal("let x = 1 in let x = x == 1 in x & true")
        self.assertTrue(execute(ir, {}))
        self.assertEqual(ir["inputs"], [])
        with self.assertRaisesRegex(ValueError, "Unbound"):
            compile_formal("let x = x in true", {})
        with self.assertRaisesRegex(ValueError, "Type mismatch"):
            compile_formal("!1")
        with self.assertRaisesRegex(ValueError, "Type mismatch"):
            compile_formal("true == 1")
        with self.assertRaisesRegex(ValueError, "offset 1"):
            lex("a; b")
        with self.assertRaises(ValueError):
            lower([13, 0], lex("x"))

    def test_precedence_and_meaning(self):
        self.assertTrue(compare(compile_formal("a -> b -> c"),
                                compile_formal("!a | !b | c"))["equivalent"])
        result = compare(compile_formal("a | b & c"), compile_formal("(a | b) & c"))
        self.assertEqual(result["witness"], dict(a=True, b=False, c=False))
        self.assertNotEqual(result["left"], result["right"])

    def test_live_compiler(self):
        opts = SimpleNamespace(grammar=None, analyze=False, formal=False, trace=True,
                               seed=11, env='{"x": 3}', source="let a = x == 3 in !a", compare=None)
        result = school.bench(opts)["parses"][0]
        self.assertFalse(result["value"])
        self.assertEqual(result["syntax"], ["let", "a", ["==", "x", "3"], ["!", "a"]])
        self.assertEqual(result["trace"][-1][-1], "accept")
        opts.source = "x & )"
        result = school.bench(opts)["parses"][0]
        self.assertEqual(result["offset"], 4)
        self.assertIn("id", result["expected"])

    def test_genome_and_exam_separation(self):
        board = chomsky.grow(chomsky.write())
        self.assertEqual(set(school.instrument()), {"end", "edges", "rules"})
        self.assertEqual(len(school.lessons(11)), 450*school.EPOCHS)
        board["sites"].reverse()
        with self.assertRaises(ValueError):
            school.worker(board, [])
        with self.assertRaises(ValueError):
            chomsky.grow(dict(chomsky.write(), actions=20))

    def test_new_grammar(self):
        grammar = Grammar(json.loads((school.ROOT/"chomsky/messages.json").read_bytes()))
        sentences = [["if", "not", "quiet", "then"]*depth+["ask", agent, "about", topic]
                     for depth in (0, 1, 4, 16) for agent in ("cajal", "mendel")
                     for topic in ("signal", "switch")]
        cases = sentences+[s[:-1] for s in sentences]
        for seed in school.SEEDS:
            actual = school.parse_with_pupil(grammar, cases, seed, True)
            for s, result in zip(cases, actual, strict=True):
                ref = grammar.parse(s)
                self.assertEqual(result["ok"], ref["ok"])
                self.assertEqual(result.get("tree"), ref.get("tree"))
                self.assertEqual(result.get("at"), ref.get("at"))

    def test_replay_tolerance(self):
        self.assertTrue(school.matches([1.0], [1.0+1e-14]))
        self.assertFalse(school.matches([1], [1.0]))
        self.assertFalse(school.matches([1.0], [1.01]))

    def test_all_local_decisions(self):
        for seed in school.SEEDS:
            pupil = json.loads((school.ROOT/f"chomsky/school/{seed}.json").read_bytes())
            self.assertEqual(pupil["curve"][-1], 450)
            self.assertEqual(pupil["scores"]["live"]["exact_traces"], 256)
            self.assertEqual(pupil["scores"]["live"], pupil["scores"]["restored"])
            self.assertEqual(pupil["scores"]["split"]["trees"], 0)
            self.assertEqual(pupil["scores"]["frozen"]["trees"], 0)
