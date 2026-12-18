"""Print the three-panel explanatory plate from live Garden canvases."""
import base64
from pathlib import Path
from playwright.sync_api import sync_playwright


def plate():
    root = Path(__file__).resolve().parents[1]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge')
        page = browser.new_page()
        page.context.set_offline(True)
        page.goto((root/'docs/pattern-garden/index.html').as_uri())
        original = page.input_value('#words')
        page.evaluate("""() => {
          window.plate=document.createElement('canvas');
          plate.width=1500;plate.height=325;
        }""")
        for i,text in enumerate([original, original+' Give the second reed 3 leaves.',
                                 original.replace('five','seven')]):
            page.fill('#words', text)
            page.click('#run')
            assert page.inner_text('#status').startswith('Drawn')
            page.evaluate("""i=>{
              const ctx=plate.getContext('2d');
              ctx.drawImage(paper,500*i,0,500,325);
              Pyro.kit(ctx).label(['Five leaves each','Edit only the second','Edit the shared reed'][i],
                  500*i+250,37,{size:23,align:'center',bold:true});
            }""", i)
        png = page.evaluate('plate.toDataURL()')
        (root/'oppenheimer/results/garden/garden.png').write_bytes(base64.b64decode(png.split(',')[1]))
        browser.close()


if __name__ == '__main__':
    plate()
