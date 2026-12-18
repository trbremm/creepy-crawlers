import json
import unittest
from pathlib import Path
from mendel import quill
from .quill_fork import WORKER, PRIOR, call

ROOT=Path(__file__).resolve().parents[1]


class Fork(unittest.TestCase):
    def test_closed(self):
        c=quill.fork()
        c['climb']=True
        with self.assertRaises(ValueError):
            quill.grow_fork(c)

    def test_browser_pupils(self):
        rows=json.loads((ROOT/'log/2026-12-18/1947-fork-results.json').read_bytes())
        js=(ROOT/'docs/critters/fork_pupil.js').read_text(encoding="utf8")
        pupil=json.loads(js.split(" = ",1)[1].strip().rstrip(";"))
        self.assertEqual(pupil["card"],quill.fork(2))
        for key,arm in [("normal","level"),("rough","rough")]:
            self.assertEqual(pupil[key],rows[2]["adaptResults"][arm]["saved"]["w"])

    def test_fresh_layout(self):
        prior=json.loads(PRIOR.read_bytes())['pupils'][0]
        rows=json.loads((ROOT/'log/2026-12-18/1947-fork-results.json').read_bytes())
        for row in rows:
            field=row['field']
            data=call(WORKER,dict(card=quill.fork(field),seed=71432,mask=3,
                     saved=row['adaptResults']['level']['saved'],mirror=row['mirror'],
                     trial=True,contacts=prior['weights'],frozenOnly=True))
            s=data['scores']
            self.assertEqual([s[k]['meals'] for k in ('hidden','wind','odor','noRidge',
                             'wrongWind','wrongOdor','sated','future','safe')],
                             [32,32,32,24,16,0,0,32,0])
            self.assertEqual(s['safe']['paths'],{'rest':32})
            for name,n in [('hidden',3),('wind',2),('odor',1)]:
                self.assertTrue(all(len(p.split('/'))==n for p in s[name]['paths']))
