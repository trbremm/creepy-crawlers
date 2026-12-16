"""Workbench integration on a private history and a simulated power reader."""

import json
import os
import threading
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright

from sphero import operation
from sphero.check_operation import trace

from . import needs
from .server import build_server


def check(browser, server, width, battery):
    page = browser.new_page(viewport={"width": width, "height": 850})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    origin = "http://" + server.host
    page.goto(origin)
    expect(page.locator("#robotName")).to_have_text("T1")
    page.click("#motorMode")
    expect(page.locator("#signal")).to_contain_text("Forward")
    page.click("#brainEvent")
    page.click("#brainStep")
    expect(page.locator("#signal")).to_contain_text("Reverse")
    page.click("#brainReset")
    expect(page.locator("#signal")).to_contain_text("Forward")
    assert battery.call_count == 0
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.evaluate(
        "document.querySelector('nav').scrollWidth <= document.querySelector('nav').clientWidth"
    )
    page.click("#checkBattery")
    expect(page.locator("#batteryValue")).to_have_text("Low")
    expect(page.locator("#chargerValue")).to_have_text("Charging")
    battery.assert_called_once_with(2)
    page.click('[data-view="needs"]')
    page.select_option("#stateFilter", "resolved")
    expect(page.locator("#noRows")).to_be_visible()
    page.select_option("#stateFilter", "seeking help")
    expect(page.locator("#records > details:visible")).to_have_count(1)
    page.click('[data-view="sessions"]')
    page.click("#sessionList a:first-child")
    expect(page.locator("#condition")).to_contain_text("T1")
    expect(page.locator("#frame")).to_contain_text("Frame 11")
    page.locator("#scrub").fill("3")
    expect(page.locator("#frame")).to_contain_text("Frame 3")
    assert not errors, errors
    page.close()
    battery.reset_mock()
    print(width, "power, filters, saved session and scrubbing passed")


if __name__ == "__main__":
    with (
        TemporaryDirectory() as tmp,
        patch.dict(os.environ, PANDORA_NEEDS_DB=str(Path(tmp) / "db")),
        build_server({}) as server,
        sync_playwright() as pw,
        patch(
            "pandora.workbench.battery",
            return_value={
                "state": "LOW",
                "charger": "CHARGING",
                "voltage": 3.64,
                "at": 12345,
            },
        ) as battery,
    ):
        for mode in ("observe", "pulse"):
            path = Path(tmp) / mode
            path.write_text("".join(json.dumps(r) + "\n" for r in trace(mode)))
            run = operation.review(path)
        with needs.database() as db:
            operation.rename(db, run["body"], "T1")
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel="chrome", headless=True)
        try:
            for w in (1280, 390, 320):
                check(browser, server, w, battery)
        finally:
            browser.close()
            server.shutdown()
