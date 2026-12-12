"""Verify local file replay in Chrome, optionally against a published URL."""
from pathlib import Path
import json
import sys
from playwright.sync_api import sync_playwright
from light_compass import demo
from io import StringIO

url = sys.argv[1] if len(sys.argv)>1 else (Path(__file__).resolve().parents[1]/"docs/bolt/light.html").as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome",headless=True)
    p = browser.new_page(viewport={"width":375,"height":800})
    errors = []
    p.on("pageerror",lambda e: errors.append(str(e)))
    p.goto(url)
    assert not errors,errors
    data = StringIO()
    demo(data)
    def replay(text):
        p.set_input_files("#file",{"name":"trace.jsonl","mimeType":"application/json","buffer":text.encode()})
    p.locator("#at").press("End")
    replay(data.getvalue())
    p.wait_for_function("document.querySelector('#at').value==='60'")
    assert "lux" in p.inner_text("#light")
    assert "unknown" in p.inner_text("#reference")
    rows = [{"format":"light-yaw-v1","model":"SPRK+","source":"synthetic"},
            {"event":"sample","t":0,"yaw_deg":179},{"event":"sample","t":.1,"yaw_deg":-179},
            {"event":"end"}]
    replay("\n".join(map(json.dumps,rows)))
    p.wait_for_function("document.querySelector('#source').textContent.includes('SPRK+')")
    assert "turn 2.0" in p.inner_text("#yaw")
    assert "unavailable" in p.inner_text("#light")
    rows[0].update(model="BOLT",spin=True)
    rows[1]["lux"]=rows[2]["lux"]=7
    rows.insert(1,{"event":"north","north_yaw_raw":354})
    replay("\n".join(map(json.dumps,rows)))
    p.wait_for_function("document.querySelector('#reference').textContent.includes('354')")
    replay("incomplete")
    p.wait_for_selector("#error:visible")
    assert "354" in p.inner_text("#reference")
    p.click("#demo")
    assert p.evaluate("document.documentElement.scrollWidth")<=375
    assert not errors,errors
    print("BOLT, SPRK+, north reference, invalid file and mobile layout passed.")
    browser.close()
