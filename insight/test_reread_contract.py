"""Regression controls for the provisional #821 contract."""
from copy import deepcopy
import unittest

from .reread_contract import ROOT, load, passes, measure, OPS, compose, GOAL


class RereadContract(unittest.TestCase):
    def test_missing_supplier(self):
        for op in OPS:
            self.assertFalse(list(compose(GOAL, [x for x in OPS if x != op])))

    def test_drift_is_not_success(self):
        row = dict(answers=[[1,0,1]]*3)
        reply = [1,0,1]*3
        trial = dict(prefix=True,same=False,intact=True,first=reply,silent=reply,
                     again=reply,restart=reply,cutFirst=[None]*9,cutStable=True,cut=[None]*9)
        scores = measure([row],[trial])
        self.assertEqual((scores["complete"],scores["correct_despite_drift"]),(0,1))

    def test_reject_conflation(self):
        proof = load(ROOT/"log/2026-12-19/1341-reread-contract.json")
        for seed in ("11","29","47"):
            r = proof[seed]
            self.assertTrue(passes(r))
            for arm, field in (("forward","cut_stable"),("forward","cut_silent"),
                               ("reverse","silent"),("erosion","silent")):
                mutant = deepcopy(r)
                scores = mutant[arm] if arm=="erosion" else mutant[arm]["scores"]
                scores[field] = 64 - scores[field]
                self.assertFalse(passes(mutant))
