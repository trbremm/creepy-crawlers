"""Optional Playwright audit. Run from repository root with installed Chrome."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

url = Path("docs/symbiont/index.html").resolve().as_uri()
records = json.loads(Path("symbiont/evidence.json").read_text())["records"]
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    for width in (1280,390):
        for theme in ("light","dark"):
            page = browser.new_page(viewport=dict(width=width,height=890),color_scheme=theme)
            errors = []
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.route("https://**/*",lambda route: route.abort())
            page.goto(url)
            print(width,theme,errors,page.inner_text("#verdict"))
            assert not errors
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            for host,rows in records.items():
                for row in rows:
                    s = dict(host=host,adapter=host,pair="".join(map(str,row["pair"])),
                             goal=row["target"],secret=row["private"],policy="asked",memory=True)
                    r = page.evaluate("s=>measure(s)",s)
                    assert r["answer"]==row["truth"] and r["state"]==row["trace"]["state"]
            page.select_option("#host","B")
            page.click("#play")
            assert "Miss" in page.inner_text("#verdict")
            page.click("#repair")
            assert "Correct" in page.inner_text("#verdict")
            page.check("#reverse")
            page.click("#play")
            assert "Miss" in page.inner_text("#verdict")
            page.click("#again")
            page.click("#repair")
            page.uncheck("#memory")
            page.click("#play")
            assert "Miss" in page.inner_text("#verdict")
            page.check("#local")
            page.click("#play")
            assert "Correct" in page.inner_text("#verdict")
            page.select_option("#policy","always")
            page.click("#play")
            assert "spoiled" in page.inner_text("#verdict")
            page.select_option("#policy","never")
            page.click("#play")
            assert "Correct" in page.inner_text("#verdict")
            assert not errors
            page.close()
    browser.close()
