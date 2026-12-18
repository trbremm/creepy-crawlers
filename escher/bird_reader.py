"""Ask a saved reader, then pass its unedited output into the offline studio."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from pandora.escher_requests import HOME, ROOT, read


def draw(saved, prompts, out, before=None, labels=('Before','After')):
    outputs = read(json.loads(saved.read_bytes()), prompts)
    panels = list(zip(prompts,outputs))
    if before:
        previous = read(json.loads(before.read_bytes()),prompts)
        panels = [(label+prompt,plan) for prompt,old,new in zip(prompts,previous,outputs)
                  for label,plan in [(labels[0]+' · ',old),(labels[1]+' · ',new)]]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge')
        studio = browser.new_page(offline=True, reduced_motion='reduce')
        studio.goto((ROOT/'docs/escher/index.html').as_uri())
        sheet = browser.new_page(offline=True, viewport={'width':1000,'height':1000})
        sheet.set_content("""<style>
        body{margin:0;background:#fbf1db;color:#432916}
        main{display:grid;grid-template-columns:repeat(2,1fr)}
        figure{margin:0;border:1px solid #dfcfac}img{width:100%;display:block}
        figcaption{padding:12px 20px 20px;font:22px/1.3 Georgia}
        small{display:block;color:#705337;font:16px/1.35 system-ui;margin-top:8px}
        </style><main></main>""")
        if len(panels)==1:
            sheet.locator('main').evaluate("m=>m.style.gridTemplateColumns='1fr'")
        for prompt, plan in panels:
            studio.fill('#request',plan)
            studio.evaluate("document.getElementById('say').requestSubmit()")
            reply = studio.inner_text('#response')
            print(prompt,ascii(reply))
            if not reply.startswith('Sketch'):
                raise ValueError(reply)
            src = studio.locator('#paper').evaluate('c=>c.toDataURL()')
            sheet.evaluate("""async ([src,request,plan])=>{
              const f=document.createElement('figure');
              f.innerHTML='<img><figcaption></figcaption>';
              const cap=f.lastChild, detail=document.createElement('small');
              cap.textContent=request;detail.textContent=plan;cap.append(detail);
              document.querySelector('main').append(f);
              f.firstChild.src=src;await f.firstChild.decode()
            }""",[src,prompt,plan])
        sheet.locator('main').screenshot(path=out)
        browser.close()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--saved',type=Path,default=HOME/'learning/11.json')
    parser.add_argument('--before',type=Path)
    parser.add_argument('--labels',nargs=2,default=['Before','After'])
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('requests',nargs='*')
    args=parser.parse_args()
    draw(args.saved,args.requests or [
        'Draw a bird.',
        'Draw a bird with ring eyes and star wings.',
        'Draw a bird with star eyes and ring wings.',
        'Draw a bird with star eyes and star wings.',
        'Draw a bird with dot eyes and star wings.',
        'Draw a bird with star eyes and striped wings.'],args.out,args.before,args.labels)
