"""Render the saved motor observations, without reconstructing the scene."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT=Path(__file__).parent/"seam"
rows={r["kind"]:r for r in json.loads((OUT/"varied/trace.json").read_bytes())}
assert rows["line"]["scene"]["a"]==rows["twin"]["scene"]["a"]
assert rows["line"]["scene"]["b"]==rows["twin"]["scene"]["b"]

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="msedge")
    page=browser.new_page(offline=True,viewport={"width":1000,"height":520})
    page.set_content("""<style>
    *{box-sizing:border-box}body{margin:0;padding:24px 32px;background:#f6ead1;color:#42291b;
    font:17px Georgia}h1{font-size:30px;font-weight:normal;margin:0 0 7px}
    #plate{display:grid;grid-template-columns:150px repeat(3,1fr);align-items:center;
    text-align:center;gap:12px 20px;margin-top:24px}
    .name{text-align:left;font-weight:bold}canvas{width:242px;height:110px;display:block;margin:auto}
    small{display:block;font:15px Georgia;margin-top:7px}
    </style><h1>One missing column</h1>
    The two drawings have identical ends. The shaded column is hidden from both eyes.
    <div id="plate"><div></div><b>What the eyes see</b><b>Blind guess</b><b>After one look</b></div>""")
    page.evaluate("""rows=>{
      const plate=document.querySelector('#plate');
      for(const kind of ['line','twin']){
        const {scene,actions}=rows[kind];
        const title=document.createElement('div');title.className='name';
        title.textContent=kind==='line'?'Continuous line':'Real gap';
        plate.append(title);
        for(const mode of ['input','blind','intact']){
          const div=document.createElement('div'),c=document.createElement('canvas');
          c.width=484;c.height=220;
          const ctx=c.getContext('2d');ctx.scale(2,2);
          const [ask,sample,last]=actions[mode]||[];
          for(let y=0;y<5;y++)for(let x=0;x<11;x++){
            const mid=x===5;
            const v=mid?+(last===y+1):x<5?scene.a[5*y+x]:scene.b[5*y+10-x];
            ctx.fillStyle=mid?(mode==='input'?'#d8ad67':'#e2efe9'):'#fff9eb';
            ctx.fillRect(x*22,y*22,21,21);
            ctx.globalAlpha=v;
            ctx.fillStyle=mid?'#106c62':'#432618';
            ctx.fillRect(x*22,y*22,21,21);ctx.globalAlpha=1;
          }
          if(sample!==null && mode==='intact'){
            ctx.strokeStyle='#106c62';ctx.lineWidth=2;
            ctx.strokeRect(111,(ask-6)*22+1,19,19);
          }
          const label=document.createElement('small');
          label.textContent=mode==='input'?'Same visible pixels':
            (mode==='intact'?'Read row '+(ask-5)+' · ':'')+(last?'Ink on row '+last:'Leave blank');
          div.append(c,label);plate.append(div);
        }
      }
    }""",rows)
    page.screenshot(path=OUT/"twins.png")
    browser.close()
