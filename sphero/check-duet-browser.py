"""Run locally with Playwright, or provide the deployed duet URL."""
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import sys
import threading
from playwright.sync_api import sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass

if len(sys.argv)>1:
    url=sys.argv[1]
else:
    root=Path(__file__).resolve().parents[1]/"docs"
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url=f"http://127.0.0.1:{server.server_port}/bolt/duet.html"

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome",headless=True)
    p=browser.new_page(viewport={"width":1160,"height":920},reduced_motion="no-preference")
    errors=[]
    p.on("pageerror",lambda e: errors.append(str(e)))
    p.goto(url)
    assert not errors,errors
    p.select_option("#speed","16")
    def finished(label):
        p.wait_for_function("document.querySelector('#pause').textContent==='Again'",timeout=20000)
        print(ascii(p.inner_text("#status")),p.inner_text("#apart"))
        assert label in p.inner_text("#status"),errors
    finished("They met")
    p.click("#odd")
    finished("False meeting")
    assert p.inner_text("#apart")=="33 cm apart"
    p.set_viewport_size({"width":375,"height":800})
    p.select_option("#surface","silent")
    p.select_option("#first","1")
    finished("No reply")
    assert p.inner_text("#steps")=="0 steps"
    assert p.evaluate("document.documentElement.scrollWidth")<=375
    assert not errors,errors
    browser.close()
