"""Cross the registry's four intent pairs with the tissue receiver probe."""
import unittest

from .tissue_receiver import trace


class TissueTransfer(unittest.TestCase):
    def test_all_intents(self):
        for intent in ('00', '01', '10', '11'):
            with self.subTest(intent=intent):
                codes = [intent + format(i, '04b') for i in range(16)]
                rows = [trace(code, 'rider') for code in codes]
                for code, row in zip(codes, rows):
                    self.assertEqual(row['recovered'], tuple(map(int, code)))
                    self.assertEqual(row['source'], trace(code, 'plain')['source'])
                for field in ('source', 'board', 'head', 'bends'):
                    self.assertEqual(len({row[field] for row in rows}), 1, field)
                # The adapter is a diagnostic. Check that the downstream
                # receiver can distinguish gains under the same sensory input.
                low, high = (trace(code, 'read') for code in codes[:2])
                self.assertEqual(low['board'], trace(codes[1], 'swap')['board'])
                self.assertEqual(high['board'], trace(codes[0], 'swap')['board'])
                self.assertNotEqual(low['bends'], high['bends'])
