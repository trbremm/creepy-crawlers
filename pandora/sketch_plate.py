"""Display actual marks at selected steps, with no interpolation."""
from .sketch import HOME
import json
import base64
import sys
from playwright.sync_api import sync_playwright


def sheet(browser,frames,name):
    page=browser.new_page(offline=True)
    data=page.evaluate("""frames=>{
      const c=document.createElement("canvas"),g=c.getContext("2d");
      c.width=frames.length*304;c.height=290;
      g.fillStyle="#f6e8cc";g.fillRect(0,0,c.width,c.height);
      frames.forEach(([label,paper],j)=>{
        for(let i=0;i<432;i++)if(paper[i]){
          g.fillStyle=["#f6e8cc","#dfc49c","#b69c7e","#87746a","#594d54","#332d37"][Math.round(5*paper[i])];
          g.fillRect(j*304+20+i%24*11,12+Math.floor(i/24)*11,11,11);
        }
        g.textAlign="center";g.font="bold 21px Georgia";g.fillStyle="#432e22";
        g.fillText(label,j*304+152,250);
      });
      return c.toDataURL();
    }""",frames)
    page.close()
    (HOME/(name+".png")).write_bytes(base64.b64decode(data.split(",")[1]))


def replay(log,n):
    paper=[0]*432
    for frame in log[:n]:
        a=frame["move"]
        if a is None:
            break
        for j in range(5):
            p=a["i"]+j*(a["dx"]+24*a["dy"])
            paper[p]=min(1,paper[p]+a["pressure"])
    return paper


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        d=json.loads((HOME/"11.json").read_bytes())
        log=d["school"]["stages"][-1]["log"]
        assert replay(log,9)==d["test"]["exam"]["live"]["paper"]
        sheet(browser,[(f"{n} strokes",replay(log,n)) for n in (0,5,9,len(log)-1)],"first")
        runs=[json.loads((HOME/f"space-{seed}.json").read_bytes())["test"] for seed in (29,47,11)]
        log=runs[0]["exam"]["live"]["log"]
        sheet(browser,[(f"{n} strokes",replay(log,n)) for n in (0,4,8,12)],"progress")
        sheet(browser,[("Reference",json.loads((HOME/"references.json").read_bytes())[1])]+
              [(str(r["limit"])+" strokes",r["exam"]["live"]["paper"]) for r in runs],"stops")
        sheet(browser,[(title,item["paper"]) for title,item in
              zip(["Rock","Ball","Block","Peak"],runs[0]["all"][1:])],"others")
        browser.close()
