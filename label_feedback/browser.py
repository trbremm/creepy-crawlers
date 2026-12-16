"""Exercise the actual page, then judge the browser board against Python."""
from itertools import product
from pathlib import Path
import sys
from tempfile import gettempdir

from playwright.sync_api import sync_playwright
from .study import run, SENDERS

root = Path(__file__).resolve().parents[1]
url = sys.argv[1] if len(sys.argv)>1 else (root/"docs/babel/keeper.html").as_uri()
with sync_playwright() as pw:
    with pw.chromium.launch(channel="chrome") as browser:
        for width in (1280,390):
            page = browser.new_page(viewport=dict(width=width,height=890))
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.goto(url)
            assert not errors, errors
            for mode, price in (("hit",21),("paid",40),("none",40),("flip",40)):
                page.select_option("#feedback", mode)
                page.click("#reset")
                page.click("#right")
                page.click("#right")
                assert f"Total cost {price}" in page.inner_text("#cost"), page.inner_text("#trail")
                if mode=="hit":
                    page.screenshot(path=str(Path(gettempdir()) / f"keeper{width}.png"))
                    assert "00111 · asked" in page.inner_text("#trail")
            page.select_option("#feedback", "hit")
            page.select_option("#start","10001")
            page.click("#right")
            page.click("#right")
            assert "00011 · waited" in page.inner_text("#trail")
            page.select_option("#scout", "mirror")
            page.click("#left")
            assert "picked 0" in page.locator("#trail li").first.inner_text()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert not errors, errors
            print(width, "controls passed")
        cases = []
        for history, pair in product(product(range(2),repeat=5),product(product(SENDERS,range(2)), repeat=2)):
            cases.append(["".join(map(str, history)), [(s[1],d) for s,d in pair],
                          [[r["buy"], r["action"], "".join(map(str,r["history"]))]
                           for r in run("label", history, pair)]])
        assert page.evaluate("""examples => examples.every(([word,pair,expected]) => {
          const turn=newKeeper(word)
          return pair.every(([s,d],i)=>{
            const r=turn(d,s?"one":"mirror","hit")
            return JSON.stringify([r.paid,r.picked,r.history])===JSON.stringify(expected[i])
          })
        })""", cases)
        print(len(cases), "browser episodes matched")
