"""Exercise the actual page on loopback or the portable copy with installed Chrome."""
import argparse, tempfile, threading, functools
import http.server
from pathlib import Path
from playwright.sync_api import sync_playwright
args=argparse.ArgumentParser()
args.add_argument('--file',type=Path)
args.add_argument('--browser',default='chrome')
opt=args.parse_args()
class Local(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.mjs':'text/javascript','.js':'text/javascript','.wasm':'application/wasm'}
    def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Local,directory='docs'))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=opt.file.resolve().as_uri() if opt.file else 'http://127.0.0.1:%s/kraken/garden.html'%server.server_port
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel=opt.browser,headless=True)
    for w,h in [(1280,950),(390,844)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        page.set_default_timeout(7000)
        page.route('https://**/*',lambda route:route.abort())
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)[:250]))
        page.on('console',lambda msg:print(msg.text[:240]) if msg.type=='error' else None)
        page.goto(url,wait_until='domcontentloaded')
        try:
            page.wait_for_function("document.querySelector('#clock').textContent!=='0.0 s' && document.querySelector('#clock').textContent!=='0.00 s'",timeout=15000)
            page.click('#pause')
            page.screenshot(path=str(Path(tempfile.gettempdir())/f'lagoon{w}.png'))
            assert page.evaluate('document.documentElement.scrollWidth')<=w
            page.click('#mark')
            clock=page.inner_text('#clock')
            page.click('#fork')
            page.click('#step')
            assert '0.00 cm' in page.inner_text('#status')
            page.click('[data-mode=food]')
            page.locator('#view').click()
            page.click('#step')
            assert 'Meals 1' in page.inner_text('#meals')
            page.click('#undo')
            assert page.inner_text('#clock')==clock
            page.click('#zoom')
            page.locator('#board').screenshot(path=str(Path(tempfile.gettempdir())/f'pool{w}.png'))
            page.click('[data-mode=move]')
            rect=page.locator('#view').bounding_box()
            def drag(x,y,u,v):
                page.mouse.move(rect['x']+x*rect['width']/900,rect['y']+y*rect['height']/624)
                page.mouse.down()
                page.mouse.move(rect['x']+u*rect['width']/900,rect['y']+v*rect['height']/624,steps=4)
                page.mouse.up()
                assert 'closer' not in page.inner_text('#hint')
            drag(667,268,620,285)
            page.click('[data-mode=pull]')
            drag(450,312,464,335)
            page.click('[data-mode=scent]')
            page.locator('#view').click()
            page.select_option('#season','3')
            page.click('#step')
            assert page.inner_text('#phase')=='Night water'
            page.click('#lab summary')
            page.select_option('#smell','contrastOnly')
            page.click('#noRing')
            page.locator('#sun').press('Home')
            assert page.input_value('#sun')=='0'
            with page.expect_download() as save:
                page.click('#export')
            page.select_option('#start','fixed')
            page.click('#reset')
            page.click('#pause')
            assert '·  0 added' in page.locator('#vitals').text_content()
            page.set_input_files('#import',save.value.path())
            page.wait_for_function("document.querySelector('#status').textContent.startsWith('Back at')")
            assert page.input_value('#smell')=='contrastOnly' and page.is_checked('#noRing') and page.input_value('#sun')=='0'
            assert not errors,errors
            print(w,'ok')
        finally:
            print(page.inner_text('#hint'),errors)
            page.close()
    browser.close()
server.shutdown()
