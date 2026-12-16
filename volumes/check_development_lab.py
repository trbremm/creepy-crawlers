"""Open the live lab with local Chrome, exercise its controls and replay the frozen tests."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
results = root/"volumes/results"
reference = json.loads((results/"development_test.json").read_text())


def finish(page):
    return page.evaluate("""() => {
      while(frames.length<40) frames.push(animal.step());
      paint();
      const f=frames.at(-1);
      return [f.early,f.late,animal.switchAt,f.y];
    }""")


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    for width in (1280,390):
        page = browser.new_page(viewport={"width":width,"height":850})
        errors=[]
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto((root/"docs/volume/development-lab.html").as_uri())
        assert not errors, errors
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.click("#step")
        page.click("#play")
        page.wait_for_function("animal.switchAt!==null",timeout=6000)
        page.click("#play")
        warm=finish(page)
        assert warm[:2]==[1,1],warm
        page.select_option("#mode","cold")
        cold=finish(page)
        assert cold[:2]==[1,0] and cold[-1]*warm[-1]<0
        page.select_option("#mode","attach")
        attached=finish(page)
        assert attached[:3]==[1,1,None] and attached[-1]==warm[-1]
        page.select_option("#mode","normal")
        page.click("#mirror")
        mirror=finish(page)
        assert mirror[:2]==[1,1] and mirror[-1]*warm[-1]<0
        page.select_option("#supply","slow")
        assert finish(page)[2]>warm[2]
        page.select_option("#seed","11")
        page.click("#restart")
        assert page.evaluate("frames.length")==1
        assert not errors, errors
        if width==1280:
            for line in reference["lines"]:
                counts=page.evaluate("""seed=>nursery.worlds.reduce((sum,w)=>{
                  const a=nursery.hatch(nursery.lines[seed],w);
                  let f;
                  for(let t=0;t<40;t++) f=a.step();
                  return [sum[0]+f.early,sum[1]+f.late];
                },[0,0])""",line["seed"])
                assert counts==[256,line["results"]["normal"]["late"]],counts
        print(width, "warm, cold, attach, mirror", warm,cold,attached,mirror)
        page.close()
    browser.close()
