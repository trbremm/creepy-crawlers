"""Show the recursive request, final drawing and separate read-back."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from pandora.escher_field import FIELD, caption, compose, describe, png, read_png

PROMPTS = [
    "Draw a bird with eyes that, unlike the wings that are circular, are sparkling and wings that are circular.",
    "Draw a bird with eyes that, unlike the wings that are sparkling, are circular and wings that are sparkling.",
]


def proof(folder):
    images,trace = compose(PROMPTS,folder=folder)
    paths = [folder/'a.png',folder/'b.png']
    for path,rgb,case,expected in zip(paths,images,trace,[[0,1,0],[1,0,0]],strict=True):
        assert case['ports']==expected
        path.write_bytes(png(rgb))
        assert rgb==read_png(folder/('010.png' if path==paths[0] else '100.png'))
    # The reader is never told that its inputs were reversed.
    readings = describe(paths[::-1],folder=folder)[::-1]
    for item,response in zip(trace,readings,strict=True):
        assert item['ports']==response['ports']
        item['reading']=caption(response['ports'])
    (folder/'requests.json').write_text(json.dumps(trace,indent=2)+'\n','utf8')
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge')
        page = browser.new_page(offline=True,viewport=dict(width=940,height=960))
        page.set_content("""<style>
        body{margin:0;color:#342313;background:#f9efd8}
        main{display:grid;grid-template-columns:repeat(2,1fr)}
        section{padding:24px;border:1px solid #d6bd94}
        img{display:block;width:100%;image-rendering:pixelated}
        p{font:24px/1.35 Georgia;margin:9px 0}
        b{display:block;font:600 16px system-ui;letter-spacing:1px;color:#865630;margin-top:22px}
        </style><main></main>""")
        import base64
        for path,row in zip(paths,trace):
            page.evaluate("""async ([src,text,reading])=>{
              const s=document.createElement('section')
              s.innerHTML='<img><b>REQUEST</b><p></p><b>READ BACK FROM PIXELS</b><p></p>'
              const ps=s.querySelectorAll('p')
              ps[0].textContent=text;ps[1].textContent=reading
              document.querySelector('main').append(s)
              s.firstChild.src=src;await s.firstChild.decode()
            }""",['data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode(),
                   row['request'],row['reading']])
        page.locator('main').screenshot(path=folder/'proof.png')
        browser.close()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,default=FIELD)
    proof(parser.parse_args().folder)
