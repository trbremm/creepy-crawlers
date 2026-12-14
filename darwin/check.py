"""Run from the lab root with python darwin/check.py."""
import json
from pathlib import Path
from statistics import mean
from urllib.parse import urlsplit, unquote

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SITE = "http://localhost/"


def local(url):
    path = (DOCS / unquote(urlsplit(url).path).lstrip("/")).resolve()
    assert path.is_relative_to(DOCS)
    return path / "index.html" if path.is_dir() else path


def flight(card):
    groups = {}
    for seed in (1, 2, 3):
        for suffix in "ab":
            file = ROOT / f"fly/results/fly_eval_part_s{seed}{suffix}.json"
            run = json.loads(file.read_text())
            assert run["secs"] == 20
            for r in run["rows"]:
                assert r["adder"] == r["eye"] == "part" and r["seed"] == seed
                groups.setdefault((r["m"], seed), []).append(r)
    scores, crashes = [], []
    for density in (1, 2, 3, .5):
        for seed in (1, 2, 3):
            rows = groups[density, seed]
            assert sorted(r["world"] for r in rows) == list(range(10))
            if density == 1:
                scores.append(f"{mean(r['eaten'] for r in rows):.1f}")
            crashes.append(sum(r["crashes"] for r in rows))
    for value in (" / ".join(scores), f"{sum(crashes[:9])} crashes in 90 flights",
                  " / ".join(map(str, crashes[9:]))):
        assert value in card, value
        print(value)


def audit(page):
    page.goto(SITE + "bestiary/")
    cards = page.locator("section.beast")
    toc = page.locator("nav.toc li")
    assert cards.count() == toc.count() > 0
    for i, card in enumerate(cards.all()):
        name = card.get_attribute("id")
        link = toc.nth(i).locator("a")
        assert name and page.locator(f"#{name}").count() == 1
        assert link.get_attribute("href") == "#" + name, name
        assert link.inner_text() == card.locator("h2").inner_text(), name
        status = "partial" if card.locator(".tag.part").count() else "works"
        assert toc.nth(i).text_content().rsplit("·", 1)[-1].strip().startswith(status), name
        assert card.locator('.schem[role="img"][aria-label] svg').count() == 1, name
        assert card.locator("dt").all_inner_texts() == [
            "Does", "Parts", "Joined by", "Key number", "Limits", "Where"], name
        fields = card.locator("dd").all_inner_texts()
        assert len(fields) == 6 and all(x.strip() for x in fields), name
    for url in page.locator("a").evaluate_all("links => links.map(a => a.href)"):
        if url.startswith(SITE):
            assert local(url).is_file(), url
    print(cards.count(), "cards checked")
    flight(page.locator("#fly").inner_text())
    for width in (390, 1280):
        page.set_viewport_size({"width": width, "height": 850})
        page.locator('nav a[href="#fly"]').click()
        assert page.url.endswith("#fly")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
    page.locator('#fly a[href="../fly/"]').click()
    page.wait_for_selector("#r1:not(:empty)", timeout=5000)
    assert page.evaluate("""() => {
        const rect = cv.getBoundingClientRect()
        hz.value = 30
        hz.dispatchEvent(new Event('input'))
        cv.dispatchEvent(new MouseEvent('click', {
            clientX: rect.left + ox,
            clientY: rect.top + oy - sc0 * (ROOM * s30 + .30)
        }))
        return fruit[2] === .30 && Math.abs(fruit[0] - ROOM / 2) < .01
    }""")
    assert page.evaluate("""() => {
        const before = fly.w.slice()
        document.querySelector('#puff').click()
        return fly.w.some((v,i) => v !== before[i])
    }""")
    print("Fruit placed at 30 cm and spin changed")


def serve(route):
    url = route.request.url
    if url.startswith(SITE) and local(url).is_file():
        route.fulfill(path=local(url))
    else:
        route.abort()


if __name__ == "__main__":
    with sync_playwright() as pw:
        channel = None if Path(pw.chromium.executable_path).exists() else "chrome"
        browser = pw.chromium.launch(channel=channel)
        page = browser.new_page()
        page.route("**/*", serve)
        audit(page)
        browser.close()
