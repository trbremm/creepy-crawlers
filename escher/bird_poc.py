"""Record the actual studio response. No geometry, training or renderer changes."""
import argparse
import base64
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REQUEST = "Draw a bird."


def run(out,live):
    out.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge")
        page = browser.new_page(offline=True,reduced_motion="reduce")
        page.goto((HERE.parent/"docs/escher/index.html").as_uri())
        def send(text):
            page.fill("#request",text)
            page.evaluate("document.getElementById('say').requestSubmit()")
            return page.inner_text("#response")
        direct = send(REQUEST)
        print(ascii(direct),flush=True)
        if live:
            from pandora.escher_hive import intake, locate
            locate()
            draft = intake(REQUEST,[])
        else:
            draft = json.loads((HERE/"bird/intake.json").read_bytes())
        assert draft["request"] == REQUEST and draft["status"]=="review"
        reply=send(draft["draft"])
        print(ascii(reply),flush=True)
        assert reply.startswith("Sketch") and page.evaluate("subject.value==='sketch'")
        raw=page.evaluate("document.getElementById('paper').toDataURL()")
        (out/"paper.png").write_bytes(base64.b64decode(raw.split(",")[1]))
        (out/"intake.json").write_text(json.dumps(draft,indent=2)+"\n","utf8")
        (out/"responses.json").write_text(json.dumps([direct,reply],indent=2)+"\n","utf8")
        sheet=browser.new_page(offline=True,viewport={"width":960,"height":920})
        sheet.set_content("""<style>
        body{margin:0}figure{margin:0;width:960px;background:#f8eed9;color:#432916}
        img{display:block;width:960px}figcaption{padding:24px 36px 29px;
        font:24px/1.5 Georgia}div{margin:4px 0}
        b{display:inline-block;width:185px;font:600 16px system-ui;color:#765334}
        </style><figure><img><figcaption><div><b>Original request</b><span></span></div>
        <div><b>Sent to Escher</b><span></span></div></figcaption></figure>""")
        sheet.evaluate("""async ([src,...texts])=>{
          const im=document.querySelector('img');im.src=src;await im.decode();
          document.querySelectorAll('span').forEach((s,i)=>s.textContent=texts[i]);
        }""",[raw,REQUEST,draft["draft"]])
        sheet.locator("figure").screenshot(path=out/"captioned.png")
        browser.close()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--live",action="store_true")
    args=parser.parse_args()
    run(args.out,args.live)
