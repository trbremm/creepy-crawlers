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
    p.wait_for_function("document.querySelector('#raw').textContent.length>0")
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
    p.goto(url+"?mood=1")
    p.wait_for_function("document.querySelector('#work').textContent.length>0")
    assert p.input_value("#mode")=="pascal" and p.input_value("#step")=="187"
    learned_scans=int(p.inner_text("#work").split()[0])
    assert learned_scans<=76
    p.click("#compare")
    assert p.input_value("#mode")=="mood"
    assert p.input_value("#step")=="187" and "33 cm" in p.inner_text("#fixed")
    assert p.inner_text("#bad")=="0"
    p.click("#dusk")
    assert p.input_value("#step")=="187" and "113 cm" in p.inner_text("#fixed")
    p.click("#compare")
    assert p.input_value("#mode")=="pascal"
    p.select_option("#scene","dark")
    assert p.inner_text("#action")=="Resting" and p.inner_text("#work")=="0 survey scans"
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.click("#recover")
    assert int(p.input_value("#step"))>200 and "used" in p.inner_text("#guess")
    p.select_option("#mode","recent")
    assert p.is_visible("#mind")
    p.select_option("#scene","cloud")
    p.select_option("#mode","reactive")
    assert p.is_visible("#mind")
    print("Light mood and baseline replay OK")
    p.goto(url+"?mood=zeta")
    p.wait_for_function("document.querySelectorAll('#ages span').length===8")
    assert p.input_value("#mode")=="zeta"
    bars=p.locator("#ages span")
    assert bars.nth(5).bounding_box()["height"]>bars.nth(4).bounding_box()["height"]
    p.select_option("#factor","3")
    assert p.locator("#ages div:not(.other)").count()==2
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.select_option("#mode","harmonic")
    assert bars.nth(5).bounding_box()["height"]<bars.nth(4).bounding_box()["height"]
    assert not p.is_visible("#factor")
    print("Zeta and harmonic memory OK")
    p.goto(url+"?shared=1")
    p.wait_for_function("document.querySelector('#actual').textContent==='Hidden'")
    assert p.inner_text("#expected")=="+102.7 lx"
    observed=p.inner_text("#observed")
    p.select_option("#lighting","even")
    assert p.inner_text("#expected")=="+47.5 lx" and observed==p.inner_text("#observed")
    p.click("#reveal")
    assert p.inner_text("#actual")=="+98.2 lx"
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.set_viewport_size({"width":1160,"height":920})
    p.select_option("#lighting","clean")
    p.click("aside summary")
    p.select_option("#group","overlap")
    p.select_option("#exponent","1.5")
    p.select_option("#exponent","pascal")
    assert "37.5%" in p.inner_text("#bands")
    p.click("#nextRoom")
    assert "94002" in p.inner_text("#sample") and p.inner_text("#actual")=="Hidden"
    assert not errors,errors
    print("Ninth room OK")
    browser.close()
