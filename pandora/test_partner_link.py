"""Paired transport and saved-world checks without Bluetooth."""
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path

from sphero.partner_link import Link,colors
from .yang import HOME, identity, compatible, yang, session, load, ROOT
from .roam import rows
from .prism_ir import packet


def intent(code=0):
    return dict(actions=dict(ir=[code,1,0,1,0],front=[2,4,6],back=[1,3,5]))


class Pair(unittest.TestCase):
    def setUp(self):
        self.sent=[]
        def record(toy,key,rgb):
            self.sent.append((key,rgb))
            return rgb
        self.link=Link(dict(yin=None,yang=None),writer=record)

    def tearDown(self):
        self.link.close()

    def sample(self,key):
        return self.link.inputs(key,packet(0,[0,0]))["ports"]

    def test_delivery(self):
        self.link.outputs("yin",intent(0))
        self.assertNotIn("message",self.sample("yang"))
        self.link.outputs("yang",intent(255))
        self.assertEqual(self.sample("yang")["message"],[0])
        self.assertEqual(self.sample("yin")["message"],[7])
        self.assertNotIn("message",self.sample("yin"))
        for key in ("yin","yang"):
            if key in self.link.pending:
                self.link.pending[key].result()
            self.assertEqual(self.sample(key)["applied_leds"],colors(key,intent()["actions"]))
        self.assertIn(("yang",[2,4,6,0,0,5]),self.sent)

    def test_clock_drift_and_cleanup(self):
        with patch("sphero.partner_link.monotonic",return_value=1):
            for _ in range(7):
                self.link.outputs("yin",intent(128))
            self.link.outputs("yang",intent())
        with patch("sphero.partner_link.monotonic",return_value=1.15):
            self.assertEqual(self.sample("yang")["message"],[4])
        self.link.finish("yin")
        self.assertIn(("yin",[0]*6),self.sent)
        self.assertNotIn(("yang",[0]*6),self.sent)

    def test_stale(self):
        with patch("sphero.partner_link.monotonic",return_value=0):
            self.link.outputs("yin",intent())
            self.link.outputs("yang",intent())
        self.assertNotIn("message",self.sample("yang"))

    def test_yang_hook(self):
        data=[r for r in rows(ROOT/"pandora/sprk-first.jsonl") if r["event"]=="sample"]
        with TemporaryDirectory() as home:
            with session("test",Path(home),link=self.link) as sense:
                for r in data[:3]:
                    self.link.outputs("yin",intent(128))
                    sense(r)
            self.assertEqual(data[1]["perceived"]["ports"]["message"],[4])
            self.assertEqual(len(data[1]["link"]["rgb"]),6)
            with session("test",Path(home)) as sense:
                sense(data[0])

    def test_recorded_link(self):
        folder=ROOT/"frankenbolt-partner-link"
        for seed in range(1601,1607):
            ticks=load(folder/f"{seed}.json")
            for n,tick in enumerate(ticks):
                for i,b in enumerate(tick["row"]):
                    peer=ticks[n-1]["row"][1-i]["tx"] if n else None
                    self.assertEqual(b["rx"],peer[0] if peer else None)
                    self.assertEqual(b["led"],ticks[(n-1)//4*4]["row"][i]["rgb"] if n else None)
                    if i:
                        self.assertEqual(b["rgb"][3:5],[0,0])

    def test_memory_version(self):
        from .yang_versions import ROLL
        self.assertTrue(compatible(ROLL,identity(yang())))
        self.assertFalse(compatible("unknown",identity(yang())))
