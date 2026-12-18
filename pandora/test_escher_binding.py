import json
import unittest
from .escher_binding import HOME, read, transmit, score
from .escher_fronted import fronted
from .escher_variation import relative


class BindingTests(unittest.TestCase):
    def setUp(self):
        folder = HOME/'binding'
        self.model = json.loads((folder/'varied-11.json').read_bytes())
        self.rows = json.loads((folder/'fixtures.json').read_bytes())['exams'][0]
        for r in self.rows:
            r['links'] = [tuple(p) for p in r['links']]

    def test_equal_bag_and_nearer_distractor(self):
        rows = [r for r in self.rows if r['name']=='after']
        a,b = rows[:2]
        self.assertEqual(sorted(a['text'].split()),sorted(b['text'].split()))
        self.assertNotEqual(a['expected'],b['expected'])
        result,groups = score(rows,self.model,'learned')
        self.assertEqual(result['totals']['after'],[4,4])
        self.assertEqual(score(rows,self.model,'nearest')[0]['totals']['after'],[0,0])
        for r,group in zip(rows,groups):
            for e in group:
                if e['take']:
                    i,j = e['target']
                    self.assertIn(r['text'][i:j],['eyes','wings'])

    def test_seam(self):
        prompts = [r['text'] for r in fronted()]
        first = read(self.model,prompts)
        self.assertEqual(first,[r['expected'] for r in fronted()])
        for mode in ('split','muteMotor'):
            _,groups = transmit(self.model,prompts,mode)
            # The bias may accept every link after a split.
            self.assertEqual(len({e['take'] for group in groups for e in group}),1)
            self.assertTrue(all(sum(e['take'] for e in g)!=2 for g in groups))
        self.assertEqual(read(self.model,prompts),first)

    def test_known_boundary(self):
        result,_ = score(list(relative()),self.model,'learned')
        self.assertEqual(result['totals']['relative'],[0,2])
        self.assertEqual(result['totals']['give'],[4,4])
