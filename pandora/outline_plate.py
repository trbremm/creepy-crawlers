"""Reproduce the two-scale comparison from saved pen movements."""
import json
import sys
from playwright.sync_api import sync_playwright
from .sketch import HOME,SEEDS
from .sketch_plate import sheet,replay


def load(name):
    return json.loads((HOME/f"{name}.json").read_bytes())


def render(browser):
    stops=[]
    for seed in SEEDS:
        d=load(f"outline-{seed}")
        t=d["test"]
        log=[dict(move=m) for m in t["moves"]]
        n=len(log)
        assert replay(log,n)==t["paper"]
        stops.append((f'{n} marks',t["paper"]))
        old=load(f"space-{seed}")["test"]
        stages=[("Earlier pen",old["exam"]["live"]["paper"])]
        for i in [n//3,2*n//3,n]:
            stages.append((f"{i} marks",replay(log,i)))
        sheet(browser,stages,f"change-{seed}")
    sheet(browser,[("Reference",load("references")[1])]+stops,"two-scales")
    stages=[]
    for name in ["space","outline","join","piece"]:
        r=load(f"{name}-29")["test"]
        p=r["paper"] if name!="space" else r["exam"]["live"]["paper"]
        title=dict(space="Early pen",outline="Local eye",join="Strict eye",piece="Pulse eye")[name]
        stages.append((title+" / "+str(r["limit"]),p))
    sheet(browser,stages,"lessons")
    t=load("piece-29")["test"]
    log=[dict(move=m) for m in t["moves"]]
    n=t["limit"]
    sheet(browser,[(f"{i} marks",replay(log,i)) for i in [4,9,n-1,n]],"last-stroke")


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        render(browser)
        browser.close()
