"""Exercise the published toy files locally. Requires Playwright and installed Chrome."""
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import sys
import threading

SITE=Path(__file__).resolve().parents[1]/"docs"
CONTROLS={
    "volume/genome":"#burst",
    "frankenbolt":"#step", "frankenbolt/compiled":"#step",
    "energy/rings":"#hold",
    "frankenbolt/molt":"#block", "frankenbolt/shadow":"#reach", "volume/reread":"#next",
    "volume/couriers":"#step", "volume/windows":"#load",
    "frankenbolt/motion":"#extra", "frankenbolt/loops":"#extra",
    'brain-garden':'#reverse',
    'volume/bodies':'#action',
    'volume/habitats':'#action',
    'volume/inheritance':'#action',
    'volume/tide':'#reset',
    'volume/feeding':'#bead',
    'volume/organ-lab':'#step',
    'volume/development-lab':'#play',
    'volume/lifecycle-lab':'#step',
    'volume/colonies':'#send',
    'energy/tuning':'#leak',
    'volume/moire':'#step',
    'volume/fringe-life':'#step',
    'lab':'#newday',
    "habit":"#once","neurons":"#sThree","catalog":"#twb","bend":"[data-w=back]",
    "water":"[data-who=fish]","spider":"#new","calib":"#espin","fly":"[data-s='2']",
    "fly/rhythm":"[data-mode=B]","decide":"[data-a=trained]","arena":"#reset",
    "terrain":"#reset","critters":"[data-t=libbug]","vivarium":"#c","tentacle":"#offer",
    "tm":"#step","volume/seams":"#pnew","volume/branch":"#move",
    "energy/contact":"#circle","frankenbolt/ear":"#listen","pillbug":"#near"
}


class Files(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map,
                      ".mjs":"text/javascript",".wasm":"application/wasm"}
    def log_message(self,*args):
        pass


def check(page,name,base):
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.set_default_timeout(12000)
    page.goto(base+name+(".html" if "/" in name else "/index.html"))
    page.wait_for_timeout(450)
    if name=="tentacle":
        page.wait_for_function("document.querySelector('#kTime').textContent !== '0 s'",timeout=14000)
    if name=="energy/tuning":
        page.locator("#leak").press("ArrowRight")
    elif name in ("arena","terrain"):
        page.click("#skip")
        page.click("#reset")
        page.wait_for_selector("#skip:enabled")
    elif name=="vivarium":
        page.keyboard.press("q")
    else:
        page.locator(CONTROLS[name]).first.click()
    if name=="volume/couriers":
        page.click("#step")
    meter=page.locator("[data-material] output")
    page.wait_for_function("""() => parseFloat(document.querySelector('[data-material]')
      .shadowRoot.querySelector('output').textContent)>0""")
    page.wait_for_timeout(450)
    before=meter.all_text_contents()
    page.locator("[data-material] button").click()
    assert page.locator("[data-material] button").inner_text()=="Cleared"
    if name=="energy/contact":
        page.wait_for_function("document.querySelector('#read').textContent.includes('At rest')")
    if name=="energy/tuning":
        page.locator("#leak").press("ArrowLeft")
    elif name=="volume/development-lab":
        page.click("#step")
        page.click("#play")
    elif name=="frankenbolt" or name.startswith(("volume/","energy/","frankenbolt/")):
        page.click(CONTROLS[name])
    page.wait_for_function("""() => parseFloat(document.querySelector('[data-material]')
      .shadowRoot.querySelector('output').textContent)>0""")
    after=meter.all_text_contents()
    page.set_viewport_size({"width":390,"height":844})
    page.wait_for_timeout(200)
    box=page.locator("[data-material]").bounding_box()
    print(name,before,after,round(box["x"]+box["width"]),errors,flush=True)
    assert box["x"]>=0 and box["x"]+box["width"]<=391
    assert not errors


def main():
    if sys.argv[1:] == ["--serve"]:
        with ThreadingHTTPServer(("127.0.0.1",8765),partial(Files,directory=str(SITE))) as server:
            print("Serving http://127.0.0.1:8765/")
            server.serve_forever()
        return
    from playwright.sync_api import sync_playwright
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(Files,directory=str(SITE)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    failed=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel="chrome")
            for name in sys.argv[1:] or CONTROLS:
                page=browser.new_page(viewport={"width":1280,"height":920})
                page.on("pageerror",lambda e:print("error",str(e)[:180],flush=True))
                try:
                    check(page,name,"http://127.0.0.1:%s/"%server.server_port)
                except Exception as e:
                    print("FAIL",name,str(e)[:350],flush=True)
                    failed.append(name)
                finally:
                    page.close()
            browser.close()
    finally:
        server.shutdown()
    if failed:
        raise SystemExit(str(failed))


if __name__=="__main__":
    main()
