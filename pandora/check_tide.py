"""Print from the actual offline page. Capture its canvas without postprocessing."""
from playwright.sync_api import sync_playwright
from .artist_pair import ROOT
import json
import sys
import base64

HOME=ROOT/"escher/atlas"
scores=json.loads((HOME/"scores.json").read_bytes())


def check(browser,width):
    page=browser.new_page(offline=True,viewport=dict(width=width,height=1000))
    page.set_default_timeout(90000)
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto((ROOT/"docs/argiope/play.escher-wings.html").as_uri()+"#atlas")
    def frame(name,key,diff=0):
        c=page.locator(f'#atlas canvas[data-frame="{key}"]')
        assert not errors,errors
        assert int(c.get_attribute("data-diff"))==diff
        img=base64.b64decode(c.evaluate("c=>c.toDataURL()").split(",")[1])
        if width==1240 and name:
            (HOME/f"{name}.png").write_bytes(img)
        print(width,key,diff,flush=True)
        return img
    start=frame("comet","comet-growth-1")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    page.uncheck("#atlasColour")
    ink=frame("ink","comet-growth-0")
    assert start!=ink
    page.select_option("#atlasSource","move")
    move=frame("bend","move-growth-0",scores["edit"]["changed"])
    page.select_option("#atlasSource","held")
    assert frame(None,"held-growth-0",scores["held"]["changed"])!=move
    page.select_option("#atlasSource","comet")
    assert ink==frame(None,"comet-growth-0")
    page.check("#atlasColour")
    assert start==frame(None,"comet-growth-1")
    if width==1240:
        page.select_option("#atlasSource","reed")
        frame("reed","reed-growth-1")
        for key,source in (("motor","motor"),("timing","sameTime")):
            page.select_option("#atlasSource",key)
            frame(key,key+"-growth-1",scores["reed"]["47"][source]["againstArea"]["changed"])
        page.select_option("#atlasSource","comet")
        frame(None,"comet-growth-1")
        page.select_option("#atlasTime","flow")
        frame("flow","comet-flow-1")
        page.uncheck("#atlasColour")
        frame(None,"comet-flow-0")
        for stage in ("bare","wave","grain"):
            page.select_option("#atlasTime",stage)
            frame(stage,"comet-"+stage+"-0")
    assert not errors,errors
    page.close()


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (1240,390):
            check(browser,width)
        browser.close()
