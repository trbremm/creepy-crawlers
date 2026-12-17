"""Exercise the actual page and a one-gene variant with Playwright and Chrome."""
import json
from pathlib import Path
import sys
from statistics import mean

from playwright.sync_api import sync_playwright

folder = Path(__file__).resolve().parent
root = folder.parent
sys.path.insert(0, str(root))
from mendel.toy import express

source = (folder / "levels.json").read_text(encoding="utf8")
runs = json.loads(source)
genes = json.loads((folder / "toy.genome.json").read_text(encoding="utf8"))
url = (root / "docs" / genes["slug"] / "index.html").as_uri()
other = dict(genes, mark="beads" if genes["mark"] == "stems" else "stems")
variant = express(other, source, (folder / "README.md").read_text(encoding="utf8"))[1]


def verify(page, arm, levels, measure):
    readings = [row[measure] for run in runs if run["arm"] == arm
                for row in run["rows"] if row["levels"] == levels]
    expected = f"mean {mean(readings):.4g} ({len(readings)} rows)"
    result = page.locator("#result").inner_text()
    assert expected in result, (result, expected)
    assert page.locator("#toy-column").get_attribute("aria-valuetext") == str(levels)
    # Occasional single-channel rounding differences are also present on identical redraws.
    pixels = page.locator("#stage").evaluate("""canvas => {
        const ctx = canvas.getContext('2d');
        const image = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
        const previous = window.lastImage || image;
        let different = 0;
        for (let i = 0; i < image.length; i += 4) {
            if (Math.abs(image[i] - previous[i]) > 8) different++;
        }
        window.lastImage = image;
        return different;
    }""")
    return result, pixels


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    for width in (390, 1280):
        for theme in ("light", "dark"):
            page = browser.new_page(viewport={"width": width, "height": 850}, color_scheme=theme)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(url)
            initial, _ = verify(page, "levels", 2, genes["first"])
            page.get_by_text("Try a drawing gene").click()
            page.get_by_role("button", name="Show " + other["mark"]).click()
            unchanged, preview = verify(page, "levels", 2, genes["first"])
            assert unchanged == initial and preview > 100
            with page.expect_download() as download:
                page.get_by_text("Save genome").click()
            assert json.loads(download.value.path().read_text(encoding="utf8")) == other
            page.get_by_role("button", name="Show " + genes["mark"]).click()
            page.locator("#toy-column").press("End")
            _, moved = verify(page, "levels", 5, genes["first"])
            page.get_by_role("button", name="slow only", exact=True).click()
            _, switched = verify(page, "slow_only", 5, genes["first"])
            page.get_by_role("button", name="total ticks", exact=True).click()
            final, changed = verify(page, "slow_only", 5, "total_ticks")
            assert min(moved, switched, changed) > 100, (moved, switched, changed)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.locator("#toy-column").press("Home")
            page.get_by_role("button", name="levels", exact=True).click()
            page.get_by_role("button", name=genes["first"], exact=True).click()
            original = page.locator("#stage").evaluate("c => c.toDataURL()")
            page.route("**/toy.js", lambda route: route.fulfill(body=variant, content_type="text/javascript"))
            page.goto(url)
            same, _ = verify(page, "levels", 2, genes["first"])
            assert same == initial and original != page.locator("#stage").evaluate("c => c.toDataURL()")
            assert not errors, errors
            print(width, theme, initial, final)
            page.close()
    browser.close()
