"""Play actual generated studio and compare numeric edits with the offline reference."""
import base64
import json
import sys
import numpy as np
from playwright.sync_api import sync_playwright
from .artist_pair import ROOT


def check(browser,width):
    home=ROOT/"escher/duet"
    expected=json.loads((home/"11-route.json").read_bytes())["art"]["edits"]
    page=browser.new_page(offline=True,viewport=dict(width=width,height=950))
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.set_default_timeout(40000)
    page.goto((ROOT/"docs/argiope/play.escher-wings.html").as_uri()+"#duet")
    assert not errors,errors
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    canvas=page.locator("#braid")
    def check_values(entry):
        actual=json.loads(canvas.get_attribute("data-measurement"))
        assert actual["recipe"]==entry["recipe"]
        np.testing.assert_allclose(actual["result"],entry["pixels"],atol=1e-10,rtol=0)
        return canvas.evaluate("c=>c.toDataURL()")
    first=check_values(expected[0])
    page.select_option("#strand",index=1)
    assert first!=check_values(expected[1])
    page.select_option("#strand",index=0)
    for i in range(1,4):
        page.select_option("#gain",index=i)
        check_values(expected[i+1])
    page.select_option("#gain",index=0)
    page.select_option("#basis",index=1)
    check_values(expected[-1])
    page.select_option("#basis",index=2)
    assert json.loads(canvas.get_attribute("data-measurement"))["recipe"]!=expected[0]["recipe"]
    page.select_option("#basis",index=0)
    assert first==check_values(expected[0]) and not errors
    assert page.inner_text("#probes") and page.inner_text("#reading")
    if width==1240:
        (home/"proof.png").write_bytes(base64.b64decode(first.split(",")[1]))
    page.close()
    print(width,"passed")


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (1240,390):
            check(browser,width)
        browser.close()
