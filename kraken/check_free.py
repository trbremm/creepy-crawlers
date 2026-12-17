"""Run with Playwright and Edge installed. Serves only the local docs tree."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

docs = Path(__file__).resolve().parents[1] / "docs"
with ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(docs))) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge', timeout=15000)
        page = browser.new_page(viewport={"width": 1400, "height": 1050})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: print(m.text[:250]))
        page.on("pageerror", lambda e: print(e))
        page.goto(f"http://127.0.0.1:{server.server_port}/kraken/")
        page.wait_for_function("document.querySelector('#stats').textContent.length > 0", timeout=30000)
        page.click("#pause")
        page.click("#reset")
        page.wait_for_timeout(200)
        c = page.locator("#stage")
        assert len(c.screenshot()) > 10000
        b = c.bounding_box()
        x, y = b["x"]+b["width"]/2, b["y"]+b["height"]/2
        page.mouse.move(x+b["width"]*.255, y+b["height"]*.09)
        page.mouse.down()
        page.mouse.move(x+180, y+160, steps=4)
        page.locator("#pause").evaluate("b=>b.click()")
        page.wait_for_timeout(600)
        page.mouse.up()
        print(page.inner_text("#stats"))
        page.click("#slow")
        page.click('[data-tool="shadow"]')
        page.mouse.move(x+40, y)
        page.mouse.down()
        page.wait_for_timeout(150)
        page.mouse.up()
        page.click('[data-tool="food"]')
        page.mouse.click(x,y)
        page.wait_for_function("document.querySelector('#stats').textContent.startsWith('1 meal')")
        page.locator("#curiosity").press("End")
        assert page.input_value("#curiosity") == "100"
        assert not errors, errors
        print(page.inner_text("#stats"))
        browser.close()
    server.shutdown()
