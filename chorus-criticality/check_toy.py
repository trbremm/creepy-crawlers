"""Run python chorus-criticality/check_toy.py with Chrome and Playwright installed."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).resolve().parents[1] / "docs/play-chorus-criticality/index.html").as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    for width in (390, 1280):
        for theme in ("light", "dark"):
            page = browser.new_page(viewport={"width": width, "height": 850}, color_scheme=theme,
                                    reduced_motion="reduce", offline=True)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.set_default_timeout(6000)
            page.goto(url)
            assert not errors, errors
            canvas = page.locator("#stage")
            result = page.locator("#result")
            def click(name):
                page.locator("#" + name).click()
            def tap(x, y):
                box = canvas.bounding_box()
                canvas.click(position={"x": x * box["width"]/900, "y": y * box["height"]/540})
            def pixels():
                return canvas.evaluate("c => c.toDataURL()")
            tap(450, 280)
            assert "0 taps" in result.inner_text()
            tap(331, 292)
            assert "0.0000" in result.inner_text() and "1 tap" in result.inner_text()
            for _ in range(5):
                click("step")
            win, ink = result.inner_text(), pixels()
            assert "1 lit" in win, win
            page.get_by_role("button", name="Draw with facets").click()
            assert pixels() != ink and result.inner_text() == win
            with page.expect_download() as save:
                page.get_by_text("Save toy genome").click()
            genes = json.loads(Path(__file__).with_name("toy.genome.json").read_text(encoding="utf8"))
            assert json.loads(save.value.path().read_text(encoding="utf8")) == dict(genes, style="facets")
            click("step")
            after = result.inner_text()
            click("restart")
            tap(331, 292)
            for _ in range(6):
                click("step")
            assert result.inner_text() == after
            click("restart")
            page.get_by_role("button", name="Loud").click()
            click("pulse")
            for _ in range(5):
                click("step")
            assert "0 lit" in result.inner_text()
            page.locator("#toy-power").press("Home")
            assert page.locator("#toy-power").input_value() == "1"
            click("pause")
            page.wait_for_function("document.querySelector('#result').innerText.includes('Faded')", timeout=15000)
            click("pause")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert not errors, errors
            print(width, theme, win, result.inner_text())
            page.close()
    browser.close()
