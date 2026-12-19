import unittest
from .compass import Arena
from .cord import study
from .hemispheres import worker


class Audit(unittest.TestCase):
    def test_shadow_never_changes_a_vote_or_memory(self):
        config=study()
        arena=Arena('yang',71)
        cmd=dict(speed=0.,heading=0.)
        changes=0
        with worker() as base, worker() as probe:
            for audit,call in enumerate((base,probe)):
                call(**config,cut=dict(rebid=True,offset=True,reverse=True,audit=bool(audit)))
            for _ in range(120):
                sample=arena.advance(cmd,.1)
                cmd=base(sample=sample)
                alt=probe(sample=sample)
                if alt['vote']:
                    choices=alt['vote'].pop('probes')
                    self.assertEqual(len(choices),3)
                    changes+=any(q['joint']!=cmd['vote']['joint'] for q in choices)
                self.assertEqual(alt,cmd)
            self.assertEqual(base(save=True),probe(save=True))
            self.assertGreater(changes,0)
