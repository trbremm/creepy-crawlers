"""Check the replay at desktop and phone widths."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE=Path(__file__).parent.resolve()


def check(browser,width):
    p=browser.new_page(offline=True,viewport=dict(width=width,height=920))
    p.set_default_timeout(5000)
    errors=[]
    p.on("pageerror",lambda e: errors.append(str(e)))
    p.goto((HERE.parent/"docs/argiope/play.wing-modes.html").as_uri())
    assert not errors,errors
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    selects=p.locator("#settings select")
    canvas=p.locator("#trial")
    def picture():
        return canvas.evaluate("c=>c.toDataURL()")
    start=picture()
    for i,message in enumerate(("recover","sweep","intended","leaves")):
        selects.nth(0).select_option(index=i)
        assert message in p.locator("#reading").inner_text()
        if i==1 and width==1240:
            canvas.screenshot(path=str(HERE/"wing-modes.png"))
    for j in (1,2):
        before=picture()
        selects.nth(j).select_option(index=1)
        assert picture()!=before
    p.locator("#settings input").press("End")
    assert "Sample 64" in p.locator("#reading").inner_text()
    p.click("#restore")
    assert picture()==start and not errors,errors
    print(width,"four rates, phase, specimen, scrub and reset passed")
    p.close()


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (1240,390):
            check(browser,width)
        browser.close()
