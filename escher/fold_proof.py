"""Contact sheet from unedited Escher exposures."""
import argparse
from base64 import b64encode
from html import escape
import json
from pathlib import Path
from playwright.sync_api import sync_playwright


def show(folder):
    requests = json.loads((folder/'requests.json').read_bytes())
    def panel(key,port,title):
        src = b64encode((folder/f'{key}-{port}.png').read_bytes()).decode()
        return f'<section><h2>{title}</h2><img src="data:image/png;base64,{src}"></section>'
    first = ''.join(panel(k,'010',t) for k,t in [
        ('prior','Earlier pupil'),('apart','New pupil'),('apart-strip','New pupil after loss')])
    second = ''.join(panel(k,'100',t) for k,t in [
        ('together-strip','Copies together'),('apart-strip','Copies separated'),('apart-both','Both routes lost')])
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge')
        page = browser.new_page(offline=True,viewport=dict(width=1080,height=1500))
        page.set_content("""<style>
        body{margin:0;color:#452915;background:#fcf1d9}
        main{padding:36px 40px}header{font:600 19px system-ui;color:#91522c;letter-spacing:2px}
        h1{font:40px Georgia;margin:15px 0} h2{font:600 22px system-ui;color:#854325;margin:5px 0 12px}
        div{display:grid;grid-template-columns:repeat(3,320px);gap:20px}
        img{display:block;width:320px;image-rendering:pixelated}
        p{font:26px/1.35 Georgia;margin:16px 0 10px}
        hr{margin:26px 0;border:1px solid #d2b88b}
        footer{font:21px/1.4 system-ui;margin-top:22px}
        </style>"""+f"""<main><header>ESCHER &nbsp; / &nbsp; PICTURE MEMORY &nbsp; · &nbsp; SEED 11</header>
        <h1>Can Escher keep the eyes?</h1><div>{first}</div>
        <p>“{escape(requests[0]['request'])}”</p><hr>
        <h1>Swap the markings and cut the same rows</h1><div>{second}</div>
        <p>“{escape(requests[1]['request'])}”</p>
        <footer>The cut removes 12 rows of stored contacts. Separate copies sit 40 rows apart.
        The final cut removes both matching strips. All drawings are 80 × 80 pixels, enlarged four times.</footer>
        </main>""")
        page.locator('main').screenshot(path=folder/'proof.png')
        browser.close()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,required=True)
    show(parser.parse_args().folder)
