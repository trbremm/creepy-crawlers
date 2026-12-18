import json
import unittest
from .escher_field import FIELD, compose, describe, read_png, session
from .escher_field_school import panel, dna
from escher.field_proof import PROMPTS


class ReciprocalBird(unittest.TestCase):
    def test_partition(self):
        train,exam = panel()
        self.assertEqual((len(train),len(exam)),(24,12))
        self.assertEqual(len({tuple(r['ports']) for r in train+exam}),36)
        self.assertEqual(len({bytes(r['rgb']) for r in train+exam}),36)
        with self.assertRaises(ValueError):
            dna.grow(dict(dna.developmental(11),ports=[0,1,0]))

    def test_swapped_pixels(self):
        images,trace = compose(PROMPTS)
        self.assertEqual([x['ports'] for x in trace],[[0,1,0],[1,0,0]])
        self.assertEqual(images,[read_png(FIELD/'a.png'),read_png(FIELD/'b.png')])
        self.assertEqual([r['ports'] for r in describe([FIELD/'b.png',FIELD/'a.png'])],
                         [[1,0,0],[0,1,0]])
        with self.assertRaises(ValueError):
            compose(['Draw a robot with eyes that are circular and wings that are sparkling.'])

    def test_teacher_and_seam(self):
        _,exam = panel()
        state = json.loads((FIELD/'11.json').read_bytes())
        gene,saved = state['gene'],state['saved']
        inputs = [r['rgb'] for r in exam]
        expected = [r['ports'] for r in exam]
        self.assertEqual([r['ports'] for r in session(gene,'describe',inputs,saved)],expected)
        cut = session(gene,'describe',inputs,saved,split=True)
        self.assertTrue(all(r['ports']==[None]*3 for r in cut))
        self.assertEqual(session(gene,'draw',[[0,1,0]],saved,split=True),[[255]*19200])
        exchanged = session(gene,'describe',inputs,saved,exchange=True)
        self.assertEqual([x['ports'] for x in exchanged],
                         [[1-i if i<2 else i,j,k] for i,j,k in expected])

    def test_recognition_boundary(self):
        _,exam = panel()
        state = json.loads((FIELD/'11.json').read_bytes())
        shifted = [[v for y in range(80) for v in
                   (rgb[y*240+234:y*240+240]+rgb[y*240:y*240+234])]
                   for rgb in (r['rgb'] for r in exam)]
        seen = session(state['gene'],'describe',shifted,state['saved'])
        self.assertEqual(sum(r['ports']==t['ports'] for r,t in zip(seen,exam)),3)
