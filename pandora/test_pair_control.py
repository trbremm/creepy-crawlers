"""Exercise the phone controls without Bluetooth."""
import os
import threading
import time
import unittest
from unittest.mock import patch

from .remote import Remote
from .server import build_server


def simulated(target,limit,seconds,enabled,report):
    assert seconds is None
    for i in range(300):
        running = [key for key in ("yin","yang") if enabled(key)]
        if not running:
            return
        for key in running:
            report(key,i/10,.05,limit,42,"open")
        time.sleep(.05)


class Controls(unittest.TestCase):
    def test_manual_stop(self):
        pair=Remote().pair
        data=dict(op="start",target="both",limit=10,ticket=pair.ticket)
        for extra in (dict(limit=11),dict(limit=True),dict(speed=1),dict(target="other"),dict(seconds=90)):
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

    def test_web(self):
        from playwright.sync_api import sync_playwright
        with patch("pandora.paired_roll.run",simulated),build_server({}) as server,sync_playwright() as pw:
            server.remote=Remote()
            threading.Thread(target=server.serve_forever,daemon=True).start()
            browser=pw.chromium.launch(**({"channel":"msedge"} if os.name=="nt" else {}))
            try:
                for width,target in [(360,"both"),(1100,"yang"),(390,"yin")]:
                    page=browser.new_page(viewport=dict(width=width,height=820))
                    page.set_default_timeout(5000)
                    page.goto("http://"+server.host+"/pair")
                    page.wait_for_selector(".start:enabled")
                    self.assertLessEqual(page.evaluate("document.body.scrollWidth"),width)
                    page.select_option("#limit","7")
                    self.assertEqual(page.locator("#seconds").count(),0)
                    page.click('.start[data-target="'+target+'"]')
                    page.get_by_text("Peak 7").first.wait_for()
                    if target=="both":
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
