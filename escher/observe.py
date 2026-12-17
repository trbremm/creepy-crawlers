"""Optional camera for the exam. Raster capture only, no pen or pupil."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/"escher"/"retinas"

CAMERA = """([card,shape,pose,scale])=>{
  const c=document.createElement('canvas');
  c.width=240; c.height=120;
  const g=c.getContext('2d');
  g.fillStyle='white'; g.fillRect(0,0,240,120);
  BodyDraw.drawPlan(Pyro.kit(g),BodyGen.grow(card,shape),pose,{scale,seed:3});
  const data=g.getImageData(0,0,240,120).data;
  return Array.from({length:240*120},(_,i)=>Math.round(
    .299*data[4*i]+.587*data[4*i+1]+.114*data[4*i+2]));
}"""


def capture(out=OUT):
    out.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge")
        page = browser.new_page()
        page.context.set_offline(True)
        for script in ("style/pyro.js","bodygen/grow.js","bodygen/draw.js"):
            page.add_script_tag(path=str(ROOT/"docs"/script))
        for name in ("pillbug","fish"):
            shape = json.loads((ROOT/f"bodygen/shapes/{name}.shape.json").read_bytes())
            card = json.loads((ROOT/shape["card"]).read_bytes())
            n = card["body"]["segments"]
            for i in range(3):
                if name == "pillbug":
                    scale = min(34,190/(n*.8))
                    legs = [(.24 if j%4<2 else -.24) for j in range(2*n)]
                    if i == 1:
                        legs[0] = -.72
                    if i == 2:
                        legs = [-x for x in legs]
                    pose = dict(x=120,y=60,legs=legs)
                else:
                    scale = 200/(.25*(n+2))
                    bends = [0,.16,-.16][i]
                    pose = dict(x=214,y=60,bends=[bends*(1 if j<n//4 or j>=3*n//4 else -1)
                                                  for j in range(n)])
                pixels = page.evaluate(CAMERA,[card,shape,pose,scale])
                (out/f"{name}{i}.pgm").write_bytes(b"P5\n240 120\n255\n"+bytes(pixels))
        browser.close()


if __name__ == "__main__":
    capture()
