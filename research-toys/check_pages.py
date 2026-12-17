"""Run python research-toys/check_pages.py with Chrome and Playwright installed."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    for folder in sorted((root / "research-toys").glob("pulse-*")):
        genome = json.loads((folder / "toy.genome.json").read_text(encoding="utf8"))
        for width in (390, 1280):
            for mode in ("light", "dark"):
                page = browser.new_page(viewport={"width":width, "height":820},
                                        offline=True, color_scheme=mode, reduced_motion="reduce")
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.set_default_timeout(5000)
                page.goto((root / "docs" / folder.name / "index.html").as_uri())
                page.locator("#toy-length").press("Home")
                board = page.locator("#stage")
                result = page.locator("#result")
                board.click()
                page.locator("#step").click()
                first = result.inner_text()
                assert "Tick 2" in first, first
                page.locator("#restart").click()
                page.locator("#pulse").click()
                page.locator("#step").click()
                assert result.inner_text() == first
                page.get_by_text("Try another connection").click()
                old = board.evaluate("c => c.toDataURL()")
                page.get_by_text("Change drawing").click()
                assert result.inner_text() == first and old != board.evaluate("c => c.toDataURL()")
                with page.expect_download() as save:
                    page.get_by_text("Save toy genome").click()
                assert json.loads(save.value.path().read_text(encoding="utf8")) == dict(
                    genome, style="pen" if genome["style"] == "facets" else "facets")
                select = page.get_by_label("Tested connections")
                if select.locator("option").count() > 1:
                    select.select_option(index=1 if select.input_value() == "0" else 0)
                    assert "Tick 0" in result.inner_text()
                page.locator("#pause").click()
                page.wait_for_function("document.querySelector('#result').value.startsWith('Tick 5 ')")
                page.locator("#pause").click()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                assert not errors, errors
                print(folder.name,width,mode,first)
                page.close()
    browser.close()
