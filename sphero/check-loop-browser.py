"""Run locally or pass the published light-loop URL."""
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import sys
import threading
from playwright.sync_api import sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".mjs":"text/javascript"}
    def log_message(self,*args):
        pass

if len(sys.argv)>1:
    url=sys.argv[1]
else:
    root=Path(__file__).resolve().parents[1]/"docs"
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url=f"http://127.0.0.1:{server.server_port}/bolt/light-loop.html"

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome",headless=True)
    p=browser.new_page(viewport={"width":1160,"height":920},reduced_motion="no-preference")
    errors=[]
    p.on("pageerror",lambda e: errors.append(str(e)))
    p.goto(url)
    assert not errors,errors
    p.locator("#step").press("End")
    assert p.input_value("#mode")=="trust"
    assert "25 cm" in p.inner_text("#fixed") and "108 cm" in p.inner_text("#raw")
    assert "#99" in p.inner_text("#guess")
    assert p.inner_text("#bad")=="0"
    p.select_option("#scene","uniform")
    assert p.inner_text("#count")=="0"
    p.click("#failure")
    assert p.input_value("#step")=="119" and p.inner_text("#bad")=="0"
    assert "#13" in p.inner_text("#guess") and "held" in p.inner_text("#guess")
    p.click("#recover")
    assert p.inner_text("#gains")=="90% / 97%" and "17 cm" in p.inner_text("#fixed")
    p.click("#failure")
    p.select_option("#mode","learned")
    assert p.input_value("#step")=="119" and p.inner_text("#bad")=="1"
    assert "#13" in p.inner_text("#guess") and "False match" in p.inner_text("#message")
    p.select_option("#mode","trail")
    p.click("#failure")
    assert p.input_value("#step")=="124" and p.inner_text("#bad")=="1"
    assert "False match" in p.inner_text("#message")
    print(p.inner_text("#message"))
    p.set_viewport_size({"width":375,"height":812})
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.select_option("#scene","steady")
    assert p.inner_text("#bad")=="0"
    p.click("#dusk")
    assert "Dusk" in p.inner_text("#conditions") and "113 cm" in p.inner_text("#fixed")
    assert "False match" in p.inner_text("#message")
    p.select_option("#scene","dark")
    assert p.inner_text("#count")=="0" and "0 lamps" in p.inner_text("#conditions")
    p.click("#recover")
    assert int(p.input_value("#step"))>200 and "used" in p.inner_text("#guess")
    p.select_option("#scene","permanent")
    assert "4 lamps" in p.inner_text("#conditions")
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.click("#restart")
    p.wait_for_function("Number(document.querySelector('#step').value)>2",timeout=3000)
    assert not errors,errors
    browser.close()
