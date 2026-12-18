"""Offline optical check and contact sheet. Run python -m escher.check_linework."""
from html import escape
from pathlib import Path
import sys
from unittest.mock import patch
from playwright.sync_api import sync_playwright
from bodygen.brief import describe
from bodygen.davinci import plan
from . import linework, illustrate, ink

ROOT = Path(__file__).resolve().parents[1]


def check(page):
    # A 100-unit hypotenuse, read at ten times resolution with butt caps.
    # Sample centre pixels independently of the SVG attributes.
    guide = ("trail", "M10 10L90 70")
    for strip, gap in [("###.....###.....###", 5), ("###..###..###", 2)]:
        path = linework.draw(guide, {"trail": (strip, strip)})
        pixels = page.evaluate("""async path => {
            const img = new Image();
            const svg = '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="800" viewBox="0 0 100 80">'+path+'</svg>';
            img.src = 'data:image/svg+xml,' + encodeURIComponent(svg);
            await img.decode();
            const ctx = document.createElement('canvas').getContext('2d');
            ctx.canvas.width=1000; ctx.canvas.height=800;
            ctx.drawImage(img,0,0);
            return Array.from({length:100}, (_,i) =>
                ctx.getImageData(104+i*8,103+i*6,1,1).data[3]>127);
        }""", path)
        assert pixels == [i % (3+gap) < 3 for i in range(100)]
    for bad in [("###...",), ("##...#...##",), ("##....##....##", "#")]:
        try:
            linework.fit(bad)
        except ValueError:
            continue
        raise AssertionError("ambiguous practice accepted")

    captions = {"a":"A fish is approached by a spider.", "b":"A spider is approached by a fish."}
    answers = describe(ROOT, captions)["answers"]
    cards = []
    for key, caption in captions.items():
        scene = plan(dict(graphics=answers[key]["graphics"], initial={}))
        assert scene["pieces"][0]["form"] == ("spider" if key=="a" else "fish")
        svg = illustrate.render(scene, caption)
        original = ink.path("M8 96Q36 100 58 79T160 44", 2, stroke=ink.RED, extra='stroke-dasharray="3 5"')
        assert original in svg
        with patch.dict(linework.PRACTICE, trail=("###..###..###",)*2):
            assert illustrate.render(scene, caption) == svg.replace('dasharray="3 5"', 'dasharray="3 2"')
        cards.append(f"<section>{svg}<p>{escape(caption)}</p></section>")
    page.set_content("""<style>body{margin:0;background:#fcf0d0;color:#482713}
        main{display:flex;width:960px}section{width:480px}
        p{text-align:center;font:23px Georgia}</style><main>""" + "".join(cards) + "</main>")
    page.locator("main").screenshot(path=str(ROOT/"escher/roles.png"))
    print("Two 100-sample lines, three rejections and two caption reversals passed")


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        check(browser.new_page(offline=True))
        browser.close()
