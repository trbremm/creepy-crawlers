"""Exercise the public entry points as well as the six ports."""
import json
from pathlib import Path
import tempfile
import unittest

from .catalog import catalog, reply
from .levels import levels
from .registry import LAYERS, SELF, bind, handoff
from .test_pandora import invoke


class Migration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = catalog()

    def test_inventory_and_sources(self):
        index = self.entries.registry
        audit = index.coverage(full=True)
        self.assertEqual(len(audit["records"]), audit["operations"])
        self.assertEqual(set(audit["records"]) | set(audit["alias_targets"]), set(index.names))
        self.assertTrue(set(self.entries) <= set(index.names))
        for name, row in audit["records"].items():
            answer, _ = reply(self.entries, "levels " + name)
            self.assertTrue(answer.startswith(name + " |"), (name, answer[:80]))
            self.assertEqual(set(row["ports"]), set(LAYERS), name)
            self.assertTrue(row["contract"], name)
            for layer, port in row["ports"].items():
                packet = bind(self.entries, name, layer, "Read this & stop.")
                self.assertEqual(packet["port"], port)
                self.assertEqual(packet["request"], "Read this & stop.")
                if port["status"] == "placeholder":
                    self.assertFalse(packet["argv"])
                    self.assertTrue(packet["instruction"].startswith("Stop."))
                self.assertEqual(port["status"] == "placeholder", port["source"] is None, name)
                sources = port["source"] if isinstance(port["source"], list) else [port["source"]]
                for source in filter(None, sources):
                    if source not in self.entries:
                        self.assertTrue((index.root / source).is_file(), (name, layer, source))
            for step in row["steps"]:
                self.assertIn(step, index.names)
            if name.startswith("library/parts/") and row["ports"]["neural"]["source"]:
                self.assertIn("interface", bind(self.entries, name, "neural", "inspect"))
        for key, op in audit["alias_targets"].items():
            self.assertEqual(index.record(key)["ports"], audit["records"][op]["ports"])
        for layer in LAYERS:
            self.assertEqual(sum(audit["layers"][layer].values()), audit["operations"])

    def test_self_and_handoff(self):
        index = self.entries.registry
        for key in ["pandora", *("pandora." + n for n in SELF)]:
            data = levels(self.entries, key)
            self.assertEqual(set(data["mirror"]["ports"]), set(LAYERS))
            self.assertTrue(data["argv"])
            self.assertEqual(bind(self.entries, key, "pandora", "why")["lookup"], "levels " + key)
        original = "Keep this case: NEWS: a & b. Stop after inspection."
        for layer in LAYERS:
            packet = bind(self.entries, "pandora", layer, original)
            self.assertEqual(packet["request"], original)
            self.assertIn(original, handoff(packet))
        if index.board_ready:
            packet = bind(self.entries, "log", "organizational", original)
            self.assertIn("route = pandora(goal, record)", packet["routing_board"])
            self.assertEqual(packet["target"], "log/show.py")
            self.assertEqual(index.record("pandora/route.board")["steps"], ["aim", "pandora", "report"])
        self.assertEqual(bind(self.entries, "pandora.neural", "neural", original)["argv"], [])
        self.assertEqual(bind(self.entries, "pandora.learn", "computational", original)["port"]["source"],
                         "pandora/learn.py")

    def test_missing_and_new_supplier(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "prototype.board").write_text("answer unfinished request record")
            first = catalog(root)
            self.assertIn("unfinished", first.registry.coverage()["unresolved"])
            self.assertIsNone(levels(first, "NEWS")["source"])
            self.assertFalse(bind(first, "NEWS", "computational", "test")["argv"])
            parts = root / "agent_shelf/parts"
            parts.mkdir(parents=True)
            (parts / "unfinished.md").write_text("Request Record -> Reply\nTry it.")
            second = catalog(root)
            row = levels(second, "unfinished")
            self.assertEqual(row["ports"]["linguistic"]["status"], "mapped")
            self.assertEqual(row["uses"][0]["board"], "prototype.board")
            self.assertNotIn("unfinished", second.registry.coverage()["unresolved"])

    def test_language(self):
        for phrase in ("How does Pandora work?", "Can you explain how Pandora works?",
                       "Show me Pandora across all levels", "Who are you?"):
            self.assertEqual(reply(self.entries, phrase), reply(self.entries, "levels pandora"))
        self.assertIn("neural", reply(self.entries, "What is missing for Pandora?")[0])
        self.assertIn("Python", reply(self.entries, "How do I check my setup?")[0])
        self.assertEqual(reply(self.entries, "How do I see the latest research?"),
                         reply(self.entries, "recent"))
        self.assertIn("catalog entries", reply(self.entries, "What is still missing?")[0])
        _, links = reply(self.entries, "Could you find me scripts for the fly?")
        self.assertTrue(links)
        self.assertEqual(reply(self.entries, "Open the first result", links),
                         reply(self.entries, "show 1", links))
        if "NEWS" in self.entries:
            self.assertEqual(bind(self.entries, "NEWS", "computational", "Keep this & stop.")["argv"][-1],
                             "Keep this & stop.")
            self.assertEqual(reply(self.entries, "Draft a briefing about The Fly")[0], "NEWS: The Fly")
            self.assertEqual(reply(self.entries, "NEWS: What is missing?")[0], "NEWS: What is missing?")
        packet = json.loads(reply(self.entries, "Prepare an agentic brief for log: Compare reviewer 010")[0])
        self.assertEqual(packet["request"], "Compare reviewer 010")
        a = invoke("How does Pandora work?")
        self.assertEqual(a.returncode, 0, a.stderr)
        self.assertIn(b"pandora/__main__.py", a.stdout)
        b = invoke("ask", "How does Pandora work?", "--json")
        self.assertEqual(json.loads(b.stdout)["answer"], reply(self.entries, "levels pandora")[0])

    def test_comparator(self):
        if not levels(self.entries, "check")["volume"]:
            self.skipTest("Volume compiler missing")
        from volumes import engine
        descriptor = json.loads(self.entries.registry.read("pandora/difference.json"))
        self.assertEqual(engine.execute(descriptor)["runs"][0]["trace"],
                         [[False], [True], [True], [False]])
        if levels(self.entries, "check")["replay"]:
            for i in range(8):
                data = levels(self.entries, "check", f"{i:03b}")
                for variant in ("reference", "placed", "shared"):
                    self.assertEqual(data["case"][variant]["action"], data["volume_actions"][variant])
            self.assertEqual(reply(self.entries, "Compare claim 0, observed 1, noise 0"),
                             reply(self.entries, "levels check 010"))
