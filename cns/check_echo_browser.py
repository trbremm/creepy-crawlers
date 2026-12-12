"""Exercise the local toy without a server or hardware."""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright


def check():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome",headless=True)
        page = browser.new_page(viewport={"width":1200,"height":900})
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        toy = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/"docs/bolt/echo.html"
        page.goto(toy.as_uri())
        page.set_default_timeout(4000)
        assert not errors, errors
        def sample(tick):
            page.locator("#time").fill(str(tick))
            with page.expect_download() as d:
                page.click("#save")
            return json.loads(d.value.path().read_text())["rows"][tick]
        assert sample(221)["projection"]<0
        page.select_option("#pattern","1")
        assert sample(185)["projection"]>0
        page.select_option("#mode","fed")
        assert sample(185)["projection"]<0
        page.select_option("#mode","tired")
        assert abs(sample(185)["projection"])<.005
        page.select_option("#floor","slick")
        page.click("#board",position={"x":40,"y":80})
        page.select_option("#pattern","0")
        assert sample(200)["projection"]==0
        for width in (390,1200):
            page.set_viewport_size({"width":width,"height":860})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        assert not errors, errors
        browser.close()
        print("Chrome replay, save, quiet, three needs, two sizes passed")


if __name__=="__main__":
    check()
