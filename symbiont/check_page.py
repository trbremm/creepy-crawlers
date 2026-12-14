"""Optional Playwright audit. Run from repository root with installed Chrome."""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv)>1 else Path("docs/symbiont/index.html").resolve().as_uri()
records = json.loads(Path("symbiont/evidence.json").read_text())["records"]
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    for width in (1280,390):
        for theme in ("light","dark"):
            page = browser.new_page(viewport=dict(width=width,height=890),color_scheme=theme)
            errors = []
            page.on("pageerror",lambda e: errors.append(str(e)))
            if len(sys.argv) == 1:
                page.route("https://**/*",lambda route: route.abort())
            page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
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
            page.select_option("#adapter","C")
            for pair, verdict in (("10","Correct"),("11","Miss"),("10","Correct")):
                page.select_option("#pair",pair)
                page.click("#play")
                assert verdict in page.inner_text("#verdict")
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
