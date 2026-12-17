"""Optional browser smoke test. Run with python chorus-pack/check_toy.py."""
from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).resolve().parents[1] / "docs/stream-memory/index.html").as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    for width in (390, 1280):
        for theme in ("light", "dark"):
            page = browser.new_page(viewport={"width": width, "height": 850}, color_scheme=theme)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(url)
            assert not errors, errors
            result = page.locator("#result")
            canvas = page.locator("canvas#stage")
            assert "12.01" in result.inner_text(), result.inner_text()
            before = canvas.screenshot()
            page.locator("#controls button").last.click()
            assert "35.49" in result.inner_text() and "5.91" in result.inner_text()
            after = canvas.screenshot()
            assert before != after
            page.locator("#toy-delay").press("End")
            assert "delay 30" in result.inner_text() and after != canvas.screenshot()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert not errors, errors
            print(width, theme, result.inner_text())
            page.close()
    browser.close()
