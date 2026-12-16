"""Run locally or pass the published moving-eye URL."""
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
    url=f"http://127.0.0.1:{server.server_port}/bolt/moving-eye.html"

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome",headless=True)
    p=browser.new_page(viewport={"width":1160,"height":920},reduced_motion="no-preference")
    errors=[]
    p.on("pageerror",lambda e: errors.append(str(e)))
    p.goto(url)
    assert not errors,errors
    p.select_option("#speed","16")
    def finish():
        p.wait_for_function("document.querySelector('#pause').textContent==='Again'",timeout=20000)
        print(p.inner_text("#stage"),ascii(p.inner_text("#bearing")),p.inner_text("#miss"))
        return p.inner_text("#miss"),p.inner_text("#time")
    original=finish()
    assert p.inner_text("#stage")=="Bright patch"
    p.select_option("#reference","quarter")
    assert finish()==original
    p.set_viewport_size({"width":375,"height":800})
    p.select_option("#mode","still")
    finish()
    assert p.inner_text("#stage")=="No reliable bearing"
    assert p.evaluate("document.documentElement.scrollWidth")<=375
    p.locator("#scene").click()
    finish()
    assert p.inner_text("#stage")=="Bright patch"
    assert not errors,errors
    browser.close()
