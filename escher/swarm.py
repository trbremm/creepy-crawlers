"""Text-only ladder from a supplied artwork. The artwork is never a runtime input."""
import argparse
import json
from pathlib import Path

PROMPTS = [
    "Draw a quiet encounter between a beekeeper and a swarm of bees.",
    "Draw a beekeeper on the left facing a human figure made of bees on the right. The swarm reaches across and touches the beekeeper's veil.",
    "Draw a tall beekeeper in a white suit and boots on the left, arms hanging down. A rounded helmet has a dark mesh visor. On the right a slender barefoot figure made of black and gold bees leans forward and reaches to the visor. Loose bees scatter over cream paper. Use brown pen strokes and crosshatching.",
    "Draw a broad white upright shape on the left with a round white head and a dark band across the face. Draw a narrow dark curved shape on the right with a round dark head and gold dots. A pale horizontal arm joins the right shape to the left head.",
]


def drafts(out):
    from pandora.escher_hive import intake, locate
    locate()
    out.mkdir(parents=True,exist_ok=False)
    rows = []
    for text in PROMPTS:
        try:
            row = intake(text,[])
        except (ValueError,RuntimeError) as exc:
            row = dict(status='error',reason=str(exc))
        rows.append(row)
        print(ascii(row),flush=True)
        (out/'drafts.json').write_text(json.dumps(rows,indent=2)+'\n','utf8')

SHAPES = [
    "Draw a tall white oval on the left. Draw a white circle at its tip. Draw a tall black oval on the right. Draw a black circle at its tip.",
    "Draw a thick white straight tube with two small brown bands. Draw a large white circle at its tip with five dark stripes. Draw a black wavy tube with twenty gold dots on both sides. Draw a black circle at its tip with twelve gold dots on both sides.",
    "Draw a thick white straight tube. Draw a large white circle at its tip with five dark stripes. Draw a black tube bending left with twenty gold dots on both sides. Draw a large black circle at its tip with ten gold spots on both sides. Draw a thin white horizontal arm at the top with two gold bands.",
]


CHAIN = ("Draw a thick white straight tube with two brown bands. "
         "Draw a large white circle at its tip with seven dark stripes. "
         "Draw a black tube bending left with sixteen gold spots on both sides and eleven gold dots down the center. "
         "Draw a black circle at its tip with eight gold dots on both sides and seven gold spots down the center. "
         "Draw a small black horizontal tube at its base with six gold dots on both sides. "
         "Draw a large black horizontal tube at its base with seven gold dots on both sides. "
         "Draw a large white thin horizontal tube at its base. "
         "Draw a large white thin horizontal tube at its base. "
         "Draw a small white horizontal oval at its base.")
SHAPES.append(CHAIN)


def study(out):
    from base64 import b64decode
    from playwright.sync_api import sync_playwright
    from pandora.escher_field import FIELD
    raw = json.loads((out/'drafts.json').read_bytes())
    assert [r['request'] for r in raw]==PROMPTS
    inputs = PROMPTS + SHAPES
    from pandora.escher_clauses import interpret
    model = json.loads((FIELD.parents[1]/'clauses/11.json').read_bytes())
    plans,runs = interpret(model,inputs)
    (out/'reader.json').write_text(json.dumps([dict(text=t,ok=r['ok'],plan=p)
        for t,r,p in zip(inputs,runs,plans,strict=True)],indent=2)+'\n','utf8')
    cases = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge')
        def draw(name,text):
            page = browser.new_page(offline=True,reduced_motion='reduce')
            page.goto((Path(__file__).resolve().parents[1]/'docs/escher/index.html').as_uri())
            page.fill('#request',text)
            page.evaluate("document.getElementById('say').requestSubmit()")
            reply = page.inner_text('#response')
            row = dict(name=name,text=text,response=reply)
            if reply.startswith('Sketch'):
                data = page.evaluate("document.getElementById('paper').toDataURL()")
                if name in ('parts-4','move'):
                    row['anchors'] = page.evaluate("""() => {
                      const layer=[], c=document.createElement('canvas');
                      c.width=1200; c.height=780;
                      drawDescription(sketch,c.getContext('2d'),state.time,state.sun,layer);
                      return layer.map(p=>p.origin);
                    }""")
                row['image'] = name+'.png'
                (out/row['image']).write_bytes(b64decode(data.split(',')[1]))
            page.close()
            cases.append(row)
            print(name,ascii(reply),flush=True)
        for i,r in enumerate(raw,1):
            draw(f'direct-{i}',r['request'])
            if 'draft' in r:
                draw(f'hive-{i}',r['draft'])
        for i,s in enumerate(SHAPES,1):
            draw(f'parts-{i}',s)
        draw('move',CHAIN.replace('bending left','bending right'))
        browser.close()
    first,second = cases[-2:]
    assert first['anchors'][:2]==second['anchors'][:2]
    assert first['anchors'][-1][0]<second['anchors'][-1][0]
    (out/'results.json').write_text(json.dumps(cases,indent=2)+'\n','utf8')

def proof(out):
    from base64 import b64encode
    from html import escape
    from playwright.sync_api import sync_playwright
    rows = json.loads((out/'results.json').read_bytes())
    def card(r):
        name = r['name']
        src = b64encode((out/r['image']).read_bytes()).decode()
        label = 'HIVE DRAFT' if 'hive' in name else 'DIRECT SHAPE INSTRUCTIONS'
        request = ''
        if 'hive' in name:
            request = f"<p>{escape(PROMPTS[int(name[-1])-1])}</p>"
        return (f'<article><img src="data:image/png;base64,{src}">{request}'
                f'<b>{label}</b><p>{escape(r["text"])}</p></article>')
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge')
        page = browser.new_page(offline=True,viewport=dict(width=1120,height=1500))
        for mode,title in [('hive','What the hive made of the words'),('parts','What the studio could place')]:
            cards = ''.join(card(r) for r in rows if r['name'].startswith(mode) and 'image' in r)
            page.set_content("""<style>
            body{margin:0;color:#422817;background:#f9efd8}main{padding:30px}
            header{font:600 19px system-ui;letter-spacing:2px;color:#865630}
            h1{font:42px Georgia;margin:12px 0 24px}div{display:grid;grid-template-columns:repeat(2,1fr);gap:26px}
            img{display:block;width:100%}b{display:block;font:600 17px system-ui;letter-spacing:1px;
            color:#865630;margin:14px 0 0}p{font:22px/1.26 Georgia;margin:9px 0}
            </style>"""+f'<main><header>ESCHER &nbsp; / &nbsp; THE BEEKEEPER</header><h1>{title}</h1><div>{cards}</div></main>')
            page.locator('main').screenshot(path=out/f'{mode}.png')
        pics = [b64encode((out/r['image']).read_bytes()).decode() for r in rows[-2:]]
        pair = ''.join(f'<section><img src="data:image/png;base64,{src}"><b>{label}</b></section>'
                       for src,label in zip(pics,['BENDING LEFT','BENDING RIGHT']))
        page.set_content("""<style>body{margin:0;color:#422817;background:#f9efd8}
            main{padding:32px}h1{font:42px Georgia;margin:0 0 22px}
            div{display:grid;grid-template-columns:repeat(2,1fr);gap:22px}
            img{display:block;width:100%}b{display:block;font:600 19px system-ui;letter-spacing:1px;
            color:#865630;margin:12px 0}p{font:25px/1.35 Georgia;margin:12px 0}</style>"""+
            f'<main><h1>The beekeeper · changing one word</h1><div>{pair}</div>'
            f'<p>{escape(CHAIN)}</p><p>Second run · Replace “bending left” with “bending right”.</p></main>')
        page.locator('main').screenshot(path=out/'touch.png')
        browser.close()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--consult',action='store_true',help='Ask the installed local hive for new drafts')
    args = parser.parse_args()
    if args.consult:
        drafts(args.out)
    else:
        args.out.mkdir(parents=True,exist_ok=False)
        (args.out/'drafts.json').write_bytes(Path(__file__).with_name('swarm').joinpath('drafts.json').read_bytes())
    study(args.out)
    proof(args.out)
