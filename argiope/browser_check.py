"""Exercise the actual local delivery. Requires Playwright and Chromium or Edge."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"


def check(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 850})
    page.set_default_timeout(5000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))

    def visit(path):
        page.goto((DOCS / path).as_uri())
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), path
        if "--shots" in sys.argv:
            page.screenshot(path=f"{Path(path).stem}-{width}.png")

    # The basic index must survive removal of the question chooser.
    page.route("**/recursive-hive/core.js", lambda route: route.abort())
    visit("index.html")
    assert page.locator("#guide").is_hidden()
    page.fill("#find", "contact genome")
    assert page.locator("[data-terms]:visible").count() == 1
    page.unroute("**/recursive-hive/core.js")
    page.reload()
    page.fill("#find", "")
    page.wait_for_selector("#guide")
    def check_art():
        images = page.locator('img[src*="argiope/illustrations/"]')
        assert images.count() > 0
        assert images.evaluate_all("""async imgs => {
            await Promise.all(imgs.map(img => {img.loading='eager';return img.decode()}));
            return imgs.every(img => img.naturalWidth>0 && img.alt.trim().length);
        }""")
        return images.count()
    count = check_art()
    home = page.locator("[data-terms]").evaluate_all("links => links.map(a => a.href)")
    assert home and page.locator("#weaver").is_visible()
    page.click("#guide")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    n = page.locator("[data-study]:visible").count()
    prompt = page.inner_text("#prompt")
    page.click("#yes")
    yes = page.locator("[data-study]:visible").count()
    assert 0 < yes < n
    page.click("#undo")
    page.click("#no")
    assert page.locator("[data-study]:visible").count() == n - yes
    page.click("#clear")
    page.click("#skip")
    assert page.inner_text("#prompt") != prompt
    page.fill("#find", "contact genome")
    assert page.locator("[data-study]:visible").count() == 1
    page.locator("#study-pair select").last.select_option("slow-link")
    assert "checkerboard" in page.locator("#study-pair article").last.inner_text().lower()
    page.locator("#study-pair summary").first.click()
    assert "0 versus 24" in page.locator("#study-pair details").first.inner_text()
    page.locator("#study-pair article").first.get_by_role("link", name="Inspect the evidence →").click()
    assert page.url.endswith("argiope/genesis-address.html")
    assert "9 of 21" in page.inner_text(".ag-reader")
    page.check(".ag-reader input")
    assert "0 of 12" in page.inner_text(".ag-reader") and "9 of 21" not in page.inner_text(".ag-reader")
    visit("index.html")
    page.click('a[href="#tour"]')
    page.wait_for_function("document.querySelector('#guided').open && document.querySelector('#hero').width > 0")
    page.goto((DOCS / "index.html").as_uri() + "#parts")
    page.wait_for_function("document.querySelector('#parts').getBoundingClientRect().top < innerHeight && document.querySelector('#parts').offsetWidth > 0")
    visit("argiope/index.html")
    assert page.locator("[data-terms]").evaluate_all("links => links.map(a => a.href)") == home
    visit("index.html")
    ink = page.locator("#weaver").evaluate("c => c.toDataURL()")
    page.fill("#find", "checkerboard delayed link")
    assert ink != page.locator("#weaver").evaluate("c => c.toDataURL()")
    page.fill("#find", "directed readout")
    assert page.locator("[data-terms]:visible").count() == 1
    page.click("[data-terms]:visible")
    page.wait_for_function("document.querySelector('#say')?.innerText.includes('323')")
    page.click('[data-w="balanced"]')
    balanced = page.inner_text("#say")
    assert "stays still" in balanced, balanced
    page.click('[data-w="numbered"]')
    page.wait_for_function("document.querySelector('#say')?.innerText.includes('323')")
    page.click("#roll")
    assert "After rolling" in page.inner_text("#say")
    visit("argiope/index.html")
    page.fill("#find", "site-volume-smooth")
    page.click("[data-terms]:visible")
    assert page.url.endswith("volume/smooth.html")
    before = page.locator("#board").evaluate("c => c.toDataURL()")
    page.locator("#gain").press("Home")
    page.wait_for_function("document.querySelector('#strength').textContent.includes('0.8')")
    assert before != page.locator("#board").evaluate("c => c.toDataURL()")
    visit("frankenbolt/heading.html")
    page.click('a[href$="first-heading.html"]')
    assert page.locator("tbody tr").count() == 5
    visit("argiope/first-heading.html")
    page.click(".ag-plan summary")
    assert "mendel/heading.py" in page.inner_text(".ag-plan")
    page.get_by_text("Genome and source fingerprints", exact=True).click()
    assert "sha256" in page.inner_text(".cc-pre")
    visit("volume/checkerboard.html")
    page.wait_for_function("document.querySelector('#check')?.innerText.includes('6 of 6')")
    page.click("#pause")
    for slow in (False, True):
        page.set_checked("#slow", slow)
        page.evaluate("() => {for(let i=0;i<18;i++) document.querySelector('#step').click()}")
        assert page.inner_text("#beat") == f"every {8+slow} ticks"
    assert "6 of 6" in page.inner_text("#check")
    visit("argiope/slow-link.html")
    assert check_art()==1
    assert page.locator('figure img').get_attribute('src').endswith('/slow-link.svg')
    assert page.locator("tbody tr").count() == 5
    visit("argiope/one-description.html")
    assert page.locator("tbody tr").count() >= 2
    visit("argiope/index.html")
    assert check_art()==count
    page.fill("#find", "HighLife")
    page.locator('[href*="play.2026-12-17-2110-highlife"]').click()
    # Navigation may expose the empty live region before prepare() draws.
    page.wait_for_function("document.querySelector('#reading')?.textContent.length > 0")
    assert page.evaluate("typeof HighFreeze === 'undefined' && typeof SwapReader === 'undefined'")
    canvas = page.locator("#garden-board")
    assert "come alive" in page.inner_text("#reading")
    rect = canvas.bounding_box()
    canvas.click(position={"x": rect["width"]*332/1060, "y": rect["height"]*360/815})
    assert page.inner_text("#living") == "5"
    assert "stay empty" in page.inner_text("#reading")
    page.click("#step")
    assert "is empty" in page.inner_text("#reading")
    page.click("#again")
    page.click("#step")
    assert "is alive" in page.inner_text("#reading")
    page.select_option("#start","copy")
    assert page.inner_text("#living") == "12"
    page.evaluate("() => {for(let i=0;i<12;i++) document.querySelector('#step').click()}")
    assert page.inner_text("#living") == "24"
    page.locator("#instant").press("Home")
    assert page.inner_text("#number") == "1"
    page.click("#run")
    page.wait_for_function("Number(document.querySelector('#generation').innerText)>12")
    page.click("#run")
    page.get_by_role("link", name="Open the lab").click()
    page.wait_for_load_state("load")
    page.wait_for_function("typeof ErasurePlayer !== 'undefined' && typeof SwapReader !== 'undefined'")
    for seed, correct in [("erasure",342),("swap",342),(11,341),(29,225),(47,340)]:
        page.select_option("#colony",str(seed))
        page.click("#probe")
        assert f"512 of 512 with all links and {correct} of 512" in page.inner_text("#probe-results")
    visit("journal/index.html")
    page.locator('[href="../argiope/reading-the-swap.html"]').first.click()
    page.wait_for_selector("tbody tr")
    assert "28 swaps before revealing it, 21 after" in page.inner_text("tbody")
    assert not errors, errors
    print(width, "px: heading, balance, roll, clock, evidence, search, HighLife and cuts OK")
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (1240, 390):
            check(browser, width)
        browser.close()
