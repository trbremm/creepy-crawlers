"""Exercise the delivered offline page in Chrome. Run from repository root."""
from pathlib import Path
from playwright.sync_api import sync_playwright


def exercise(page):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto((Path.cwd()/"docs/volume/bodies.html").as_uri())
    assert page.inner_text("#pause") == "Play", errors
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    for kind in ["ciliate", "polyp", "larva", "flatworm", "nematode"]:
        page.click("#"+kind)
        page.click("#step")
        page.click("#step")
        base = page.evaluate("sim.raw")
        page.click("#reset")
        page.click("#action")
        page.click("#step")
        page.click("#step")
        assert page.evaluate("sim.raw") != base, kind
        page.click("#clear")
        assert not page.evaluate("sim.cue.on")
        page.locator("canvas").click(position={"x": 85, "y": 88})
        assert page.evaluate("sim.cue.on")
        page.click("#pause")
        page.wait_for_function("sim.t > 3", timeout=2500)
        page.click("#pause")
    assert not errors, errors


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        for width in [1280, 390]:
            tab = browser.new_page(viewport={"width": width, "height": 850}, reduced_motion="reduce")
            exercise(tab)
            print(width, "passed")
            tab.close()
        browser.close()
