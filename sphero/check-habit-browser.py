from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv)>1 else (Path(__file__).resolve().parents[1]/"docs/bolt/habit.html").as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome",headless=True)
    p = browser.new_page(viewport={"width":1200,"height":870})
    errors=[]
    p.on("pageerror",lambda e: errors.append(str(e)))
    p.goto(url)
    assert p.locator("#columns button").count()==24,errors
    for n,word in [(11,"unexpectedly"),(12,"Testing"),(19,"familiar"),(20,"remembered")]:
        p.locator("#columns button").nth(n-1).click()
        assert word in p.inner_text("#note")
        print(ascii(p.inner_text("#heading")),p.inner_text("#cost"))
    p.set_viewport_size({"width":375,"height":800})
    for i in range(6):
        p.select_option("#target",index=i)
        for floor in ("steady","change"):
            p.select_option("#floor",floor)
            for block in ("701","801","901"):
                p.select_option("#seed",block)
                assert p.evaluate("document.documentElement.scrollWidth")<=375
                assert p.locator("#columns button").count()==24
    assert not errors,errors
    browser.close()
