from pathlib import Path
import unittest
from .audit_round import draft
from .council_audit import failures
from .dependence import report, read_round, DIRECTORY


class OfflineAudit(unittest.TestCase):
    def setUp(self):
        self.receipt = read_round(Path(__file__).resolve().parents[1] /
                                  'log/2026-12-17/council-audit-1.json')

    def test_no_self_credit(self):
        before = read_round(DIRECTORY / '2026-12-17-2150.json')
        for rows in (draft(), draft(self.receipt, 'trial.json')):
            comparison = report(rows, before)
            self.assertEqual(comparison['comparison']['status'], 'incomplete')
            self.assertEqual(comparison['council']['pending'], 9)
            self.assertEqual(comparison['council']['unknown_gpt'], 9)
            self.assertEqual(comparison['council']['gpt_free_passes'], 0)

    def test_missing_and_failed(self):
        results = self.receipt['results']
        results['Darwin'] = dict(passed=False, error='missing source')
        with self.assertRaises(ValueError):
            draft(self.receipt)
        self.receipt['failed'] = failures(results)
        self.assertEqual(report(draft(self.receipt))['council']['failed'], 1)
        del results['Cajal']
        self.assertEqual(failures(results), ['Cajal','Darwin'])
        with self.assertRaises(ValueError):
            draft(self.receipt)

    def test_missing_control(self):
        del self.receipt['results']['Gauss']['fault_rejected']
        with self.assertRaises(ValueError):
            draft(self.receipt)
