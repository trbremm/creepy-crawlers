"""Chrome end-to-end check. Pass a published /bolt/ URL or serve docs locally."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
import threading
from playwright.sync_api import sync_playwright


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


if len(sys.argv)>1:
    url=sys.argv[1]
else:
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(Path(__file__).resolve().parents[1]/'docs')))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/bolt/'

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    p=browser.new_page(viewport={'width':1200,'height':880})
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.on('response',lambda r: errors.append(r.url) if r.status>=400 else None)
    p.goto(url)
    print(errors,p.title())
    assert not errors
    p.click('#plant')
    board=p.locator('#arena')
    bounds=board.bounding_box()
    board.click(position={'x':bounds['width']*.54,'y':bounds['height']*.22})
    for trip in range(2):
        if trip:
            p.click('#return-sound')
            assert 'Recalled' in p.inner_text('#sound-state')
        p.wait_for_function("document.querySelector('#sound-state').textContent.includes('ended')",timeout=35000)
        print(ascii(p.inner_text('#sound-state')),p.inner_text('#auto-count'))
        p.wait_for_selector('#erase-sound:enabled',timeout=30000)
    terrain=p.inner_text('#terrain-count')
    p.click('#erase-sound')
    assert terrain==p.inner_text('#terrain-count') and '0 places' in p.inner_text('#sound-state')
    p.click('#return-sound')
    assert 'Surveying' in p.inner_text('#sound-state')
    p.click('#reset')
    p.click('#lift-sound')
    p.select_option('#feel-mode','learn')
    p.uncheck('#stones')
    board.click(position={'x':bounds['width']*.365,'y':bounds['height']*1.18/1.5})
    for i in range(1,4):
        if i>1:
            p.click('#repeat-trip')
        p.wait_for_selector('#repeat-trip:enabled',timeout=30000)
        status=p.inner_text('#feel-state')
        print(ascii(status),p.inner_text('#axis-choice'))
        assert f'{i} lesson' in status and 'arrival' in status
        if i==2:
            assert 'Trying the other end' in status
    p.click('#reset')
    p.select_option('#feel-mode','freeze')
    board.click(position={'x':bounds['width']*.365,'y':bounds['height']*1.18/1.5})
    p.wait_for_selector('#repeat-trip:enabled',timeout=30000)
    assert '3 lessons' in p.inner_text('#feel-state')
    p.click('#clear-lessons')
    assert '0 lessons' in p.inner_text('#feel-state')
    p.set_viewport_size({'width':375,'height':800})
    assert p.evaluate('document.documentElement.scrollWidth')<=375
    assert not errors,errors
    browser.close()
