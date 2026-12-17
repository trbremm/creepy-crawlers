"""Exercise the method shelf without loading the local model."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from library.methods import measure, menu
from mendel import research
from pandora.research_toy import research_compiler
from pandora.toy import ROOT


class Methods(unittest.TestCase):
    def test_numeric(self):
        rows = [[0, 1], [1, 3], [2, 5]]
        self.assertEqual(measure(rows, method="line")["result"],
                         dict(identified=True, slope=2, intercept=1, max_error=0))
        self.assertFalse(measure([[1, 2], [1, 3]], method="line")["result"]["identified"])
        diff = measure([[1, 1], [2, 1]], method="difference")["result"]
        self.assertEqual(diff, dict(first_difference=1, max_error=1, mean_error=.5))
        self.assertIsNone(measure([[1, 1]], method="difference")["result"]["first_difference"])

    def test_controls(self):
        rows = [[-3, 2, 1], [3, -2, -1], [4, 2, 0]]
        check = measure(rows, method="remainder")["result"]
        self.assertEqual((check["raw_errors"], check["sign_corrected_errors"]), (2, 0))
        self.assertEqual(measure([[1, 2, 3, 2], [0, 2, 3, 3]], method="branches")
                         ["result"]["matching_orders"], [[0, 1, 2]])
        spans = measure([[0, 2, 3], [1, 2, 3]], method="sensitivity")["result"]["by_input"]
        self.assertEqual(spans, [dict(groups=1, max_span=0), dict(groups=0, max_span=None)])

    def test_reject(self):
        ask = Mock(return_value="eval")
        for rows in ([], [[1]], [[True, 1]], [[1, float("nan")]], [[1, 2], [2, 3, 4]],
                     [[0, 1]]*4097):
            with self.assertRaises(ValueError):
                measure(rows, goal="choose", ask=ask)
        ask.assert_not_called()
        with self.assertRaises(ValueError):
            measure([[0, 1]], goal="choose", ask=ask)
        for method, rows in (("branches", [[0, 1]]), ("remainder", [[1, 0, 1]]),
                             ("sensitivity", [[1, 0], [1, 1]])):
            with self.assertRaises(ValueError):
                measure(rows, method=method)
        self.assertEqual(set(menu(2)), {"remainder", "sensitivity"})

    @patch("pandora.hive.consult", side_effect=["remainder", "direct"])
    def test_cold_compiler(self, ask):
        with tempfile.TemporaryDirectory() as folder:
            compiler = research_compiler(True)
            compiler.shelf = Path(folder)
            text = (ROOT / "swarm/sim.py").read_text(encoding="utf8")
            research.extract(text, "wrap", compiler=compiler)
            context = json.loads(ask.call_args_list[1].args[1])
            self.assertEqual(context["measurement"]["rows"], 6)
            self.assertEqual(context["measurement"]["result"]["raw_errors"], 2)
            rule = compiler.rules["operator.mod-2"]
            self.assertEqual((rule["family"], rule["counts"]), ("correct", [6, 120]))
            research.extract(text, "wrap", compiler=compiler)
            self.assertEqual(ask.call_count, 2)
