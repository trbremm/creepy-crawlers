"""Local browser check for the feeding game's self-sense controls."""
import http.server
from pathlib import Path
import threading
import sys

class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map={'.mjs':'text/javascript','.js':'text/javascript','.wasm':'application/wasm'}
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(Path(__file__).resolve().parents[3]/'docs'),**kwargs)
    def log_message(self,*args):
        pass

if __name__ == '__main__' and '--serve' in sys.argv:
    with http.server.ThreadingHTTPServer(('127.0.0.1',8873), Handler) as preview:
        print('http://127.0.0.1:8873/tentacle/')
        preview.serve_forever()
    sys.exit()

from playwright.sync_api import sync_playwright
with http.server.ThreadingHTTPServer(('127.0.0.1',0), Handler) as server, sync_playwright() as pw:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(channel='chrome',headless=True)
    page=browser.new_page(viewport={'width':1280,'height':950})
    page.set_default_timeout(18000)
    errors=[]
    page.on('pageerror',lambda e: (errors.append(str(e)),print(e,flush=True)))
    page.on('response',lambda r: errors.append(r.url) if r.status>=400 and not r.url.endswith('favicon.ico') else None)
    page.goto(f'http://127.0.0.1:{server.server_port}/tentacle/')

    def click(id):
        page.locator('#'+id).click()
    page.wait_for_function("() => !document.getElementById('status').textContent.includes('Loading')")
    print(page.locator('#status').inner_text(),flush=True)
    assert page.locator('button').all_text_contents()==[
        'Send a fish','Long reach','Nudge arms','Pause','Slow motion','Restart']
    page.wait_for_timeout(700)
    assert not errors,errors
    click('pause')
    stamp=page.locator('#kTime').inner_text()
    page.wait_for_timeout(150)
    assert stamp==page.locator('#kTime').inner_text()
    click('offer')
    click('nudge-arms')
    click('pause')
    click('long-reach')
    page.wait_for_function("() => document.getElementById('pause').disabled")
    print(page.locator('#status').inner_text(), page.locator('#kTime').inner_text(),flush=True)
    assert page.locator('#kEat').inner_text()=='1'
    assert page.locator('#kPass').inner_text()=='6'
    click('reset')
    click('slow')
    page.wait_for_function("() => document.getElementById('pause').disabled")
    assert page.locator('#kEat').inner_text()=='1'
    assert page.locator('#kPass').inner_text()=='6'
    click('offer')
    page.set_viewport_size({'width':390,'height':800})
    page.wait_for_timeout(900)
    assert page.locator('#offer').inner_text()=='Send a fish'
    assert page.evaluate('document.body.scrollWidth<=innerWidth')
    assert not errors, errors
    browser.close()
    server.shutdown()
