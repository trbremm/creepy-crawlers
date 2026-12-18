"""Public projections of Pandora's Insight checks. No history or suggestions."""
from html import escape as h
from mendel.experiment import load


def inspect_studies(root, genes):
    from insight import Shelf, catalog, receiver
    from insight.growth import combine

    shelf = root / "insight/shelf.json"
    if not shelf.exists():
        return {}
    book = load(shelf)
    grown = root / "insight/grown.json"
    if grown.exists():
        book = combine(root, book, load(grown))
    knowledge = Shelf(catalog(root), book)
    reviews = {}
    for key, g in genes.items():
        study = knowledge.studies.get(key, {})
        plan = knowledge.plan(g["parts"], study.get("parts", {}))
        # Never publish local candidate paths or exceptions from an invalid input.
        review = dict(status=plan["status"], steps=[], missing=[])
        if plan["status"] == "mapped":
            review["steps"] = [dict(source=x["source"], output=x["provides"])
                               for x in plan["order"]]
        else:
            review["missing"] = [p for p in g["parts"] if p not in study.get("parts", {})]
        read = receiver(root, g["sources"], study.get("reader"))
        review["reader"] = read["status"]
        if "coarse" in read and "refined" in read:
            review["comparison"] = [dict(fields=r["keys"], pairs=r["pairs"], conflicts=len(r["lost"]))
                                    for r in (read["coarse"], read["refined"])]
            review["target"] = read["target"]
        reviews[key] = review
    return reviews


def panel(review):
    if not review:
        return ""
    if review["steps"]:
        steps = "".join(f'<li><code>{h(s["source"])}</code> → {h(s["output"])}</li>'
                        for s in review["steps"])
        plan = f"<p>Insight traced these steps in build order. The map checks connections. It does not rerun the experiment.</p><ol>{steps}</ol>"
    elif review["missing"]:
        plan = "<p>Still missing a recipe for " + ", ".join(map(h, review["missing"])) + ".</p>"
    else:
        plan = "<p>The dependency check stopped before it could trace a complete recipe.</p>"
    comparison = ""
    if "comparison" in review:
        views = []
        for r in review["comparison"]:
            fields = ", ".join(map(h, r["fields"]))
            views.append(f'<span>Using {fields}, <strong>{r["conflicts"]} of {r["pairs"]}</strong> matching pairs disagree.</span>')
        extra = review["comparison"][1]["fields"][-1]
        comparison = f"""<section class="ag-reader">
<h2>What can the reader tell apart?</h2>
<p>Pair records that look identical to the reader. Count how often they give different values for <code>{h(review["target"])}</code>.</p>
<label><input type="checkbox"> Include <b>{h(extra)}</b> in the comparison</label>
<p aria-live="polite">{views[0]}{views[1]}</p>
<p>Recorded observations only. Adding a field can leave fewer pairs to test. No pairs means no test.</p></section>"""
    else:
        plan += "<p>A separate test of what the next part can read is still missing or incomplete.</p>"
    return comparison + f'<details class="cc-more-text ag-plan"><summary>What can Pandora trace?</summary>{plan}</details>'
