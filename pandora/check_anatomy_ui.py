"""Visit the delivered Pandora UI without reading the owner's backlog."""

import tempfile
import threading
from pathlib import Path
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright

from .catalog import catalog
from .server import build_server


def check(browser, server, width):
    page = browser.new_page(viewport={"width": width, "height": 850})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_default_timeout(12000)
    page.goto("http://" + server.host)
    page.locator("#organs > summary").click()
    expect(page.locator("#organs")).to_contain_text("Introspection")
    page.locator("input").fill("unfinished question")
    page.locator("[data-view=shelf]").click()
    page.locator("#specialists summary").filter(has_text="Freud").click()
    page.locator("#specialists details[open] button").click()
    target = page.locator("#evidence-freud")
    expect(target.locator("pre")).to_contain_text('"records": 6')
    target.get_by_text("disconnected", exact=True).click()
    expect(target.locator("pre")).to_contain_text('"records": 0')
    target.get_by_text("restored", exact=True).click()
    expect(target.locator("pre")).to_contain_text('"records": 6')
    for view in ("home", "shelf", "lab"):
        page.locator("[data-view=" + view + "]").click()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        if view == "home":
            expect(page.locator("input")).to_have_value("unfinished question")
    page.locator("#archive summary").filter(has_text="Singularity").click()
    expect(page.locator("#archive details[open]")).to_contain_text("Pascal")
    page.get_by_text("Review 010", exact=True).click()
    expect(page.locator("article").last).to_contain_text("challenge")
    assert not errors, errors
    page.close()
    print(width, "views, preserved draft, trace, controls, library and replay passed")


if __name__ == "__main__":
    with (
        tempfile.TemporaryDirectory() as folder,
        patch("pandora.needs.location", return_value=Path(folder) / "test.db"),
        build_server(catalog()) as server,
        sync_playwright() as pw,
    ):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel="chrome", headless=True)
        try:
            for width in (1280, 390):
                check(browser, server, width)
        finally:
            browser.close()
            server.shutdown()
