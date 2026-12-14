"""Optional local Chrome smoke check against the delivered page."""
from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).parents[1]/"docs/scavenger/index.html").resolve().as_uri()
with sync_playwright() as pw:
    chrome = pw.chromium.launch(channel="chrome",headless=True)
    for width in (390,1250):
        page = chrome.new_page(viewport={"width":width,"height":920})
        errors = []
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto(url)
        page.click("#probe button")
        assert "Both still fit" in page.inner_text("#report")
        page.click("#ask")
        assert "11 returned" in page.inner_text("#report")
        page.click("#compile")
        page.click("#keep")
        page.select_option("#pair",index=1)
        page.click("#library li:last-child button")
        page.click("#ask")
        assert "01 returned" in page.inner_text("#report")
        page.click("#lab summary")
        for control,expected in [("remove","00"),("restore","01")]:
            page.click("#"+control)
            page.click("#ask")
            assert expected+" returned" in page.inner_text("#report")
        page.click("#four summary")
        for button,n in [("",4),("cut",0),("order",4),("order",0),("cut",4)]:
            if button:
                page.click("#"+button)
            assert f"Found {n} of 4" in page.inner_text("#decision")
        assert not errors,errors
        print(width,"passed")
        page.close()
    chrome.close()
