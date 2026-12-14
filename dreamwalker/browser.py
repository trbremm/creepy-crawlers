"""Run from the root with Chrome and Playwright installed."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


with ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory='docs')) as server, sync_playwright() as pw:
    Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(channel='chrome')
    for width in (1280, 390):
        page = browser.new_page(viewport=dict(width=width, height=890))
        page.set_default_timeout(4000)
        page.on('console', lambda m: print(m.text) if m.type=='error' else None)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        for path in ('', 'lab.html'):
            page.goto(f'http://127.0.0.1:{server.server_port}/dreamwalker/{path}')
            assert not errors, errors
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            if not path:
                page.screenshot(path=f'../view{width}.png')
            page.select_option('#guess','1')
            page.click('#lit')
            assert 'quiet' in page.inner_text('#caption')
            page.click('#dark')
            assert 'rings' in page.inner_text('#caption')
            assert 'called' in page.inner_text('#verdict')
            page.click('#back')
            page.click('#play')
            page.wait_for_function("document.querySelector('#caption').textContent.includes('rings')")
            page.click('#start')
            page.click('#step')
            page.select_option('#level',label='Mathematics')
            assert '0110[11] = 0' in page.inner_text('#detail')
            if path:
                page.check('#cut')
                assert 'rings' in page.inner_text('#caption')
                page.uncheck('#cut')
                assert 'quiet' in page.inner_text('#caption')
                page.select_option('#brain','0')
                assert 'rings' in page.inner_text('#caption')
                page.select_option('#subject',label='Smol graft')
                assert '10YY10YY' in page.text_content('#trace'), page.inner_text('#story')
            assert not errors, errors
            print(width, path, 'passed')
    browser.close()
    server.shutdown()
