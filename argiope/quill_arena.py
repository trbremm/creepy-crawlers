"""Replay default, uninterrupted Ink Critters physics with and without fork guidance."""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

PAGE = Path(__file__).resolve().parents[1]/"docs/critters/index.html"
HOOK = """
window.walk = (enabled) => {
  islandRoutes=enabled;
  const bugs=new Set(AG);
  const initial=AG.map(a=>[a.t,...posOf(a)]);
  for(let i=0;i<1200;i++){
    arenaStep(); steps++; ctxSave(WA);
    for(const a of AG) bugs.add(a);
  }
  const rows=[...bugs].map(a=>{
    const q=a.c.mem.quill;
    return [!!q,q?.turns||0,q?.climbs||0,q?.looks||0,q?.meals||0,a.c.eaten+a.c.caches];
  });
  return {initial,patches:groves.length,chooser,deaths,rows};
};
"""


def run():
    anchor="resize(); makePaper(); newLook(); setType('insect');"
    text=PAGE.read_text(encoding="utf8")
    assert text.count(anchor)==1
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="chrome")
        for seed in list(map(int,sys.argv[1:])) or [11,23,37]:
            start=None
            for enabled in (True,False):
                p=browser.new_page()
                errors=[]
                p.on("pageerror",lambda e: errors.append(str(e)))
                p.set_default_timeout(120000)
                p.route(PAGE.as_uri(),lambda r:r.fulfill(body=text.replace(anchor,HOOK+anchor),
                        content_type="text/html; charset=utf-8"))
                p.add_init_script(f"""let seed={seed};
                  Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
                  window.requestAnimationFrame=()=>0;""")
                p.goto(PAGE.as_uri())
                assert not errors,errors
                result=p.evaluate("enabled=>walk(enabled)",enabled)
                assert not errors,errors
                initial=result.pop("initial")
                assert result["chooser"]=="quill" and (start is None or start==initial)
                start=initial
                print(json.dumps(dict(seed=seed,enabled=enabled,**result)),flush=True)
                p.close()
        browser.close()


if __name__=="__main__":
    run()
