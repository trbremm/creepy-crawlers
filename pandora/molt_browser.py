from playwright.sync_api import sync_playwright
from .shadow_page import LAB

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome")
    for width in (1250,390):
        page=browser.new_page(viewport={"width":width,"height":850},offline=True,has_touch=True)
        errors=[]
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto((LAB/"molt.html").as_uri())
        assert not errors, errors
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.tap("#skip")
        print(width,page.inner_text("#status"))
        assert "4 s" in page.inner_text("#status")
        assert "107 of 107" in page.inner_text("#proof")
        page.tap("#block")
        assert "exchanging" in page.inner_text("#status")
        if width>500:
            page.screenshot(path="first-molt-gated/lab.png")
        page.select_option("#origin","independent")
        page.tap("#skip")
        assert "71.7 s" in page.inner_text("#status")
        page.select_option("#mode","fixed")
        page.tap("#skip")
        assert "Waiting" in page.inner_text("#status")
        assert not errors,errors
        page.close()
    browser.close()
