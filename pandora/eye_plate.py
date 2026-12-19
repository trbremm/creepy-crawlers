"""Reconstruct each frame from real press events, including wasted ink."""
from playwright.sync_api import sync_playwright
import sys
from .outline_plate import load
from .sketch_plate import sheet
from .sketch import HOME


def frames(row):
    p=[0]*432
    out=[p.copy()]
    for event in row["events"]:
        if event["kind"] in ("ink","retry"):
            m=event["m"]
            for i in range(5):
                j=m["i"]+i*(m["dx"]+24*m["dy"])
                p[j]=min(1,p[j]+m["pressure"])
        out.append(p.copy())
    assert p==row["paper"]
    return out


def render(browser,seed):
    rows=load(f"eye-{seed}")["rows"]
    for r in rows:
        frames(r)
    sheet(browser,[(name,rows[i]["paper"]) for name,i in
                   [("Always look",2),("Never look",1),("False view",3),("Paid choice",0)]],"eye-choices")
    for i,r in enumerate(rows[:4]):
        seq=frames(r)
        sheet(browser,[(f"{n} spent",seq[n]) for n in (0,5,10,len(seq)-1)],f"eye-run-{i}")
    seq=frames(rows[0])
    sheet(browser,[(label,seq[n]) for label,n in
                   [("5 spent",5),("10 spent",10),("15 / dry",15),("17 / repaired",17)]],"eye-progress")
    if (HOME/f"focus-{seed}.json").exists():
        focused=load(f"focus-{seed}")["rows"]
        row=focused[3]
        seq=frames(row)
        j=next(i for i,e in enumerate(row["events"]) if e["kind"]=="dry")
        sheet(browser,[("Dry stroke",seq[j+1]),("After looking",seq[j+2]),
                       ("Next action",seq[j+3]),("Final",seq[-1])],"eye-fix")
        sheet(browser,[("Old eye",rows[21]["paper"]),("Learned eye",row["paper"]),
                       ("One unit less",focused[6]["paper"])],"eye-overlap")


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        render(browser,29)
        browser.close()
