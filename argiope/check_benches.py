"""Exercise every compiled study bench offline, with a matching reset control."""
import json
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"


def check(browser, width, base):
    page = browser.new_page(viewport={"width":width, "height":860}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    catalog = json.loads((DOCS/"argiope/catalog.json").read_bytes())
    tested = []
    for row in catalog["experiments"]:
        kind = row.get("delivery")
        if not kind or kind == "shared instrument":
            continue
        page.goto(base+row["play"])
        assert not errors, (kind,errors)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), kind
        page.evaluate("document.fonts.ready.then(()=>true)")
        def state():
            return page.evaluate("""() => [document.querySelector('#reading').textContent,
                  document.querySelector('#trial').getContext('2d').getImageData(0,0,900,510).data
                  .reduce((a,b)=>Math.imul(a^b,16777619),2166136261)]""")
        before = state()
        assert before[0] and page.is_visible("#trial"), kind
        select = page.locator("#settings select").first
        old = int(select.input_value())
        select.select_option(index=0 if old else 1)
        after = state()
        assert after[1] != before[1], (kind, before[0], after[0])
        if kind == "waves":
            assert before[0].startswith("0 unique") and after[0].startswith("24 unique")
        if kind == "swap":
            assert after[0].startswith("7 of 28")
        if kind == "school":
            assert "mask 6" in before[0] and "No disagreement" in after[0]
        if kind == "repair":
            assert "still works" in before[0] and "Undo" in after[0]
        if kind == "trail":
            assert "12 starts" in before[0] and "2 starts" in after[0]
        page.click("#restore")
        assert state() == before and not errors, (kind, errors)
        assert page.locator("nav a[href$='"+row["lab"]+"']").count() >= 1
        tested.append(kind)
    assert tested
    print(width, len(tested), "interventions and resets", flush=True)
    page.goto(base+"volume/smooth.html")
    page.locator("a[href$='argiope/site-volume-smooth.html']").first.click()
    assert "Feedback gain" in page.inner_text("article")
    page.get_by_role("link", name="Try it", exact=True).first.click()
    page.wait_for_selector("#gain")
    assert not errors, errors
    page.close()


def impacts(browser, base):
    page = browser.new_page(viewport={"width":390, "height":860})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    for path in ("sphero/impacts.html", "sphero/index.html"):
        page.goto(base+path)
        assert not errors, errors
        assert page.locator("#results tr").count() == 3, page.inner_text("#status")
        before = page.inner_text("#results")
        page.locator("#speed").press("End")
        assert page.inner_text("#results") != before
        assert page.inner_text("#shortfall")
        page.locator("#speed").fill("0.62")
        if page.locator("#rerun").count():
            page.click("#rerun")
        assert page.inner_text("#results") == before and not errors, errors
        print(path, "speed and replay OK")
    page.close()


def check_impacts(browser):
    import functools
    import http.server
    import threading

    class Handler(http.server.SimpleHTTPRequestHandler):
        extensions_map = {".mjs": "text/javascript"}

        def log_message(self, *args):
            pass

    class Server(http.server.ThreadingHTTPServer):
        request_queue_size = 64

    with Server(("127.0.0.1", 0), functools.partial(Handler, directory=DOCS)) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            impacts(browser, "http://127.0.0.1:%s/" % server.server_port)
        finally:
            server.shutdown()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=["--disable-accelerated-2d-canvas"], channel="msedge" if sys.platform=="win32" else None)
        for width in (1240,390):
            check(browser, width, DOCS.as_uri()+"/")
        check_impacts(browser)
        browser.close()
