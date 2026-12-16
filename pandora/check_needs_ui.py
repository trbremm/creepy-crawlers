"""Exercise backlog controls on the real loopback page with an isolated fixture."""

import tempfile
import threading
from pathlib import Path
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright

from . import needs
from .server import build_server
from .test_needs import scripted, trial


def check(browser, server, width):
    page = browser.new_page(
        viewport={"width": width, "height": 850}, permissions=["clipboard-read", "clipboard-write"]
    )
    page.set_default_timeout(12000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto("http://" + server.host)
    expect(page.locator("#appeal")).to_contain_text("reach eight")
    page.locator("#appeal button").first.click()
    expect(page.locator("#needsStatus")).to_have_text("Copied locally")
    assert "reach eight" in page.evaluate("navigator.clipboard.readText()")
    page.locator("#appeal").get_by_text("Defer").click()
    expect(page.locator("#appeal")).to_contain_text("No outstanding")
    page.reload()
    page.locator("#backlog > summary").click()
    page.locator("#records > details > summary").first.click()
    page.get_by_text("Resume and review").click()
    expect(page.locator("#appeal")).to_contain_text("reach eight")
    page.get_by_text("Inspect attempts and evidence").first.click()
    expect(page.locator("#records pre").first).to_contain_text("Increment")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator("input").fill("zyxwvutsrqponm")
    page.locator("form button").click()
    expect(page.locator("#backlog > summary")).to_contain_text("2")
    assert not errors, errors
    page.close()
    print(width, "copy, defer, reload, review, evidence, unmatched chat passed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d, sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        for width in (1280, 390):
            with (
                patch.object(needs, "location", return_value=Path(d) / str(width)),
                build_server({}) as server,
            ):
                with needs.database() as db:
                    needs.inspect_need(db, None, needs.remember(db, trial()), scripted())
                threading.Thread(target=server.serve_forever, daemon=True).start()
                try:
                    original = needs.review
                    with patch.object(
                        needs,
                        "review",
                        lambda db, entries, k, original=original: original(db, None, k, scripted()),
                    ):
                        check(browser, server, width)
                finally:
                    server.shutdown()
        browser.close()
