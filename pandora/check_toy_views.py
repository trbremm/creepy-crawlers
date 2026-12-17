"""Exercise browser routes locally. No external servers, devices or build dependencies."""
import asyncio
import functools
import threading
import http.server
import json
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit
from playwright.async_api import async_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      '.mjs': 'application/javascript', '.wasm': 'application/wasm'}

    def log_message(self, *args):
        pass


async def check(context, origin, path, via):
    tab = await context.new_page()
    errors = []
    tab.on("pageerror", lambda e: errors.append(str(e)[:120]))
    row = {"path": path, "route": via}
    try:
        tab.set_default_timeout(25000)
        await tab.goto(origin + path, wait_until="domcontentloaded")
        await tab.wait_for_function("window.DaVinciView?.route")
        actual = await tab.evaluate("DaVinciView.route.via")
        assert actual == via, f"expected {via}, received {actual}"
        if via == 'godot':
            await tab.frame_locator('iframe').locator('#canvas').wait_for()
        selector = "#drawing" if via == "plan" else ".cc-davinci select"
        if via == "plan":
            await tab.wait_for_function("!!window.DaVinci?.style")
            await tab.evaluate("""() => {
              for (const key of ['portrait','study','style']) {
                const f = DaVinci[key];
                DaVinci[key] = (...args) => { DaVinciView.draws++; return f(...args); };
              }
            }""")
        for mode in ["facets", "pen", "wood"]:
            await tab.locator(selector).evaluate("""(el,value) => {
              DaVinciView.draws=0;
              el.value=value;
              el.dispatchEvent(new Event('change'));
            }""",mode)
            await tab.wait_for_function("!document.querySelector('.cc-davinci')?.shadowRoot.querySelector('select').disabled")
            if mode != 'wood':
                if path == 'bolt/place-memory.html' and mode == 'facets':
                    await tab.locator('#visit').click()
                await tab.wait_for_function('DaVinciView.draws > 0', timeout=12000)
            assert await tab.locator(selector).input_value() == mode
            row[mode] = await tab.evaluate("DaVinciView.draws")
    except Exception as e:
        row["failure"] = str(e)[:120]
    finally:
        if errors:
            row["errors"] = errors[:2]
        await tab.close()
    print(json.dumps(row), flush=True)
    return row


async def main(origin):
    registry = (DOCS / "style/pages.js").read_text(encoding="utf-8")
    routes = json.loads(registry.split("window.CC_PAGES = ")[1].strip().rstrip(";"))["views"]["routes"]
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(channel="chrome", args=["--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--disable-backgrounding-occluded-windows"])
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, service_workers="block")
        async def local(route):
            url = route.request.url
            if not url.startswith(origin):
                return await route.abort()
            if url.startswith(origin + 'godot-fly/'):
                return await route.continue_()
            path = (DOCS / unquote(urlsplit(url).path).lstrip('/')).resolve()
            if path.is_dir():
                path /= 'index.html'
            if not path.is_relative_to(DOCS) or not path.is_file():
                return await route.fulfill(status=404, body='')
            options = {'content_type': 'application/javascript'} if path.suffix in ('.mjs', '.js') else {}
            await route.fulfill(path=path, **options)

        await ctx.route("**/*", local)
        limit = asyncio.Semaphore(3)

        async def run(path):
            async with limit:
                return await check(ctx, origin, path, routes[path]["via"])

        paths = sys.argv[1:] or list(routes)
        rows = await asyncio.gather(*(run(path) for path in paths))
        await browser.close()
        if any("failure" in r or "errors" in r for r in rows):
            raise SystemExit(1)


if __name__ == "__main__":
    serve = functools.partial(Handler, directory=str(DOCS))
    with http.server.ThreadingHTTPServer(('127.0.0.1', 0), serve) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            asyncio.run(main(f'http://127.0.0.1:{server.server_port}/'))
        finally:
            server.shutdown()
