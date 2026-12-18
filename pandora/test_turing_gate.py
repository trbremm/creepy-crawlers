"""Regression tests for the disposable seam school."""
import json
import unittest
from .turing_gate import LAB, dna, call, batch, partition


class Gate(unittest.TestCase):
    def test_genome_and_exam(self):
        gene = dna.interrupted(11)
        gene['contact']['probe'] = .3
        with self.assertRaises(ValueError):
            dna.grow(gene)
        train, test = partition(11)
        self.assertFalse({tuple(t['observations']) for t in train} &
                         {tuple(t['observations']) for t in test})
        self.assertTrue(all('labels' not in e for e in batch(test)))

    def test_interruption_and_restart(self):
        test = batch(partition(11)[1])
        for name in ['local','search']:
            state = json.loads((LAB/f'interrupted/{name}-11.json').read_text())
            def resume(e, saved):
                return call(11, interrupted=True, arm='resume', weights=state['weights'],
                            scales=state.get('scales'), episodes=[e], saved=saved)
            first, second = [resume(dict(e, delay=0, count=0),state['saved'])['saved']
                             for e in test[:2]]
            for key in ('x','v'):
                self.assertEqual(first['field'][key],second['field'][key])
            self.assertNotEqual(first['field']['load'],second['field']['load'])
            first['field']['load'] = second['field']['load']
            self.assertEqual(first,second)
            request = dict(reset=False,observations=[],count=1,delay=0)
            a = resume(request, first)
            b = resume(request, a['saved'])
            full = resume(dict(test[1],delay=0),state['saved'])
            self.assertEqual(a['replies']+b['replies'],full['replies'])
            self.assertEqual(b['saved'],full['saved'])

    def test_frozen_credit(self):
        state = json.loads((LAB/'interrupted/search-11.json').read_text())
        self.assertEqual(len(state['trials']),25)
        self.assertEqual(max(state['trials'], key=lambda t:t['score'])['weights'],state['weights'])
        out = call(11, interrupted=True, state=state,
                   episodes=[dict(e,delay=0) for e in batch(partition(11)[1])])
        self.assertTrue(all(a['graft']==b['replies'] for a,b in zip(out,out[1:]+out[:1])))
        self.assertTrue(any(a['graft']!=a['replies'] for a in out))
