"""Exercise the actual page locally or on Pages with installed Chrome."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv)>1 else (Path(__file__).resolve().parents[1]/"docs/basis/index.html").as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    for width in (390,1280):
        page = browser.new_page(viewport={"width":width,"height":820})
        errors = []
        page.on("pageerror", lambda e:errors.append(str(e)))
        page.on("response", lambda r:errors.append(r.url) if r.status>=400 else None)
        page.goto(url+"?lab#lab",wait_until="networkidle")
        page.set_default_timeout(5000)
        page.click("#step")
        page.click("#a")
        assert "old 1 · next 1" in page.inner_text("#read")
        page.click("#b")
        assert "next 0" in page.inner_text("#read")
        page.click("#fold")
        page.locator("#gates button",has_text="pick").click()
        page.click("#cut")
        assert "next 0" in page.inner_text("#read")
        page.click("#openPart")
        assert page.is_disabled("#step")
        page.click("#cut")
        page.fill("#dna",'["xor","a","b"]')
        page.click("#compile")
        assert "next 1" in page.inner_text("#read")
        page.locator("#lab button",has_text="Compare").click()
        assert "16 of 16 equal" in page.inner_text("#lab")
        page.locator("#examples button",has_text="Relay").click()
        assert "next 1" in page.inner_text("#read")
        page.click("#q")
        assert "next 0" in page.inner_text("#read")
        assert not errors, errors
        print(width,page.title(),page.inner_text("#read"))
        page.close()
    browser.close()
