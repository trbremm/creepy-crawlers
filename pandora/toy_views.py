"""Plan the website's drawing work outside the sensor/action loop.

The site build hands Pandora its complete page registry. Preserve the existing
geometry supplier unless there is a tested card + shape adapter. A view route
makes no claim about the controller, or whether the page is a replay.
"""
from pathlib import Path
import re
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
GOAL = "Then revamp all toys to go through Pandora and the engine and adapt the websites"
BODIES = {"joint/": ["fish"], "bodygen/": ["fish", "pillbug"], "water/": ["fish"], "pillbug/": ["pillbug"]}
ENGINE = ["bodygen/davinci.js", "bodygen/leonardo.js", "bodygen/facets.js"]


def plan(registry, docs=ROOT / "docs"):
    docs = Path(docs)
    routes = {}
    for asset in [*ENGINE, "style/toy-view.js"]:
        if not (docs / asset).is_file():
            raise ValueError(f"Missing DaVinci supplier {asset}")
    for page in registry["pages"]:
        path = page["path"]
        if page["rank"] == "skip":
            continue
        # pandora.toy.generate plans its registry before writing index.html.
        # The research template supplies the kit for both new and rebuilt slugs.
        if page.get("recipe"):
            routes[path] = {"via": "kit"}
            continue
        file = docs / path
        if file.is_dir():
            file /= "index.html"
        html = file.read_text(encoding="utf-8")
        if path in BODIES:
            for body in BODIES[path]:
                for source in [f"bodygen/shapes/{body}.shape.json", f"autobrain/bodies/{body}.body.json"]:
                    if not (docs.parent / source).is_file():
                        raise ValueError(f"{path} lacks {source}")
            if 'value="facets"' not in html:
                raise ValueError(f"{path} lacks the body drawing control")
            routes[path] = {"via": "plan", "bodies": BODIES[path]}
        elif path in ("volume/seams.html", "volume/", "volume/lattice.html", "volume/passes.html"):
            routes[path] = {"via": "canvas"}
        elif path == "godot-fly/":
            routes[path] = {"via": "godot"}
        elif re.search(r"<canvas\b", html, re.I):
            routes[path] = {"via": "kit" if "style/pyro.js" in html else "canvas"}
    return {"engine": ENGINE, "routes": routes}


if __name__ == "__main__":
    import json
    result = plan(json.loads((ROOT / "docs/pages.json").read_text(encoding="utf-8")))
    print(GOAL)
    print(Counter(r["via"] for r in result["routes"].values()))
    for path, route in result["routes"].items():
        print(path, route["via"], *route.get("bodies", []))
