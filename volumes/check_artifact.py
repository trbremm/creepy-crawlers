"""Exercise both public artifact runners and the frozen fly failure diagnostics."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


def cli(*args):
    return subprocess.run([sys.executable, "-B", "-m", "volumes", *map(str, args)],
                          cwd=ROOT, capture_output=True, encoding="utf-8", check=False)


class TestArtifactCLI(unittest.TestCase):
    def assert_verified(self, artifact):
        result = cli("verify", artifact)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def build(self, descriptor, artifact):
        result = cli("build", descriptor, "--out", artifact)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_exact_latch(self):
        with TemporaryDirectory() as folder:
            artifact = Path(folder) / "latch.json"
            self.build("volumes/examples/latch.json", artifact)
            stdout = self.assert_verified(artifact)
            self.assertIn("early_write, tick 0, held = false", stdout)
            self.assertIn("early_write, tick 1, held = true", stdout)

    def test_frozen_fly_and_controls(self):
        with TemporaryDirectory() as folder:
            artifact = Path(folder) / "fly.json"
            self.build("volumes/boards/fly-frozen.json", artifact)
            self.assertIn("24 ticks, 120 arrow checks, 1 explicit reset", self.assert_verified(artifact))
            good = json.loads(artifact.read_text(encoding="utf-8"))

            def reject(change, *diagnostics):
                bad = deepcopy(good)
                change(bad)
                artifact.write_text(json.dumps(bad), encoding="utf-8")
                result = cli("verify", artifact)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                for diagnostic in diagnostics:
                    self.assertIn(diagnostic, result.stderr)

            def change_output(bad):
                bad["cases"][0]["checks"][63]["equals"][0] += 1

            def change_weights(bad):
                bad["part"]["weights"]["W"]["w"][0] += 1

            def move_reset(bad):
                timeline = bad["cases"][0]["timeline"]
                timeline[12]["reset"] = False
                timeline[13]["reset"] = True

            reject(change_output, "case fly_worlds_751_787", "tick 12, port climb", "expected", "observed")
            reject(lambda bad: bad.update(weight_sha256="0" * 64), "Wrong trained weight identity")
            reject(change_weights, "Trained weight identity mismatch", "expected", "observed")
            reject(lambda bad: bad.update(version=99), "Unsupported artifact version 99")
            reject(lambda bad: bad["cases"][0]["program"].update(version=99), "Unsupported execution schedule version 99")
            reject(lambda bad: bad.update(atol=1), "Invalid fly absolute tolerance")
            reject(move_reset, "tick 12", "expected", "observed")


if __name__ == "__main__":
    unittest.main()
