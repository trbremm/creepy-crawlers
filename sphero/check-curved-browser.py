"""Run with Playwright and Chrome against a local or published arena URL."""
import sys
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    page.goto(sys.argv[1])
    assert page.locator("#stones").is_checked()
    page.locator("#edit-stones").click()
    canvas = page.locator("#arena")
    size = canvas.bounding_box()
    for count in (4, 3):
        canvas.click(position={"x": size["width"]*.8, "y": size["height"]*.75})
        assert f"{count} on the floor" in page.locator("#status").inner_text()
    page.locator("#edit-stones").click()
    arena = page.locator("#arena")
    for mode, hits, queries in [("both", 1, 0), ("both", 0, 4), ("quiet-down", 1, 0),
                                ("quiet-up", 1, 0), ("both", 0, 4)]:
        page.locator("#reset").click()
        page.locator("#tree-mode").select_option(mode)
        box = arena.bounding_box()
        arena.click(position={"x": box["width"]*.25, "y": box["height"]*.327})
        page.wait_for_function("document.querySelector('#auto-count').textContent==='1 / 1'", timeout=25000)
        contacts = page.locator("#stone-state").inner_text()
        state = page.locator("#tree-state").inner_text()
        print(mode, ascii(contacts), ascii(state))
        assert f"memory {hits} /" in contacts and f"{queries} places" in state
        assert state.count("●") == 1
    page.locator("#reset").click()
    page.locator("#forget-terrain").click()
    assert "0 places" in page.locator("#terrain-count").inner_text()
    assert "Waiting" in page.locator("#tree-state").inner_text()
    assert not errors, errors
    browser.close()
