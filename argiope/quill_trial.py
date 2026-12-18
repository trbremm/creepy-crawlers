"""Paired offline arenas in Chrome. Freeze rendering and background schooling."""
from pathlib import Path
import json
import sys
from playwright.sync_api import sync_playwright

PAGE = Path(__file__).resolve().parents[1]/"docs/critters/index.html"
HOOK = """
window.trial = cut => {
  outcomeFeedback = !cut;
  const start = AG.map(a=>[a.t,...posOf(a)]);
  let switches=0, meals=0, rapid=0;
  const seen=new Map();
  for(let i=0;i<1000;i++){
    arenaStep(); steps++; ctxSave(WA);
    for(const a of AG){
      const {active,eaten,caches}=a.c;
      const prev=seen.get(a);
      const changed=prev && active!==prev.active;
      if(changed) {
        switches++;
        if(i-prev.t<=5) rapid++;
      }
      meals+=eaten+caches-(prev?.food||0);
      seen.set(a,{active,t:changed||!prev?i:prev.t,food:eaten+caches});
    }
  }
  return {start,switches,rapid,meals,deaths};
};
"""


def run():
    anchor = "resize(); makePaper(); newLook(); setType('insect');"
    text = PAGE.read_text(encoding="utf8")
    assert text.count(anchor) == 1
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        for seed in (list(map(int, sys.argv[1:])) or [11,23,37]):
            start = None
            for mode in ["hand","quill","cut"]:
                page = browser.new_page()
                page.route(PAGE.as_uri(), lambda r: r.fulfill(
                    body=text.replace(anchor, HOOK+anchor), content_type="text/html; charset=utf-8"))
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.add_init_script(f"""let seed={seed};
                  Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
                  window.requestAnimationFrame=()=>0;""")
                page.goto(PAGE.as_uri())
                assert not errors, errors
                page.evaluate("id=>document.getElementById(id).click()", "hand" if mode=="hand" else "quill")
                result = page.evaluate("cut=>trial(cut)",mode=="cut")
                assert not errors, errors
                initial = result.pop("start")
                assert len(initial)==8 and (start is None or start == initial), len(initial)
                start = initial
                print(json.dumps(dict(seed=seed, mode=mode, **result)), flush=True)
                page.close()
        browser.close()


if __name__ == "__main__":
    run()
