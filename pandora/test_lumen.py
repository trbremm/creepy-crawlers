"""Exercise the actual offline volume, including the inherited state."""
from unittest import TestCase
from unittest.mock import patch
from . import lumen as study
from mendel import lumen
from .seam_births import worker
from .test_spark_ii import packet


class Lumen(TestCase):
    def test_saved_request_and_genomes(self):
        # Like Spark II, check shared dependencies before starting a full audit.
        class StartTrial(Exception):
            pass

        with patch.object(study, "run", side_effect=StartTrial):
            with self.assertRaises(StartTrial):
                study.verify(study.ROOT / "frankenbolt-lumen")

    def test_validation(self):
        for wide in (False, True):
            card = lumen.write(wide)
            board = lumen.grow(card)
            self.assertEqual(board["inquiry"]["directions"], 12)
            card["recoil"]["strength"] = 200
            with self.assertRaises(ValueError):
                lumen.grow(card)

    def test_contact_and_restart(self):
        card = lumen.write()
        board = lumen.grow(card)
        samples = [packet(i) for i in range(20)]
        samples[0]["ports"]["applied_roll"] = [0, 0]
        with worker("spark_ii1") as old:
            parent = old(lumen.spark_ii1.grow(card["parent"]), None, samples)
        with worker("lumen") as call:
            muted = call(board, None, samples, muteRecoil=True)
            trace = muted["state"].pop("recoil")["trace"]
            self.assertEqual(parent, muted)
            self.assertGreater(trace[0], trace[6])
            frozen = call(board, None, samples, noWrite=True)
            self.assertFalse(any(frozen["state"]["recoil"]["trace"]))
            full = call(board, None, samples)
            self.assertEqual(full["rows"][0]["actions"], parent["rows"][0]["actions"])
            self.assertEqual(full["state"]["recoil"]["trace"], trace)
            self.assertTrue(any(round(a["heading"]*180/3.141592653589793) !=
                                round(b["heading"]*180/3.141592653589793)
                                for a,b in zip(full["rows"], parent["rows"])))
            start = call(board, None, samples[:10])
        with worker("lumen") as fresh:
            end = fresh(board, start["state"], samples[10:])
            self.assertEqual(end["rows"], full["rows"][10:])
            self.assertEqual(end["state"], full["state"])
