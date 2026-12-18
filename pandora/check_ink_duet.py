"""Exercise the actual recorded page with the browser offline."""
import base64
import sys
from playwright.sync_api import sync_playwright
from .artist_pair import ROOT


def check(browser,width):
    page=browser.new_page(offline=True,viewport=dict(width=width,height=950))
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto((ROOT/"docs/argiope/play.escher-wings.html").as_uri()+"#ink")
    assert not errors,errors

    def frame(key,path=None):
        canvas=page.locator(f'#ink canvas[data-frame="{key}"]')
        data=canvas.evaluate("c=>c.toDataURL()")
        if width==1240 and path:
            (ROOT/f"escher/ink/{path}.png").write_bytes(base64.b64decode(data.split(",")[1]))
        return data

    original=frame("relation-both-3-0-1","comparison")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    page.select_option("#reference",index=2)
    assert original!=frame("relation-both-3-2-1","comet")
    page.select_option("#reference",index=1)
    page.check("#smallPrint")
    small=frame("relation-both-3-1-4","print")
    page.select_option("#exchange","both4")
    assert small!=frame("relation-both4-3-1-4")
    page.select_option("#study","future")
    page.select_option("#exchange","both4")
    page.select_option("#reference",index=1)
    frame("future-both4-3-1-4")
    page.select_option("#turns","24")
    frame("future-both4-2-1-4")
    page.uncheck("#smallPrint")
    page.select_option("#study","inquiry")
    fixed=frame("inquiry-tree-5-1-1","forced")
    page.select_option("#study","rest")
    tree=frame("rest-tree-5-1-1","recursive")
    assert fixed!=tree
    for mode in ("flat","cut","scramble","clock"):
        page.select_option("#exchange",mode)
        assert tree!=frame(f"rest-{mode}-5-1-1","flat" if mode=="flat" else None)
    page.select_option("#turns","Ink cut")
    frame("rest-clock-3-1-1")
    page.reload()
    assert original==frame("relation-both-3-0-1") and not errors,errors
    page.close()
    print(width,"passed")


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (1240,390):
            check(browser,width)
        browser.close()
