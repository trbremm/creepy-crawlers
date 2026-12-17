"""Exercise the actual local delivery. Requires Playwright and Chromium or Edge."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"


def check(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 850})
    page.set_default_timeout(5000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))

    def visit(path):
        page.goto((DOCS / path).as_uri())
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), path
        if "--shots" in sys.argv:
            page.screenshot(path=f"{Path(path).stem}-{width}.png")

    visit("argiope/index.html")
    ink = page.locator("#weaver").evaluate("c => c.toDataURL()")
    page.fill("#find", "delayed link")
    assert ink != page.locator("#weaver").evaluate("c => c.toDataURL()")
    page.fill("#find", "directed readout")
    assert page.locator("[data-terms]:visible").count() == 1
    page.click("[data-terms]:visible")
    page.wait_for_function("document.querySelector('#say')?.innerText.includes('323')")
    page.click('[data-w="balanced"]')
    balanced = page.inner_text("#say")
    assert "stays still" in balanced, balanced
    page.click('[data-w="numbered"]')
    page.wait_for_function("document.querySelector('#say')?.innerText.includes('323')")
    page.click("#roll")
    assert "After rolling" in page.inner_text("#say")
    visit("argiope/index.html")
    page.fill("#find", "site-volume-smooth")
    page.click("[data-terms]:visible")
    assert page.url.endswith("volume/smooth.html")
    before = page.locator("#board").evaluate("c => c.toDataURL()")
    page.locator("#gain").press("Home")
    page.wait_for_function("document.querySelector('#strength').textContent.includes('0.8')")
    assert before != page.locator("#board").evaluate("c => c.toDataURL()")
    visit("frankenbolt/heading.html")
    page.click('a[href$="first-heading.html"]')
    assert page.locator("tbody tr").count() == 5
    visit("argiope/first-heading.html")
    page.click("article details summary")
    assert "sha256" in page.inner_text(".cc-pre")
    visit("volume/checkerboard.html")
    page.wait_for_function("document.querySelector('#check')?.innerText.includes('6 of 6')")
    page.click("#pause")
    for slow in (False, True):
        page.set_checked("#slow", slow)
        page.evaluate("() => {for(let i=0;i<18;i++) document.querySelector('#step').click()}")
        assert page.inner_text("#beat") == f"every {8+slow} ticks"
    assert "6 of 6" in page.inner_text("#check")
    visit("argiope/slow-link.html")
    assert page.locator("tbody tr").count() == 5
    visit("argiope/one-description.html")
    assert page.locator("tbody tr").count() >= 2
    assert not errors, errors
    print(width, "px: heading, balance, roll, clock, evidence, search OK")
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (1240, 390):
            check(browser, width)
        browser.close()
