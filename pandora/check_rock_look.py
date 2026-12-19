"""Replay both relief heights, all shapes and interventions on the offline page."""
from playwright.sync_api import sync_playwright
from .pebble import ROOT,HOME
import base64
import sys
import json


def check(browser,width):
    scores=json.loads((HOME/"looking.json").read_bytes())
    page=browser.new_page(offline=True,viewport=dict(width=width,height=800))
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto((ROOT/"docs/argiope/play.escher-paper.html").as_uri()+"#look")
    c=page.locator("#look canvas")
    assert not errors,errors
    for height in ("3","1"):
        page.select_option("#rockDepth",height)
        rows=scores[height]["11"]
        for mode in ("live","outline","split","swap","erase"):
            page.select_option("#rockCut",mode)
            total=0
            for code,reference in zip(rows["order"],rows[mode]["rows"],strict=True):
                page.select_option("#rockNumber",index=code)
                value=json.loads(c.get_attribute("data-result"))
                total+=value.pop("errors")
                assert value==reference,(height,mode,code,value,reference)
                if width==1240 and mode=="live" and code==0:
                    data=c.evaluate("c=>c.toDataURL()")
                    (HOME/f"look-{height}.png").write_bytes(base64.b64decode(data.split(",")[1]))
            assert total==rows[mode]["bad_tones"]
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1") and not errors,errors
    print(width,"passed")
    page.close()


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (1240,390):
            check(browser,width)
        browser.close()
