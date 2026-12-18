"""Run python -B -m unittest erasure.events.test_events."""
import json
import unittest

from mendel.event_contact import grow, write
from .live import replay
from .school import HERE, run


class Events(unittest.TestCase):
    def test_bad_genome(self):
        for bad in (dict(contact=[True, 1]), dict(contact=[1, 4]),
                    dict(motor=[0]*11), dict(motor=[float("nan")]*12),
                    dict(answer=1)):
            with self.assertRaises(ValueError):
                grow(write() | bad)

    def test_refit(self):
        schools = run()
        self.assertEqual(schools, json.loads((HERE/"results.json").read_bytes()))
        for s in schools:
            self.assertEqual(s["best"]["pair"], [s["copy"]]*2)
            self.assertEqual(s["priced"], s["best"])
            admitted = s["results"]["selected"]["novel"]["admitted"]
            self.assertEqual(admitted[s["copy"]-2], 32)
            self.assertEqual(admitted[3-s["copy"]], 128)
            for mode, role in (("collapse","count"), ("pass","copy")):
                self.assertEqual(s["results"][mode]["probe"]["3"][role], [0]*7)

    def test_isolated_motor(self):
        rows = replay(json.loads((HERE/"results.json").read_bytes()))
        self.assertEqual(rows, json.loads((HERE/"live.json").read_bytes()))
        for row in rows:
            self.assertEqual(row["selected"], row["untrained"])
            for arm, expected in (("selected",16), ("cut",12), ("swap",4), ("silent",0)):
                self.assertEqual(sum(r["both"] for r in row[arm]), expected)
