import json
import unittest
from .escher_fold import FIELD, dna, erase, session

FOLD = FIELD.parent/'fold'


class Fold(unittest.TestCase):
    def test_validation(self):
        with self.assertRaises(ValueError):
            dna.grow(dict(dna.folded(11),contacts=32))
        with self.assertRaises(ValueError):
            dna.folded(11,'select_eyes')

    def test_live_and_restart(self):
        pupil = json.loads((FOLD/'11.json').read_bytes())
        gene,saved = pupil['gene'],pupil['saved']
        port = [0,1,0]
        rows = list(range(10,33))
        both = rows+[v+40 for v in rows]
        result = session(gene,'interrupt',[dict(ports=port,rows=g)
                         for g in [[],rows,both,[]]],saved)
        self.assertEqual(result[0],result[1])
        self.assertNotEqual(result[0],result[2])
        self.assertEqual(result[0],result[3])
        self.assertEqual(result[0],session(gene,'draw',[port],erase(saved,rows))[0])
        self.assertEqual(session(gene,'describe',[result[0]],erase(saved,rows))[0]['ports'],port)

    def test_controls(self):
        for seed in [11,29,47]:
            report = json.loads((FOLD/f'report-{seed}.json').read_bytes())
            arm = report['apart']
            self.assertEqual(arm['hashes'],report['together']['hashes'])
            self.assertEqual(arm['bytes'],report['fixed']['bytes'])
            self.assertEqual(arm['live'],[12,12,12,0,12])
            self.assertEqual(report['together']['live'],[0,0,0,0,12])
            self.assertEqual(arm['split']['teacher'],0)
            self.assertLess(arm['metrics']['mean'],report['prior'])
            self.assertEqual(arm['exchange']['independent'],
                             [[1-i if i<2 else i,j,k] for i,j,k in report['ports']])
