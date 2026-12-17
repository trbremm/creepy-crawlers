"""Offline inspection of Escher's two wing fixtures through DaVinci."""
import base64
import json
import subprocess
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
REV = "e87b86dcd28791b8bd0f15c6e5580ed848b7c059"


def mounts(index):
    folder = ROOT / "parts_lab" / f"mount-{index}"

    def read(name):
        return json.loads((folder / f"{name}.json").read_bytes())

    anatomy = read("anatomy")
    forms = read("drawing")["forms"]
    assert read("receipt")["strokes"] == 131
    parts = sorted(anatomy["mounts"], key=lambda m: m["strokes"][0])
    rows = []
    for layer, *transform in forms["animal"]:
        assert transform == [0, 0, 1, 1, 0]
        for row in forms[layer]:
            m = parts[len(rows)]
            assert layer == f"layer{m['layer']}"
            assert row[:3] == [m["form"], *m["anchor"]]
            if m["part"] == "wing":
                assert m["segment"] == (1, 5)[index]
                assert row[1] == forms["layer2"][m["segment"] - 1][1]
            rows.append(row)
    assert len(rows) == len(parts) == 13
    return rows


def main():
    source = subprocess.check_output(["git", "show", REV + ":docs/bodygen/facets.js"])
    a, b = mounts(0), mounts(1)
    assert a[2:] == b[2:]
    for left, right in zip(a[:2], b[:2]):
        assert left[0] == right[0] == "wing"
        assert left[2:] == right[2:] and left[1] != right[1]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge")
        page = browser.new_page()
        page.evaluate("window.DaVinci = {}")
        page.add_script_tag(content=source.decode())
        result = page.evaluate((ROOT / "wing_plate.js").read_text(), [a, b])
        browser.close()
    (ROOT / "wings.png").write_bytes(base64.b64decode(result["png"].split(",")[1]))
    print(json.dumps(result["checks"], indent=2))


if __name__ == "__main__":
    main()
