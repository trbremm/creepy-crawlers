"""Escher art from measured Genesis signals, with no external assets."""
import argparse
import base64
import gzip
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parent


def render(seed):
    night=json.loads(gzip.decompress((HERE/f"night/{seed}.json.gz").read_bytes()))
    day=json.loads(gzip.decompress((HERE/f"results/{seed}.json.gz").read_bytes()))
    night["sites"]=[m["site"]+50 for m in day["manifest"][::6]]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge")
        page=browser.new_page(offline=True)
        page.goto((HERE.parent/"docs/pattern-garden/index.html").as_uri())
        plate=page.evaluate((HERE/"plate.js").read_text(encoding="utf-8-sig"), night)
        browser.close()
    assert len(plate["descriptions"])==32
    (HERE/f"night/{seed}-escher.png").write_bytes(base64.b64decode(plate["url"].split(",")[1]))
    (HERE/f"night/{seed}-descriptions.json").write_bytes(
        (json.dumps(plate["descriptions"],indent=2)+"\n").encode())


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--seed",default=11,type=int,choices=[11,29,47])
    render(p.parse_args().seed)
