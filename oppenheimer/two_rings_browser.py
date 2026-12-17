from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge")
    page = browser.new_page(viewport={"width":1280,"height":850})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto((Path(__file__).resolve().parents[1]/"docs/two-rings/index.html").as_uri())
    page.set_default_timeout(5000)

    def check(answer, phrase):
        text = page.inner_text("#reply")
        print(text, errors)
        assert not errors and text.startswith("Reply "+str(answer)+" ") and phrase in text

    check(2, "matches")
    page.select_option("#q","4")
    check(7, "differs")
    page.check("#mute")
    check(7, "unknown")
    page.uncheck("#mute")
    check(7, "differs")
    page.click("#swap")
    check(7, "matches")
    page.click("#cut")
    check(7, "unknown")
    page.click("#cut")
    check(7, "differs")
    page.select_option("#a","4")
    page.select_option("#b","7")
    page.click("#store")
    check(7, "matches")
    page.click("#play")
    page.wait_for_function("document.querySelector('#tick').value !== '96'")
    page.wait_for_function("document.querySelector('#tick').value==='96' && document.querySelector('#reply').textContent.startsWith('Reply')",timeout=8000)
    check(7, "matches")
    page.set_viewport_size({"width":390,"height":800})
    page.select_option("#q","1")
    check(2, "differs")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    browser.close()
