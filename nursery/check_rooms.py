"""Run the public static toy against the Python nursery and exercise room editing."""
from pathlib import Path
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright
from . import store

DOCS = Path(__file__).resolve().parents[1]/"docs"


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


def exercise(browser, url, home):
    page=browser.new_page(viewport={"width":1280,"height":920})
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.set_default_timeout(5000)
    page.goto(url)
    page.click("#run")
    def state():
        return page.evaluate("JSON.parse(localStorage.getItem('creepy.frankenbolt.rooms.v1'))")

    def paint(tool,cm):
        page.get_by_role("button",name=tool,exact=True).click()
        rect=page.locator("#scene").bounding_box()
        page.mouse.click(rect["x"]+rect["width"]*(400+28*cm)/800,rect["y"]+rect["height"]*.5)

    store.create(home)
    while state()["s"]["age"]<24:
        page.click("#step")
    start=state()["s"]
    assert start["kind"]=="signed" and start["gen"]==1
    for frame in start["history"]:
        ref=store.step(home)
        assert abs(ref["x"]-frame["x"])<1e-8
        assert abs(ref["light"]-frame["light"])<=.501
    page.click("#flip")
    page.click("#step")
    assert abs(state()["s"]["history"][-1]["error"])>40
    paint("Lamp",8)
    paint("Shade",3)
    paint("Stop",4)
    paint("Ice",0)
    edited=state()["w"]
    assert edited["lamp"]==8 and edited["tiles"][12]=="ice"
    page.click("#step")
    row=state()["s"]["history"][-1]
    assert row["light"]<300 and 2.8<row["x"]<2.9
    page.click("#step")
    assert state()["s"]["history"][-1]["stopped"]
    page.fill("#name","Ice cave")
    page.click("#save")
    page.select_option("#rooms","0")
    assert state()["w"]!=edited
    page.select_option("#rooms",label="Ice cave")
    page.reload()
    page.click("#run")
    assert state()["w"]==edited and state()["s"]["id"]==start["id"]
    page.click("#clear")
    page.click("#undo")
    assert state()["w"]==edited
    page.check("#missing")
    page.click("#step")
    assert state()["s"]["light"] is None
    page.locator("#lab summary").click()
    page.click("#restore")
    assert state()["s"]["kind"]=="pooled"
    page.locator("#scrub").press("Home")
    assert page.is_disabled("#step")
    page.click("#latest")
    page.set_viewport_size({"width":375,"height":820})
    page.evaluate("scrollTo(0,0)")
    page.wait_for_timeout(300)
    paint("Lamp",-6)
    assert state()["w"]["lamp"]==-6
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors,errors
    print("24 paired frames, adoption, reversal, four brushes, stop, room reload, restore and mobile passed")
    page.close()


if __name__=="__main__":
    with TemporaryDirectory() as tmp, ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(DOCS))) as http:
        Thread(target=http.serve_forever,daemon=True).start()
        try:
            with sync_playwright() as pw:
                browser=pw.chromium.launch(channel="msedge")
                exercise(browser,sys.argv[1] if len(sys.argv)>1 else f"http://127.0.0.1:{http.server_port}/frankenbolt/rooms.html",Path(tmp)/"ref")
                browser.close()
        finally:
            http.shutdown()
