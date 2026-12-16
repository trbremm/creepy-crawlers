"""Exercise both the local bundle and served toy with an installed Chromium browser."""
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright

docs = Path(__file__).resolve().parents[1] / 'docs'


class Handler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, '.mjs': 'text/javascript'}

    def log_message(self, *args):
        pass


with ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=str(docs))) as server, sync_playwright() as pw:
    Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(channel='chrome', headless=True)
    for url, width in [((docs/'pillbug/index.html').as_uri(), 1366),
                       (f'http://127.0.0.1:{server.server_port}/pillbug/', 390)]:
        page = browser.new_page(viewport={'width': width, 'height': 850})
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(url)
        page.locator('#gardenStatus').wait_for(state='hidden', timeout=5000)
        assert page.input_value('#mind') == 'extended'
        assert page.is_hidden('#mind')
        page.click('#labLink')
        page.wait_for_function("document.querySelector('#mind').value === 'intact' && document.querySelector('#gardenStatus').hidden")
        assert page.input_value('#demo') == 'short'
        page.wait_for_function("document.querySelector('#lastChoice').textContent === 'Away (repeat)'", timeout=9000)
        assert page.inner_text('#jumpCount') == '2'
        page.select_option('#mind', 'cut')
        page.wait_for_function("document.querySelector('#jumpCount').textContent === '2'", timeout=9000)
        page.wait_for_timeout(450)
        assert page.inner_text('#lastChoice') == 'Toward'
        page.select_option('#mind', 'extended')
        page.select_option('#demo', 'long')
        page.wait_for_function("document.querySelector('#lastChoice').textContent === 'Away (repeat)'", timeout=9000)
        page.select_option('#mind', 'original')
        assert page.is_hidden('#echoPanel')
        page.select_option('#ground', 'gap')
        assert page.input_value('#demo') == 'manual'
        assert page.is_visible('#gapWidth')
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
        assert not errors, errors
        print(width, 'passed')
        page.close()
    browser.close()
    server.shutdown()
