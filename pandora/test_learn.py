import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from .catalog import NO_MATCH, ROOT, SUGGESTION, catalog, reply
from .learn import learn, load, suggest
from .test_pandora import invoke


class Routing(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.examples = Path(tmp.name) / "examples.json"
        self.out = Path(tmp.name) / "routes.json"
        self.entries = catalog()

    def chat(self, lines, *args):
        return subprocess.run([sys.executable, "-B", "-S", "-m", "pandora", "chat", *args],
                              cwd=ROOT, input=lines, capture_output=True, encoding="utf-8")

    def test_teach_in_chat(self):
        learn(self.entries, ROOT / "pandora/routing_examples.json", self.out)
        saved = self.out.with_name("more.json")
        result = self.chat("teach yourself a question\n/teach pandora.neural\n"
                           "/teach pandora.learn\nshow 1\nTeach yourself a question?\nquit\n",
                           "--steampunk", "--routes", str(self.out), "--save-routes", str(saved))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("No supplier for pandora.neural", result.stdout)
        self.assertEqual(result.stdout.count("pandora.learn | Reviewed phrases"), 2)
        self.assertIn("Trace with levels pandora/learn.py", result.stdout)
        original = load(self.entries, self.out)
        self.assertEqual(len(original), 2)
        self.assertEqual(load(self.entries, saved),
                         {**original, "teach yourself a question": "pandora.learn"})

    def test_only_correct_a_current_miss(self):
        result = self.chat("inspect runtime backends\nhelp\n/teach pandora.it\n",
                           "--save-routes", str(self.out))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("After a missed question", result.stdout)
        self.assertFalse(self.out.exists())
        self.out.write_text("keep")
        self.assertNotEqual(self.chat("quit\n", "--save-routes", str(self.out)).returncode, 0)
        self.assertEqual(self.out.read_text(), "keep")

    def test_round_trip(self):
        examples = ROOT / "pandora/routing_examples.json"
        result = invoke("learn", str(examples), "--out", str(self.out))
        self.assertEqual(result.returncode, 0, result.stderr)
        question = "Inspect   runtime BACKENDS?"
        self.assertEqual(reply(self.entries, question), (NO_MATCH, []))
        result = invoke("ask", question, "--routes", str(self.out), "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        answer, links = reply(self.entries, "levels pandora.it")
        self.assertEqual(json.loads(result.stdout), dict(answer=answer, choices=links))
        self.entries.routes = load(self.entries, self.out)
        _, choices = reply(self.entries, question)
        self.assertTrue(reply(self.entries, "show 1", choices)[0].startswith("pandora/it.py"))
        self.assertEqual(reply(self.entries, "audit the tool inventory"),
                         reply(self.entries, "levels pandora.coverage"))
        self.assertEqual(reply(self.entries, "inspect runtime backends tomorrow"), (NO_MATCH, []))
        with self.assertRaises(FileExistsError):
            learn(self.entries, examples, self.out)

    def test_combine_reviewed_changes(self):
        routes = learn(self.entries, ROOT / "pandora/suggestion_examples.json", self.out)
        self.entries.routes = routes
        for question, target in (("list compute backends", "pandora.it"),
                                 ("review operation inventory", "pandora.coverage")):
            self.entries.suggest = False
            self.assertEqual(reply(self.entries, question), (NO_MATCH, []))
            self.entries.suggest = True
            answer, links = reply(self.entries, question.upper() + "?")
            self.assertTrue(answer.startswith(SUGGESTION + "levels " + target))
            self.assertEqual(links, [])
            for phrase in (p for p in routes if routes[p] == target):
                self.assertIn(phrase, answer)
                partial = dict(routes)
                del partial[phrase]
                self.assertIsNone(suggest(partial, question))
                partial[phrase] = "pandora.ask"
                self.assertIsNone(suggest(partial, question))
        for question in ("inspect remote backends", "list remote backends",
                         "audit remote inventory", "review remote inventory"):
            # A nearest phrase would offer a single target on each of these.
            nearest = {target for p, target in routes.items()
                       if sum(a != b for a, b in zip(p.split(), question.split(), strict=True)) == 1}
            self.assertEqual(len(nearest), 1)
            self.assertEqual(reply(self.entries, question), (NO_MATCH, []))
        self.assertEqual(reply(self.entries, "inspect runtime backends"),
                         reply(self.entries, "levels pandora.it"))

    def test_index_preserves_suggestion_and_abstention(self):
        learn(self.entries, ROOT / "pandora/suggestion_examples.json", self.out)
        args = ("--suggest", "--routes", str(self.out))
        lines = "list compute backends\nlist remote backends\nquit\n"
        plain = self.chat(lines, *args)
        indexed = self.chat(lines, "--steampunk", *args)
        for result in (plain, indexed):
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.count(SUGGESTION + "levels pandora.it"), 1)
            self.assertEqual(result.stdout.count(NO_MATCH), 1)
        self.assertEqual(plain.stdout, indexed.stdout)

    def test_suggestion_is_correctable_and_never_saved_implicitly(self):
        learn(self.entries, ROOT / "pandora/suggestion_examples.json", self.out)
        args = ("--suggest", "--routes", str(self.out), "--save-routes", str(self.examples))
        question = "list compute backends"
        result = self.chat(question + "\nlevels pandora.it\nquit\n", *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("pandora.it | Local runtime", result.stdout)
        self.assertFalse(self.examples.exists())
        result = self.chat(question + "\n/teach pandora.ask\nquit\n", *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(SUGGESTION + "levels pandora.it", result.stdout)
        result = invoke("ask", question, "--suggest", "--routes", str(self.examples), "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["answer"], reply(self.entries, "levels pandora.ask")[0])
        self.assertNotIn(question, load(self.entries, self.out))

    def test_invalid_batch_leaves_no_file(self):
        for bad in (["doctor", "pandora.it"], ["find pandora", "pandora.it"],
                    ["NEWS: a draft", "pandora.it"], ["INSPECT runtime backends?", "log"],
                    ["test", "pandora.neural"], ["test", "nonexistent.operation"], [1, "log"]):
            with self.subTest(bad=bad):
                self.examples.write_text(json.dumps([["inspect runtime backends", "pandora.it"], bad]))
                with self.assertRaises(ValueError):
                    learn(self.entries, self.examples, self.out)
                self.assertFalse(self.out.exists())

    def test_existing_answers_win_even_with_edited_routes(self):
        for question in ("find pandora", "levels pandora", "NEWS: a draft"):
            self.assertEqual(reply(self.entries, question, routes={question.lower(): "pandora.it"}),
                             reply(self.entries, question))
