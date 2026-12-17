"""Audit vocabulary minimality separately from the programs that realize it."""
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from library.methods import adversary, genome, instructions, primitive


class Language(unittest.TestCase):
    def test_all_subsets(self):
        full = (1 << len(instructions.TOKENS)) - 1
        supported = [m for m in range(full + 1) if not instructions.missing(m)]
        lean = full ^ instructions.mask(["all"])
        self.assertEqual(supported, [lean, full])
        gene, programs = instructions.develop()
        self.assertEqual(instructions.mask(gene["enabled"]), lean)
        self.assertTrue(all(gene["ablations"].values()))
        self.assertEqual(len(instructions.missing(full ^ instructions.mask(["replace"]))), 6)
        self.assertEqual(sum(len(instructions.words(g)) for g in programs.values()), 45)

    def test_lean_execution(self):
        _, programs = instructions.develop()
        for name, grid in primitive.GRIDS.items():
            gene = programs[name]
            self.assertNotIn("all", instructions.words(gene))
            for k in grid:
                for size in range(6):
                    for seq in product(((1., 2.), (-3., 2**49), (.25, -.5)), repeat=size):
                        rows = list(seq)
                        self.assertEqual(primitive.run(gene, rows, k), primitive.reference(rows, name, k))
                        self.assertEqual(rows, list(seq))

    def test_adversary_uses_reduced_language(self):
        with patch.object(adversary, "find", wraps=adversary.find) as search:
            genome.replay()
        self.assertEqual(search.call_count, 3)
        for call in search.call_args_list:
            programs = call.args[-1]
            self.assertEqual(set(programs), set(primitive.GRIDS))
            for gene in programs.values():
                self.assertNotIn("all", instructions.words(gene))

    def test_growth_replay_and_corruption(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(primitive, "SHELF", Path(folder)):
            path = instructions.location()
            with self.assertRaisesRegex(ValueError, "Missing instruction"):
                instructions.develop()
            ask = Mock(side_effect=["replace once copy"] * 8 + ["replace"])
            gene, programs = instructions.develop(ask)
            self.assertEqual(ask.call_count, 9)
            self.assertTrue(gene["proposal_loses"])
            self.assertEqual(instructions.develop(ask), (gene, programs))
            for name in primitive.GRIDS:
                (Path(folder) / (name+".json")).unlink()
            # Rebuild every source under the new restriction, including shift and clip.
            ask = Mock(return_value="replace once copy")
            regrown = primitive.replay(ask)
            self.assertEqual(ask.call_count, 8)
            self.assertTrue(all("all" not in instructions.words(g) for g in regrown.values()))
            self.assertEqual(instructions.develop()[0], gene)
            for key, bad in (("enabled", []), ("proposal", "exec"), ("programs", {}),
                             ("ablations", {}), ("version", "stale")):
                path.write_text(json.dumps({**gene, key: bad}), encoding="utf8")
                with self.assertRaises(ValueError):
                    instructions.develop(ask)
            path.unlink()
            with self.assertRaisesRegex(ValueError, "Invalid instruction"):
                instructions.develop(Mock(return_value="exec"))
            self.assertFalse(path.exists())
