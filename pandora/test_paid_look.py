"""Integrity checks for the held-out forks and the permitted input boundary."""
import json
import unittest
from .look_scores import LOG, assess
from .look_exam import transfer, genome


class PaidLook(unittest.TestCase):
    def test_extra_answer_refused(self):
        card=genome.write({},101,.1,True)
        with self.assertRaisesRegex(ValueError,'bad look card'):
            genome.grow(dict(card,answer=1))

    def test_archive(self):
        data=json.loads((LOG/'2046-paid-look.json').read_text())
        controls=assess(data)
        for record in data:
            seed=record['seed']
            for j,arm in enumerate(record['arms']):
                cases=transfer(seed,j)
                rows=arm['paired']
                self.assertEqual(len(rows),128)
                for w,row in zip(cases,rows):
                    self.assertEqual(row[:5],[w[k] for k in ('layout','fee','conflict','truth','side')])
                    live,never,always,cut,stale,_,_=row[5:]
                    self.assertEqual(live,always if live[1] else never)
                    self.assertEqual((cut[1],stale[1]),(live[1],live[1]))
                    for prior,step,report,cost in row[5:]:
                        self.assertEqual(prior,w['memory'])
                        self.assertAlmostEqual(cost,w['fee']*step+(.4 if report==2 else int(report!=w['truth'])))
                for name in ('regular','exchange'):
                    ref=controls[str(seed)][j][name]
                    for fee in (.05,.6):
                        self.assertEqual(sum(int(bit) for bit,r in zip(ref['schedule'],rows) if r[1]==fee),
                                         sum(r[5][1] for r in rows if r[1]==fee))
