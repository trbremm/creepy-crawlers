"""Optional browser replay. Requires Playwright and local Chrome."""
import json
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
from .relations import descriptor, artifacts, RAILS

page = Path(__file__).resolve().parents[1] / "docs/volume/relations.html"
with sync_playwright() as pw, TemporaryDirectory() as temp:
    browser = pw.chromium.launch(channel="chrome")
    tab = browser.new_page(viewport={"width":1280,"height":850})
    errors = []
    tab.on("pageerror", lambda e: errors.append(str(e)))
    tab.goto(page.as_uri())
    tab.wait_for_timeout(1450)
    assert not errors,errors
    tab.screenshot(path=str(Path(temp)/"stage.png"))
    for width in [1280,390]:
        tab.set_viewport_size({"width":width,"height":850})
        tab.click("#reset")
        for start in [0, 1]:
            if start:
                tab.click("#source")
            for edit, exits in [("X", [1-start, 1-start, 1, 0]), ("Z", [1, 0, 0, 0])]:
                tab.select_option("#edit", edit)
                for path, end in zip(["XX", "II", "ZI", "IZ"], exits):
                    button = tab.locator(f'button[data-path="{path}"]')
                    button.press("Enter")
                    assert button.get_attribute("aria-pressed") == "true"
                    assert tab.input_value("#edit") == edit
                    assert tab.inner_text("#exit") == f"Start {start} → exit {end}"
                    assert f"{start} → {end}" in tab.inner_text("#answer")
        tab.click("#reset")
        tab.select_option("#edit","Z")
        assert "0 → 1" in tab.inner_text("#answer")
        for i in [0,1]:
            for _ in range(3):
                tab.locator("#path button").nth(i).click()
        assert "0 → 0" in tab.inner_text("#answer")
        tab.select_option("#edit","I")
        tab.click("#double")
        tab.click("#double")
        tab.select_option("#cut","3")
        tab.select_option("#edit","X")
        tab.click("#source")
        assert "1 → 0" in tab.inner_text("#answer")
        tab.select_option("#world",index=1)
        assert "right → left" in tab.inner_text("#answer")
        tab.select_option("#world",index=2)
        assert "true → false" in tab.inner_text("#answer")
        with tab.expect_download() as save:
            tab.click("#save")
        tree = json.loads(save.value.path().read_text())
        cases = artifacts.build(descriptor(tree))["payload"]["cases"]
        assert [c["trace"][0][0] for c in cases] == [True,False]
        tab.select_option("#world",index=0)
        tab.click("#undo")
        assert tab.input_value("#edit") == "I"
        assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
    for a,b,e in product(RAILS,repeat=3):
        data = tab.evaluate("""([a,b,e])=>{
            set(a+b,1,e)
            return [tree(word),fold(tree(word))]
        }""",[a,b,e])
        cases = artifacts.build(descriptor(data[0]))["payload"]["cases"]
        assert data[1] == [c["trace"][0][0] for c in cases]
    assert not errors,errors
    browser.close()
    print("Both sizes, downloads and 64 paths passed")
