import http.client
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

from .catalog import ROOT, catalog, reply, brief, FLOWS
from .server import build_server


def invoke(*args):
    return subprocess.run([sys.executable, "-B", "-S", "-m", "pandora", *args],
                          cwd=ROOT, capture_output=True)


class Pandora(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = catalog()

    def test_levels(self):
        from .levels import levels
        empty = levels({}, "check")
        self.assertIsNone(empty["part"])
        self.assertIsNone(empty["replay"])
        self.assertEqual(empty["uses"], [])
        with self.assertRaises(ValueError):
            levels({}, "check", "000")
        with self.assertRaises(ValueError):
            levels(self.entries, "check", "002")
        if not levels(self.entries, "check")["replay"]:
            return
        data = levels(self.entries, "check", "010")
        case = data["case"]
        self.assertEqual(case["reference"], {"read": [0, 1], "action": "challenge"})
        self.assertEqual(case["placed"], {"read": [1, 0], "action": "challenge"})
        self.assertEqual(case["shared"]["action"], "close")
        self.assertEqual(json.loads(invoke("levels", "check", "010", "--json").stdout), data)
        answer, links = reply(self.entries, "levels check 010")
        self.assertIn("placed reads [1, 0] -> challenge", answer)
        self.assertIn("agent_shelf/investigate.board", links)
        self.assertNotIn("agent_shelf/play.board", links)

    def test_ego(self):
        from .ego import plan, signals
        from .levels import levels
        from unittest.mock import patch
        from .registry import LAYERS
        for site in LAYERS:
            self.assertEqual(plan(self.entries, "check", site)["options"][0]["decision"], "open")
        self.assertEqual(plan({}, "check", "board", 10, 1)["checks"], 0)
        for args in [("nan", 1), (-1, 0), (3, 1.1)]:
            with self.assertRaises(ValueError):
                plan(self.entries, "check", "part", *args)
        if not levels(self.entries, "check")["replay"]:
            return
        with patch("pandora.levels.reference_read", side_effect=AssertionError):
            low = plan(self.entries, "check", "011", 2.5)
            self.assertEqual(low["checks"], 0)
            self.assertNotIn("mismatches", low)
        high = plan(self.entries, "check", "011", 3)
        self.assertEqual(high["mismatches"], ["placed", "shared"])
        self.assertEqual(json.loads(invoke("ego", "check", "011", "3", "--json").stdout), high)
        self.assertIn("placed, shared", reply(self.entries, "ego check 011 3")[0])
        case = levels(self.entries, "check", "101", screen=True)["case"]
        self.assertNotIn("reference", case)
        actions = {k: case[k]["action"] for k in ("placed", "shared")}
        actions["placed"] = "bad"
        self.assertTrue(signals(case, actions)["volume"])

    def test_mirror(self):
        from .levels import levels
        if "mirror/review.py" not in self.entries:
            self.skipTest("Mirror reviewer absent in this checkout")
        from mirror.review import QUESTIONS, review
        from contextlib import redirect_stdout
        from io import StringIO

        for operation in levels(self.entries)["operations"]:
            rows = levels(self.entries, operation)["mirror"]["levels"]
            self.assertEqual(set(rows), {"part", "board", "role", "volume", "replay"})
            for row in rows.values():
                with redirect_stdout(StringIO()) as output:
                    self.assertEqual(review(row["card"], set()), 1)
                self.assertEqual(output.getvalue().count("| open |"), len(QUESTIONS))
        missing = levels({}, "check")["mirror"]
        self.assertTrue(all(not row["source"] for row in missing["levels"].values()))
        self.assertFalse(missing["matches_reference"])
        if not levels(self.entries, "check")["replay"]:
            return
        for i in range(8):
            data = levels(self.entries, "check", format(i, "03b"))
            case = data["case"]
            for variant in ("placed", "shared"):
                for key in ("read", "action"):
                    self.assertEqual(data["mirror"]["matches_reference"][variant][key],
                                     case[variant][key] == case["reference"][key])
        result = invoke("mirror", "check", "010", "--json")
        self.assertEqual(json.loads(result.stdout), levels(self.entries, "check", "010"))
        answer, links = reply(self.entries, "mirror check 010")
        self.assertIn("matching action hides a read mismatch", answer)
        self.assertIn("agent_shelf/investigate.board", links)

    def test_log_parity(self):
        # A concurrent experiment can add a note between two live index reads.
        day = "2026-12-08"
        expected = subprocess.check_output([sys.executable, "log/show.py", day], cwd=ROOT)
        for key in ("log", "log/show.py"):
            result = invoke("run", key, day)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, expected)

    def test_inventory(self):
        self.assertIn("queue", self.entries)
        self.assertIn("pandora", self.entries)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for name in ("demo.py", "test.mjs", "a.sh", "a.ps1", "SPAWN.md", "AGENTS.md"):
                (root / name).write_text("raise Exception()")
            (root / ".venv").mkdir()
            (root / ".venv/private.py").touch()
            entries = catalog(root)
            self.assertNotIn(".venv/private.py", entries)
            self.assertEqual(entries["test.mjs"].command(), ["node", "test.mjs"])
            self.assertEqual(brief(entries, "spawn", "test"), "SPAWN: test")
            with self.assertRaises(ValueError):
                brief(entries, "news", "test")

    def test_arguments_and_errors(self):
        self.assertEqual(invoke("run", "pandora", "--version").returncode, 0)
        self.assertEqual(invoke("run", "pandora", "invalid").returncode, 2)
        for name in ("../lab.py", "AGENTS.md", "python", "--help-me"):
            self.assertNotEqual(invoke("run", name).returncode, 0)

    def test_project_workflow(self):
        body = "Use IT & compare two reports. Read only. Example: RESEARCH: x"
        message = "PROJECT: " + body
        self.assertIn("PROJECT", reply(self.entries, "workflows")[1])
        self.assertEqual(reply(self.entries, "PROJECT")[1], ["PROJECT.md"])
        for request in ("  " + message, "Draft a project brief for " + body):
            self.assertEqual(reply(self.entries, request), (message, []))
        result = invoke("brief", "project", body, "--agent", sys.executable,
                        "-c", "import sys; print(sys.stdin.read().strip())")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), message.encode())

    def test_agent_stdin(self):
        for name in FLOWS:
            if name in self.entries:
                result = invoke("brief", name, "a & b", "--agent", sys.executable,
                                "-c", "import sys; print(sys.stdin.read().strip()); sys.exit(7)")
                self.assertEqual(result.stdout.strip(), f"{name}: a & b".encode())
                self.assertEqual(result.returncode, 7)
                return
        self.skipTest("No workflow guides in this checkout")

    def test_follow_up(self):
        _, choices = reply(self.entries, "find fly scripts")
        self.assertTrue(choices)
        answer, _ = reply(self.entries, "show 1", choices)
        self.assertIn(choices[0], answer)
        self.assertIn("python -m pandora run", answer)
        with self.assertRaises(ValueError):
            reply(self.entries, "9", choices)
        _, second = reply(self.entries, "fly scripts page 2")
        self.assertTrue(second)
        self.assertTrue(set(choices).isdisjoint(second))

    def test_release(self):
        if not (ROOT / ".git").exists():
            self.skipTest("Source archive")
        result = invoke("doctor", "--release")
        report = json.loads(result.stdout)
        self.assertIn("revision", report)
        differences = report["only_local"] or report["changed_or_deleted"] or report["missing_workflows"]
        self.assertEqual(result.returncode, int(bool(differences)))

    def test_http(self):
        with build_server(self.entries) as server:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                def request(method, path, body=None, origin="http://" + server.host):
                    conn = http.client.HTTPConnection(server.host, timeout=5)
                    # GET handlers do not consume a payload. An unread JSON null can reset the socket.
                    conn.request(method, path, None if body is None else json.dumps(body),
                                 {"Origin": origin, "Content-Type": "application/json"})
                    response = conn.getresponse()
                    result = response.status, response.read()
                    conn.close()
                    return result

                for asset in ("/", "/app.js", "/pyro.js", "/pyro.css"):
                    self.assertEqual(request("GET", asset)[0], 200)
                self.assertEqual(request("GET", "/../lab.py")[0], 404)
                self.assertEqual(request("POST", "/chat", {}, "https://example.org")[0], 403)
                self.assertEqual(request("POST", "/chat", {"message": []})[0], 400)
                self.assertEqual(request("POST", "/run", {"message": "log"})[0], 403)
                code, data = request("POST", "/chat", {"message": "tools"})
                self.assertEqual(code, 200)
                self.assertIn("log", json.loads(data)["choices"])
                message = "PROJECT: Create Firefly using Project IT"
                code, data = request("POST", "/chat", {"message": message})
                self.assertEqual(code, 200)
                self.assertEqual(json.loads(data)["answer"], message)
                code, data = request("POST", "/chat", {"message": "mirror check"})
                self.assertEqual(code, 200)
                self.assertIn("Mirror", json.loads(data)["answer"])
            finally:
                server.shutdown()
                worker.join()
