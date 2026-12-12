"""Run from repository root with Playwright and Chrome. Optional argument is published toy URL."""
import json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ref=json.load(open("ribbon/tree/results/attention_fresh.json"))[0]['sample12']
with sync_playwright() as pw:
 b=pw.chromium.launch(channel="chrome",headless=True)
 p=b.new_page(reduced_motion="reduce")
 errors=[]
 p.on("pageerror",lambda e: errors.append(str(e)))
 p.on("response", lambda r: errors.append(r.url) if r.status>=400 else None)
 p.goto(sys.argv[1] if len(sys.argv)>1 else Path("docs/volume/moire.html").resolve().as_uri())
 print(errors,p.title())
 assert "402" in p.evaluate("verify()")
 rows=p.evaluate("""()=>{const s=blank(), k=newAttention(), results=[];for(let t=0;t<316;t++){const cue=t===0?0:t>=180?65:(t>=8&&t<152)||(t>=155&&t<168)?12:null; const phase=k.phase; listen(s,k,cue); results.push([phase,s.active[0]??-1,k.heard,k.level,!!k.speed]);}return results}""")
 for i,v in enumerate(zip(*rows)):
  err=max(abs(a-c) for a,c in zip(v,ref[i]))
  print(i,err)
  assert err<(1e-5 if i==3 else 1e-10)
 def steps(n):
  return p.evaluate("n=>{while(n-->0)step();return [state.active[0],ctl.level,ctl.speed]}",n)
 assert steps(26)[0]==12
 p.click("#blink")
 assert steps(2)[0]==12
 assert steps(12)[0]==12
 p.click("#remove")
 assert steps(10)[::2]==[12,1]
 assert steps(1)[0]==13
 p.click("#remove")
 p.click("#instant")
 assert steps(26)[0]==12
 p.click("#blink")
 assert steps(1)[0]==13
 p.click("#manual")
 p.click("#step")
 p.click("#guided")
 p.set_viewport_size(dict(width=375,height=800))
 assert p.evaluate("document.documentElement.scrollWidth")<=375
 print(errors)
 assert not errors
 b.close()
