"""Check both actual prints against all 442 expected five-tone values."""
import base64
import json
import sys
from playwright.sync_api import sync_playwright
from .pebble import HOME,ROOT


def check(browser,width):
    expected=json.loads((HOME/"stone.json").read_bytes())["expected"]
    page=browser.new_page(offline=True,viewport=dict(width=width,height=800))
    errors=[]
    page.on("pageerror",lambda err:errors.append(str(err)))
    page.goto((ROOT/"docs/argiope/play.escher-paper.html").as_uri()+"#pebble")
    canvas=page.locator("#pebble canvas")
    normal=canvas.evaluate("c=>c.toDataURL()")
    assert json.loads(canvas.get_attribute("data-tones"))==expected
    for i in [1,2]:
        page.select_option("#stoneMode",index=i)
        assert json.loads(canvas.get_attribute("data-tones"))==[[2,2]]*len(expected)
        assert canvas.evaluate("c=>c.toDataURL()")!=normal
    page.select_option("#stoneMode",index=0)
    assert canvas.evaluate("c=>c.toDataURL()")==normal and not errors,errors
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    if width==1240:
        (HOME/"two-lamps.png").write_bytes(base64.b64decode(normal.split(",")[1]))
    page.close()
    print(width,"passed")


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (1240,390):
            check(browser,width)
        browser.close()
