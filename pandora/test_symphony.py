"""Small offline controls for the branch and velocity ports."""
import unittest
from mendel import hemispheres
from .symphony import grow, worker, life, motor


class Symphony(unittest.TestCase):
    def test_bad_family(self):
        card=hemispheres.symphony()
        card['organ']['families'][0][0]=1
        with self.assertRaises(ValueError):
            hemispheres.grow(card)

    def test_paths(self):
        cfg=grow()
        with worker(cfg) as run:
            tape=life(run,83,36)[0][0]
            def trial(**cuts):
                run(reset=True,cut=cuts)
                return [run(sample=s) for s,c,h in tape]
            def actions(rows):
                return [motor(c,200,0,0,cap=255)[:2] for c in rows]
            normal=trial()
            isolated=trial(root=True)
            silent=trial(deafferent=True)
            # Other routes, local leaf activity and the input tape stay intact.
            self.assertNotEqual(actions(normal),actions(silent))
            self.assertEqual(isolated,trial(root=True,deafferent=True))
            self.assertEqual(trial(flat=True),trial(flat=True,deafferent=True))
            frozen=trial(freeze=True)
            for i,c in enumerate(frozen):
                v=c['velocity']
                self.assertEqual(v['updates'],0)
                self.assertEqual(v['forecasts'],[v['measured']]*3)
                for j,h in enumerate((1,3,6)):
                    self.assertEqual(normal[i]['velocity']['expected'][j],
                        normal[i-h]['velocity']['forecasts'][j] if i>=h else None)
            self.assertNotEqual(actions(normal),actions(frozen))
            self.assertNotEqual(actions(normal),actions(trial(copy=True)))
            self.assertTrue(all(c['velocity']['updates']>0 for c in normal[1:]))
