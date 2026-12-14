"""Exercise the delivered page from disk. Requires Playwright and local Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from tempfile import gettempdir

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    for width in (1310,390):
        page = browser.new_page(viewport=dict(width=width,height=890))
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto((Path(__file__).resolve().parents[1]/"docs/babel/index.html").as_uri())
        def click(id):
            page.locator("#"+id).evaluate("(el)=>el.click()")
        def expect(t):
            assert t in page.inner_text("#story"), page.inner_text("#story")
        assert not errors, errors
        for _ in range(14):
            click("step")
        expect("14 · 4/4")
        page.screenshot(path=str(Path(gettempdir())/f"babel{width}.png"))
        for key,score in zip("flip clear cut clear delay clear opposite opposite apart meet join".split(),
                             [0,4,2,4,2,4,0,4,4,0,4]):
            click(key)
            expect(f"{score}/4")
        page.select_option("#scale",index=2)
        page.locator("#hurt").fill("2")
        expect("0/4")
        page.locator("details summary").nth(1).click()
        click("restart")
        for _ in range(4):
            click("encounter")
        expect("4/4")
        click("restart")
        click("both")
        for _ in range(4):
            click("encounter")
        assert "4/4" not in page.inner_text("#story")
        page.locator("details summary").last.click()
        page.check("#forget")
        assert "door 0" in page.inner_text("#time")
        click("first")
        page.locator("#price").fill("2")
        click("step")
        expect("1.0 / 2")
        click("first")
        click("strict")
        for _ in range(14):
            click("step")
        expect("14 · 2/4")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        print(width,"OK")
    browser.close()
