"""Run python -B -m graft_diagnosis.browser [published wheels.html URL]."""
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import sys
import threading
from tempfile import gettempdir
from playwright.sync_api import sync_playwright
from .child import reader, index
from .replay import GRID, HERE, SEEDS, json, subject


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@contextmanager
def route():
    if len(sys.argv) > 1:
        yield sys.argv[1]
        return
    handler = partial(Quiet, directory=str(HERE.parent / "docs"))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/dreamwalker/wheels.html"
        finally:
            server.shutdown()
            thread.join()


def check(url):
    read, _ = reader(json.loads((HERE / "child.json").read_text()))
    probes = [437, 4, 1]
    expected = []
    for seed in SEEDS:
        ask = subject(seed)
        for a in range(8):
            for b in range(8):
                words = ask(GRID[probes], (a, b))
                expected.append([seed, a, b, words, read(index(words))])
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        errors = []
        page = browser.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
        page.goto(url)
        page.wait_for_function("document.querySelector('#report').innerText.includes('Listener')")
        observed = page.evaluate("""async ()=>{
          const {answer,probes,names,identify}=await import('./words.js')
          const rows=[]
          for(const s of [11,29,47]) for(let a=0;a<8;a++) for(let b=0;b<8;b++){
            const r=probes.map(q=>answer(s,a,b,q))
            rows.push([s,a,b,r.map(v=>names[v]),identify(r)])
          }
          return rows
        }""")
        assert observed == expected
        for width in (1280, 390):
            page.set_viewport_size(dict(width=width, height=890))
            page.click("#reset")
            page.select_option("#seed", "11")
            page.evaluate("window.scrollTo(0,0)")
            page.wait_for_timeout(500)
            page.screenshot(path=f"{gettempdir()}/wheels-{width}.png")
            canvas = page.locator("canvas")
            box = canvas.bounding_box()
            canvas.click(position=dict(x=box["width"]*.24, y=box["height"]*.29))
            assert "Inner slipped" in page.inner_text("#report")
            page.locator("#outer").focus()
            page.keyboard.press("ArrowRight")
            assert "Both slipped" in page.inner_text("#report")
            page.locator("#fourth").focus()
            page.keyboard.press("Home")
            page.click("#twin")
            assert "Both straight. ash · pine · pine" in page.inner_text("#report")
            assert "red → oak" in page.inner_text("#extra")
            page.click("#trick")
            assert "red → pine" in page.inner_text("#extra")
            assert "Both straight. ash · pine · pine" in page.inner_text("#report")
            page.click("#find")
            before, after = page.inner_text("#extra").splitlines()
            assert before.split("→")[-1] != after.split("→")[-1]
            page.select_option("#seed", "47")
            assert "Unfamiliar" in page.inner_text("#report")
            page.click("#reset")
            assert page.locator("#find").is_disabled()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            print(width, "controls passed", gettempdir())
        assert not errors, errors
        browser.close()
        print("192 browser diagnoses matched neural replies and compiled readout")


if __name__ == "__main__":
    with route() as address:
        check(address)
