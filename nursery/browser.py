"""Exercise the actual local server with Edge and a disposable individual."""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright
from .__main__ import server
from . import store


def exercise(home, url):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge")
        page = browser.new_page(viewport=dict(width=1320,height=900))
        page.set_default_timeout(6000)
        errors = []
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto(url)
        page.wait_for_function("document.querySelector('#run').textContent==='Pause'")
        page.click("#run")

        def send(key):
            with page.expect_response("**/step") as resp:
                page.click("#"+key)
            assert resp.value.ok,resp.value.text()
            page.wait_for_function("!busy")

        send("shadow")
        for _ in range(8):
            send("step")
        send("activate")
        assert store.view(home)["active"]=="signed"
        page.locator("#organs summary").click()
        page.wait_for_function("document.querySelector('#cert').textContent.includes('discrepancy')")
        page.locator("#organs summary").click()
        page.select_option("#slope","-1")
        send("step")
        assert abs(store.view(home)["history"][-1]["error"])>30
        page.check("#missing")
        send("step")
        assert store.view(home)["light"] is None
        page.uncheck("#missing")
        page.check("#passive")
        send("step")
        assert store.view(home)["history"][-1]["reason"]=="passive"
        send("checkpoint")
        page.click("#replay")
        assert "Replay" in page.inner_text("#status")
        page.click("#latest")
        send("restore")
        assert store.view(home)["active"]=="pooled"
        page.set_viewport_size(dict(width=375,height=800))
        page.reload()
        page.wait_for_function("document.querySelector('#run').textContent==='Pause'")
        page.click("#run")
        assert page.is_checked("#passive") and page.input_value("#slope")=="-1"
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors,errors
        browser.close()
        print(store.replay(home))


if __name__=="__main__":
    with TemporaryDirectory() as folder:
        h = Path(folder)/"browser"
        store.create(h)
        for _ in range(16):
            store.step(h)
        with server(h) as httpd:
            thread = Thread(target=httpd.serve_forever,daemon=True)
            thread.start()
            try:
                exercise(h,"http://"+httpd.host+"/")
            finally:
                httpd.shutdown()
                thread.join()
