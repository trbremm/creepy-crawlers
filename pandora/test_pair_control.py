"""Exercise the phone controls without Bluetooth."""
import threading
import time
import unittest
from unittest.mock import patch

from .pair_brains import YIN, YANG
from .remote import Remote
from .server import build_server


def simulated(target,limit,seconds,enabled,report,*,brains=None):
    assert seconds is None
    for i in range(300):
        running = [key for key in ("yin","yang") if enabled(key)]
        if not running:
            return
        for key in running:
            report(key,i/10,.05,limit(),42,"open",[.04,.03])
        time.sleep(.05)


class Controls(unittest.TestCase):
    def test_motor_range(self):
        from sphero import hardware, roam
        from .yang_roll import GAIN, RollGate
        self.assertEqual(Remote().pair.snapshot()["limit"],255)
        intent=dict(speed=1,heading=.5)
        for limit in range(256):
            self.assertEqual(roam.encode(intent,0,limit)[0],limit)
            gate=RollGate()
            gate.motor_limit=limit
            gate.still=7
            command=gate.apply(dict(t=1,position=[0,0],velocity=[0,0]),8,intent)
            self.assertEqual(hardware.encode(command,GAIN,0,0,cap=limit)[0],limit)
        self.assertEqual(hardware.encode(intent,GAIN,0,0)[0],30)
        self.assertEqual(roam.encode(dict(speed=.01,heading=0),0,255)[0],9)

    def test_path(self):
        pair=Remote().pair
        with patch("pandora.paired_roll.run",simulated):
            pair.request(dict(op="start",target="both",limit=7,ticket=pair.ticket))
            try:
                time.sleep(.25)
                for r in pair.snapshot()["readings"].values():
                    self.assertAlmostEqual(r["distance"],r["t"]*5)
                    self.assertEqual(r["path"][-1],[round(r["t"]*4,2),round(r["t"]*3,2)])
            finally:
                pair.request(dict(op="stop"))
                time.sleep(.15)

    def test_manual_stop(self):
        pair=Remote().pair
        data=dict(op="start",target="both",limit=10,ticket=pair.ticket)
        for extra in (dict(limit=-1),dict(limit=256),dict(limit=1.5),dict(limit=True),dict(speed=1),dict(target="other"),dict(seconds=90)):
            with self.assertRaises(ValueError):
                pair.request(dict(data,**extra))
        with patch("pandora.paired_roll.run",simulated):
            start=pair.request(data)
            with self.assertRaises(ValueError):
                pair.request(data)
            self.assertTrue(start["continuous"])
            self.assertTrue(pair.live("yin"))
            pair.request(dict(op="stop"))
            self.assertFalse(pair.live("yang"))
            self.assertFalse(pair.live("yin"))
            time.sleep(.15)
            self.assertFalse(pair.active)

    def test_selection(self):
        with patch("pandora.pair_control.catalogue",return_value=dict(yin=YIN,yang=YANG)):
            pair=Remote().pair
        cmd=dict(op="brain",target="yin",brain="spark_ii1",ticket=pair.ticket)
        for extra in (dict(target="both"),dict(target="yang"),dict(brain="unknown"),
                      dict(brain=[]),dict(ticket="old"),dict(speed=100)):
            with self.assertRaises(ValueError):
                pair.request(dict(cmd,**extra))
        pair.request(cmd)
        with self.assertRaises(ValueError):
            pair.request(cmd)
        self.assertFalse(pair.active)
        self.assertEqual(pair.snapshot()["brains"]["yin"],"spark_ii1")
        with patch("pandora.paired_roll.run",side_effect=simulated) as runner:
            try:
                pair.request(dict(op="start",target="both",limit=7,ticket=pair.ticket))
                time.sleep(.15)
                self.assertEqual(runner.call_args.kwargs["brains"]["yin"],"spark_ii1")
                with self.assertRaises(ValueError):
                    pair.request(dict(cmd,brain="spark_ii",ticket=pair.ticket))
            finally:
                pair.request(dict(op="stop"))
                time.sleep(.15)

    def test_web(self):
        from playwright.sync_api import sync_playwright
        with patch("pandora.paired_roll.run",simulated),build_server({}) as server,sync_playwright() as pw:
            with patch("pandora.pair_control.catalogue",return_value=dict(yin=YIN,yang=YANG)):
                server.remote=Remote()
            threading.Thread(target=server.serve_forever,daemon=True).start()
            browser=pw.chromium.launch(channel="msedge")
            try:
                for width,target in [(360,"both"),(1100,"yang"),(390,"yin")]:
                    page=browser.new_page(viewport=dict(width=width,height=820))
                    page.set_default_timeout(5000)
                    page.goto("http://"+server.host+"/pair")
                    page.wait_for_selector(".start:enabled")
                    self.assertLessEqual(page.evaluate("document.body.scrollWidth"),width)
                    self.assertEqual(page.locator("#limit").input_value(),"255")
                    for key,choice in (("yin","spark_ii1"),("yang","motion")):
                        pick=page.locator("#"+key+"Brain")
                        pick.select_option(choice)
                        page.wait_for_selector("#"+key+"Brain:enabled")
                        self.assertEqual(server.remote.pair.brains[key],choice)
                        self.assertFalse(server.remote.pair.active)
                    page.reload()
                    page.wait_for_selector("#yinBrain:enabled")
                    self.assertEqual(page.locator("#yinBrain").input_value(),"spark_ii1")
                    self.assertEqual(page.locator("#yangBrain").input_value(),"motion")
                    page.locator("#limit").fill("7")
                    self.assertEqual(page.locator("#seconds").count(),0)
                    page.click('.start[data-target="'+target+'"]')
                    page.get_by_text("Peak 7").first.wait_for()
                    self.assertTrue(page.locator("#yinBrain").is_disabled())
                    self.assertTrue(page.locator("#yangBrain").is_disabled())
                    if target=="both":
                        page.locator("#limit").fill("255")
                        page.get_by_text("Motor 255",exact=True).first.wait_for()
                        page.locator("#limit").fill("0")
                        page.get_by_text("Motor 0",exact=True).first.wait_for()
                        self.assertTrue(server.remote.pair.active)
                        self.assertGreater(len(server.remote.pair.snapshot()["readings"]["yin"]["path"]),1)
                        self.assertLessEqual(page.evaluate("document.body.scrollWidth"),width)
                        page.wait_for_timeout(1750)
                        page.click('.stop[data-target="yin"]')
                        page.wait_for_timeout(120)
                        self.assertFalse(server.remote.pair.live("yin"))
                        self.assertTrue(server.remote.pair.live("yang"))
                    if target=="yin":
                        page.goto("about:blank")
                        page.wait_for_timeout(2000)
                        self.assertTrue(server.remote.pair.live("yin"))
                        page.goto("http://"+server.host+"/pair")
                        page.get_by_text("Peak 7").first.wait_for()
                    page.click("#all")
                    page.wait_for_selector(".start:enabled")
                    self.assertFalse(server.remote.pair.active)
                    page.close()
            finally:
                browser.close()
                server.shutdown()
