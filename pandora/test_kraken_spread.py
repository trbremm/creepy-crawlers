"""Audit the archived pairs without giving any score to the swimmer."""
import json
import unittest
from .kraken_spread import ARMS, ROOT


class KrakenSpread(unittest.TestCase):
    def test_pairs(self):
        record=json.loads((ROOT/'log/2026-12-18/2148-kraken-spread.json').read_bytes())
        rows=record['rows']
        key={(r['seed'],r['world'],r['bits'],r['arm']):r for r in rows}
        self.assertEqual(len(key),len(rows))
        self.assertEqual(len(rows),192)
        for seed in range(3):
            for world in [1,-1]:
                for bits in range(8):
                    original,reverse,early,late=[key[seed,world,bits,a] for a in ARMS]
                    for r in (original,reverse,early,late):
                        self.assertEqual(r['target'],world*(1 if bits.bit_count()>=2 else -1))
                        self.assertEqual(r['spread'],sum(g*g for g in r['pattern']))
                        self.assertEqual(r['rival'],r['target']*(-1 if r is early else 1))
                    self.assertEqual(original['pose'],reverse['pose'])
                    self.assertEqual(early['pose'],late['pose'])
                    for j in range(0,6,2):
                        a,b=original['pattern'][j:j+2]
                        self.assertEqual(reverse['pattern'][j:j+2],[b,a])
                        self.assertEqual(early['pattern'][j:j+2],[a+35,b])
                        self.assertEqual(late['pattern'][j:j+2],[a,b+35])
        for arm in ARMS:
            xs=[r for r in rows if r['arm']==arm]
            self.assertEqual(record['scores'][arm]['held'],sum(
                r['first']==r['target'] and r['held']>=25 for r in xs))
