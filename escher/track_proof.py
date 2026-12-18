"""An offline contact sheet of received pixels and measured responses."""
import argparse
from base64 import b64encode
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from pandora.escher_field import FIELD, caption, png, read_png
from pandora.escher_track import shift


def show(folder):
    run = json.loads((folder/'report-11.json').read_bytes())
    original = read_png(FIELD.parent/'reference/010.png')
    shifted = png(shift(original,[2,0],True))
    def data(raw):
        return 'data:image/png;base64,'+b64encode(raw).decode()
    def panel(title,src,text):
        return f'<section><h2>{title}</h2><img src="{data(src)}"><p>{text}</p></section>'
    def xy(p):
        return f'({p[0]}, {p[1]})'
    top = ''
    for key,title in [('fixed','Fixed camera'),('live','Following the bird')]:
        case = run[key]['outputs'][1]
        top += panel(title,shifted,caption(case['ports']))
    sequence = run['straight']['outputs']
    bottom = ''
    for i in [2,3,4,5]:
        case = sequence[i]
        address = case['seen']
        title = 'Seen' if address is not None else 'Predicted'
        text = xy(address if address is not None else case['forecast'])
        bottom += panel(title,(folder/f'frame-{i}.png').read_bytes(),text)
    other = run['reversed']['outputs'][4]['forecast']
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge')
        page = browser.new_page(offline=True,viewport=dict(width=940,height=1400))
        page.set_content("""<style>
        *{box-sizing:border-box}body{margin:0;color:#3c291b;background:#fbf0d9}
        main{padding:36px 42px}h1{font:40px Georgia;margin:0 0 18px}
        h2{color:#7e4627;font:600 22px system-ui;margin:0 0 12px}
        div{display:grid;grid-template-columns:repeat(2,1fr);gap:24px}
        .frames{grid-template-columns:repeat(4,1fr);text-align:center}
        img{display:block;width:100%;image-rendering:pixelated}
        p{font:25px/1.35 Georgia;margin:12px 0}
        hr{margin:24px 0;border:1px solid #d5be96}
        </style>"""+f"""<main><h1>Same picture, two pixels to the right</h1>
        <div>{top}</div><hr><h1>One missing frame</h1><div class="frames">{bottom}</div>
        <p>Offsets are in pixels. The white frame contains no bird.
        Practice moving straight led to a prediction of {xy(sequence[4]['forecast'])}.
        After reversal practice, the same frames led to {xy(other)}.</p></main>""")
        page.locator('main').screenshot(path=folder/'proof.png')
        browser.close()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,default=FIELD.parent/'motion')
    show(parser.parse_args().folder)
