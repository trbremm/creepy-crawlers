import json
import unittest
from pathlib import Path
from kraken.k19_score import audit, score


class ContactTests(unittest.TestCase):
    def test_deadline(self):
        def hit(at, held, first=1):
            return dict(at=at, held=held, first=first, target=1, side=1, mask=[1,0,0,0])
        c = score([hit(55,25), hit(56,25), hit(79,24), hit(0,0,0),
                   hit(-1,0,0), hit(22,25,-1)])
        self.assertEqual([c[k] for k in ('early','late','lost','tie','miss','wrong')], [1]*6)

    def test_replay(self):
        rows = [json.loads(s) for s in Path('kraken/results/k19/offset0.jsonl').read_text().splitlines()]
        audit(rows)
        # Keep the number of openings, shift which aperture was purchased.
        for r in rows:
            if r['arm'] == 'replay' and 0 < sum(r['mask']) < 4:
                r['mask'] = r['mask'][1:] + r['mask'][:1]
        with self.assertRaises(AssertionError):
            audit(rows)
