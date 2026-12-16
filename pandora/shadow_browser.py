"""Optional offline acceptance test. Requires Playwright and local Chrome."""
from playwright.sync_api import sync_playwright
from .shadow_page import LAB


def check():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        for width in (1280,390):
            page = browser.new_page(viewport={"width":width,"height":850},has_touch=True,offline=True)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.set_default_timeout(4000)
            page.goto((LAB/"shadow.html").as_uri())
            assert not errors, errors
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            def click(name):
                button = page.locator("#"+name)
                button.evaluate("b=>b.scrollIntoView({block:'center'})")
                button.click()
            click("reach")
            page.wait_for_function("document.querySelector('#event').textContent.includes('cm')")
            print(width, page.inner_text("#event"))
            click("pause")
            click("save")
            if page.locator(".cc-unpin").is_visible():
                page.locator(".cc-unpin").click()
            before = page.inner_text("#metrics")
            click("birth")
            assert before != page.inner_text("#metrics")
            click("restore")
            assert before == page.inner_text("#metrics")
            click("anatomy")
            click("anatomy")
            page.select_option("#gene","1")
            click("grow")
            assert "120 ms" in page.inner_text("#lineage")
            page.locator("canvas").scroll_into_view_if_needed()
            box = page.locator("canvas").bounding_box()
            page.touchscreen.tap(box["x"]+box["width"]*.33,box["y"]+box["height"]*.265)
            page.wait_for_function("document.querySelector('#event').textContent.includes('Closing')")
            click("interrupt")
            click("dim")
            page.wait_for_function("document.querySelector('#level').textContent==='21'")
            click("clear")
            page.locator("#long").check()
            click("grow")
            assert "extended shade" in page.inner_text("#lineage")
            page.wait_for_timeout(300)
            page.locator("#scrub").fill("0")
            assert page.inner_text("#time") != "Live"
            click("live")
            assert not errors, errors
            page.close()
        browser.close()


if __name__ == "__main__":
    check()
