"""Radio-free contract test. The scanner module itself is a stand-in."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from sphero.check_light_compass import Body
from . import store, body


class Contact(unittest.TestCase):
    def test_stationary(self):
        with TemporaryDirectory() as tmp:
            h = Path(tmp)/"fixture"
            store.create(h)
            toy = Body()
            toy.name, toy.address = "SB-fixture","local"
            modules = {"spherov2":SimpleNamespace(scanner=SimpleNamespace(find_toys=lambda **_: [toy])),
                       "spherov2.toy.bolt":SimpleNamespace(BOLT=Body)}
            with patch.dict("sys.modules",modules):
                with self.assertRaises(ValueError):
                    store.episode(h,address="other")
                self.assertEqual(toy.commands,[])
                with patch.object(body.recorder.time,"monotonic",side_effect=[10,15,20,25]):
                    summary = store.episode(h,address="local")
                self.assertEqual(summary["lux_medians"],[200,30,198])
                self.assertEqual(toy.commands[-2:],["disabled","closed"])
                self.assertNotIn("spin",toy.commands)
                self.assertEqual(store.replay(h)["age"],3)
                view = store.view(h)
                self.assertEqual(view["physical_ms"],10000)
                self.assertTrue(all(r["motor_accepted"] is None for r in view["history"]))
                with self.assertRaises(ValueError):
                    store.step(h)
                toy.enable = lambda *channels:None
                with self.assertRaises(TimeoutError):
                    store.episode(h,address="local")
                self.assertEqual(toy.commands[-2:],["disabled","closed"])
                self.assertEqual(store.replay(h)["age"],3)
                partial = min(h.glob("contact-*"),key=lambda p:p.stat().st_size)
                with self.assertRaises(ValueError):
                    list(body.read_record(partial))
