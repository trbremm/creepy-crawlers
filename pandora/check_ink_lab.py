"""Verify actual paid pen runs, energy edits and the replay slider offline."""
from playwright.sync_api import sync_playwright
from .outline_plate import load
from .eye_plate import frames
from .sketch import ROOT
import json
import sys


def check(browser,width):
    p=browser.new_page(offline=True,viewport=dict(width=width,height=870))
    errors=[]
    p.on("pageerror",lambda e: errors.append(str(e)))
    p.goto((ROOT/"docs/argiope/play.escher-paper.html").as_uri()+"#ink-eye")
    assert not errors,errors
    panel=p.locator("#ink-eye")
    n=panel.locator("input[type=number]")
    step=panel.locator("input[type=range]")
    dry,mode=panel.locator("select").all()
    def paper():
        assert not errors,errors
        return json.loads(panel.locator("canvas").get_attribute("data-paper"))
    reference=load("eye-29")["rows"]
    focused=load("focus-29")["rows"]
    for arm,energy,stroke,want in [
            ("live",17,14,focused[0]),("live",16,14,reference[5]),
            ("never",17,14,reference[1]),("always",17,14,reference[2]),
            ("sham",17,14,load("eye-pairs")["29"][2]),
            ("live",17,11,focused[3])]:
        mode.select_option(arm)
        n.fill(str(energy))
        dry.select_option(str(stroke))
        panel.locator("button").click(timeout=60000)
        assert paper()==want["paper"],(arm,energy,stroke)
        if stroke==14 and arm=="live" and energy==17:
            for j,frame in enumerate(frames(want)):
                step.fill(str(j))
                assert paper()==frame,j
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth+1") and not errors,errors
    print(width,"passed",flush=True)
    p.close()


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (390,1240):
            check(browser,width)
        browser.close()
