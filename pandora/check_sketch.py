"""Check the replay with the network disconnected and challenge the camera."""
import base64
import json
import sys
from playwright.sync_api import sync_playwright
from .sketch import ROOT,HOME


def check(browser,width):
    result=json.loads((HOME/"space-29.json").read_bytes())["test"]
    page=browser.new_page(offline=True,viewport=dict(width=width,height=840))
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto((ROOT/"docs/argiope/play.escher-paper.html").as_uri()+"#sketch")
    assert not errors,errors
    c=page.locator("#sketch canvas")
    def votes():
        return json.loads(c.get_attribute("data-votes"))
    def frame():
        return c.evaluate("c=>c.toDataURL()")
    assert votes()==[1]*3
    before=frame()
    page.check("#sketch input[type=checkbox]")
    after=frame()
    assert after!=before and votes()==[1]*3
    if width==1240:
        (HOME/"scattered.png").write_bytes(base64.b64decode(after.split(",")[1]))
    page.uncheck("#sketch input[type=checkbox]")
    assert frame()==before
    for j,want in enumerate(result["drops"],1):
        page.select_option("#sketch select",str(j))
        assert votes()==want
    page.select_option("#sketch select","0")
    for j,r in enumerate(result["exam"]["live"]["log"]):
        page.fill("#sketch input[type=range]",str(j))
        assert votes()[:2]==[r["vote"],r["other"]]
        print(j,votes())
    c=page.locator("#scale canvas")
    drawing,eye,drop=page.locator("#scale select").all()
    for variant in ("outline","join","tips","waves","late","piece"):
        row=json.loads((HOME/f"{variant}-29.json").read_bytes())["test"]
        drawing.select_option(variant)
        eye.select_option("join" if variant=="tips" else variant)
        for i,record in enumerate([row["live"],*row["drops"]]):
            drop.select_option(str(i))
            assert votes()=={name:record[name] for name in ("coarse","close")},(variant,i,votes(),record,errors)
        drop.select_option("0")
        page.check("#scale input")
        assert votes()=={name:row["shuffles"][0][name] for name in ("coarse","close")}
        page.uncheck("#scale input")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1") and not errors,errors
    page.close()


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (1240,390):
            check(browser,width)
        browser.close()
