"""Regression for a local medulla trained with a non-default lamina."""
import unittest
from unittest.mock import patch

import localmed


class PairLoaded(Exception):
    """Stop once the two real checkpoint names reach the stack."""


class EyePairTest(unittest.TestCase):
    def test_both_evaluators_request_the_selected_pair(self):
        for probe in (localmed.probe, localmed.SM.sign_scores):
            for lamina in ('glam_s2', 'glam_bp_s1'):
                with self.subTest(probe=probe.__name__, lamina=lamina):
                    with patch.object(localmed.E, 'load', side_effect=lambda name, seed: name), \
                            patch.object(localmed.SK, 'Stack', side_effect=PairLoaded) as stack:
                        with self.assertRaises(PairLoaded):
                            probe('gmed_local_bpsign_s1', lamina)
                        self.assertEqual(stack.call_args.args[0], [lamina, 'gmed_local_bpsign_s1'])


if __name__ == '__main__':
    unittest.main()
