import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from . import it
from .catalog import reply
from .test_pandora import invoke


class ProjectIT(unittest.TestCase):
    def test_chat_only_discovers(self):
        with patch.object(it, "probe", side_effect=AssertionError):
            text, choices = reply({}, "What can this machine run?")
            self.assertIn("python: untested", text)
            self.assertIn("--probe", text)
            self.assertEqual(choices, [])
            self.assertEqual(it.report()["verified"], [])

    def test_found_but_broken(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "numpy.py").write_text("raise ImportError('broken fixture')")
            with patch.object(sys, "path", [folder, *sys.path]), patch.dict(sys.modules):
                sys.modules.pop("numpy", None)
                with patch.dict(it.CHECKS, {"numpy": it.CHECKS["numpy"]}, clear=True):
                    result = it.report(True)
        self.assertTrue(result["optional_packages"]["numpy"])
        self.assertEqual(result["checks"]["numpy"], "execution failed")
        self.assertEqual(result["verified"], [])

    def test_failed_checks(self):
        with patch.object(subprocess, "run") as run:
            run.return_value.returncode = 0
            run.return_value.stdout = "30.5"
            self.assertEqual(it.probe("torch_cpu"), "unexpected output")
            run.return_value.stdout = "unavailable"
            self.assertEqual(it.probe("torch_cuda"), "unavailable")
            run.side_effect = subprocess.TimeoutExpired("test", 20)
            self.assertEqual(it.probe("python"), "timeout")
            run.side_effect = OSError("private path")
            self.assertEqual(it.probe("python"), "launch failed")

    def test_terminal_json(self):
        result = invoke("it", "--probe", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data["site_disabled"])
        self.assertIn("python", data["verified"])
        self.assertEqual(data["verified"], [key for key, value in data["checks"].items()
                                            if value == "passed"])
