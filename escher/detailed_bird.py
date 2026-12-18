"""Run hand-written descriptions through the existing studio and caption its canvas."""
import argparse
import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
STUDIO = HERE.parent/"docs/escher/index.html"


def render(out):
    out.mkdir(exist_ok=True,parents=True)
    words=(HERE/"bird/details.txt").read_text("utf8").strip().splitlines()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge")
        page=browser.new_page(offline=True,reduced_motion="reduce")
        page.goto(STUDIO.as_uri())
        for i,text in enumerate(words):
            page.fill("#request",text)
            page.evaluate("document.getElementById('say').requestSubmit()")
            reply=page.inner_text("#response")
            print(i,ascii(reply),flush=True)
            assert reply.startswith("Sketch") and page.evaluate("subject.value==='sketch'")
            src=page.evaluate("document.getElementById('paper').toDataURL()")
            if i==len(words)-1:
                (out/"owl.png").write_bytes(base64.b64decode(src.split(",")[1]))
            sheet=browser.new_page(offline=True,viewport={"width":960,"height":1200})
            sheet.set_content("""<style>
            *{box-sizing:border-box}body{margin:0}figure{margin:0;width:960px;
            background:#fbf1db;color:#432916}img{display:block;width:960px}
            figcaption{padding:30px 44px 38px;font:29px/1.36 Georgia}
            b{display:block;font:600 19px system-ui;letter-spacing:2px;
            margin-bottom:12px;color:#785131}</style>
            <figure><img><figcaption><b>DESCRIPTION SENT TO ESCHER</b><span></span></figcaption></figure>""")
            sheet.evaluate("""async ([src,text])=>{
              const im=document.querySelector('img');im.src=src;await im.decode();
              document.querySelector('span').textContent=text;
            }""",[src,text])
            sheet.locator("figure").screenshot(path=out/f"study-{i+1}.png")
            sheet.close()
        browser.close()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    render(parser.parse_args().out)
