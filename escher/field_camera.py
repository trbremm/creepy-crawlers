"""Capture the pre-existing studio as a reference teacher only."""
import argparse
from itertools import product
from pathlib import Path
from playwright.sync_api import sync_playwright
from pandora.escher_inlets import load
from pandora.escher_requests import ROOT
from pandora.escher_field import WINGS, EYES, CHESTS, png, name


def capture(folder):
    folder.mkdir(exist_ok=True,parents=True)
    records = load('lessons','exam','fresh','reserve')
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge')
        page = browser.new_page(offline=True,reduced_motion='reduce')
        page.goto((ROOT/'docs/escher/index.html').as_uri())
        for i,j,k in product(range(4),range(3),range(3)):
            prompt = f"Draw a bird with {EYES[j]} eyes and {WINGS[i]} wings."
            plan = records[prompt].replace('teal oval',CHESTS[k]+' oval')
            page.fill('#request',plan)
            page.evaluate("document.getElementById('say').requestSubmit()")
            assert page.inner_text('#response').startswith('Sketch')
            # Same square aperture for all pupils, including all withheld views.
            rgb = page.locator('#paper').evaluate("""c=>{
                const m=document.createElement('canvas');m.width=m.height=80;
                const g=m.getContext('2d');g.imageSmoothingQuality='high';
                const side=c.height*.80;
                g.drawImage(c,(c.width-side)/2,0,side,side,0,0,80,80);
                return Array.from(g.getImageData(0,0,80,80).data).filter((_,i)=>i%4!==3)
            }""")
            (folder/name([i,j,k])).write_bytes(png(rgb))
        browser.close()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    capture(parser.parse_args().out)
