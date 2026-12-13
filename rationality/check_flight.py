"""Exercise the actual toy entry points, locally and served, in Chrome."""
import argparse
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base-url', help='Published site root to check instead of the local routes')
base = parser.parse_args().base_url
root = Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass
server = ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root/'docs')))
Thread(target=server.serve_forever,daemon=True).start()
try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome',headless=True)
        routes = [(1280,(root/'rationality/morning.html').as_uri()),
                           (390,f'http://127.0.0.1:{server.server_port}/fly/rhythm.html')]
        if base:
            routes = [(w, base.rstrip('/') + '/fly/rhythm.html') for w in (1280, 390)]
        for width, url in routes:
            page = browser.new_page(viewport=dict(width=width,height=840),has_touch=width<500)
            errors = []
            page.on('pageerror',lambda e: errors.append(str(e)))
            page.on('response', lambda r: errors.append((r.status, r.url)) if r.status >= 400 else None)
            page.set_default_timeout(30000 if base else 12000)
            # Retain a handle to the same simulation the UI creates.
            page.add_init_script("""Object.defineProperty(window,'makeLampFlight',{
              set(fn){window.createToy=fn},get(){return ()=>window.live=window.createToy()}
            })""")
            page.goto(url)
            page.wait_for_function("window.live && live.ms>30")
            page.click('#pause')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            t = page.evaluate('live.ms')
            page.wait_for_timeout(120)
            assert t==page.evaluate('live.ms')
            for name in ['A','B','dark','split','swap','even']:
                mode = name if name in ['B','dark','split'] else 'A'
                page.click(f'[data-mode="{mode}"]')
                if name=='even':
                    page.locator('#gap').press('End')
                page.evaluate('live.launch(); for(let i=0;i<650;i++)live.step()')
                if name=='swap':
                    page.click('[data-mode="B"]')
                end, ms, y = page.evaluate("""()=>{
                  while(!live.end && live.ms<3500)live.step();
                  return [live.end,live.ms,live.fly.p[1]]
                }""")
                print(width,name,end,ms,round(y,4))
                assert end==dict(A='Reached A',B='Reached B',dark='',split='Reached B',
                                 swap='Reached B',even='Reached A')[name]
                if name=='dark':
                    assert abs(y)<.005
            page.click('#reset')
            page.select_option('#speed','1')
            page.click('#pause')
            c=page.locator('canvas')
            box=c.bounding_box()
            xy=lambda a,b:(box['x']+a*box['width'],box['y']+b*box['height'])
            if width<500:
                page.touchscreen.tap(*xy(.18,.45))
            else:
                page.mouse.move(*xy(.258,.204))
                page.mouse.down()
                page.mouse.move(*xy(.18,.45),steps=5)
                page.mouse.up()
            assert page.evaluate("live.lamps[0][1]>.21 && live.speed===1")
            page.click('#launch')
            page.wait_for_function('live.ms>390 && live.strength>.9')
            page.get_by_text('Visit the lab',exact=False).first.click()
            page.wait_for_selector('.plot b')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.click('#source button:first-child')
            assert page.locator('.plot b').nth(0).inner_text()==page.locator('.plot b').nth(1).inner_text()
            page.select_option('#seed','2')
            page.click('#source button:last-child')
            page.click('#timing button:first-child')
            assert '0.999818' in page.locator('.plot b').first.inner_text()
            assert not errors,errors
            page.close()
        browser.close()
finally:
    server.shutdown()
    server.server_close()
