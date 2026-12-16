"""Two offline schools sharing an incumbent, protection gates and a ledger."""
import json
from pathlib import Path
from mendel import design_school as design
from .design_school import evaluate

HOME = Path(__file__).resolve().parents[1] / "frankenbolt-horizon"
OUT = HOME / "transfer"


def read(path):
    return json.loads(path.read_bytes())


def save(name, value, verify):
    path = OUT / (name + ".json")
    if verify:
        if read(path) != value:
            raise ValueError(path)
    else:
        with path.open("x") as f:
            json.dump(value, f, indent=2, allow_nan=False)


def select(parent, rounds, measure, protect, rank, cost, port, fixed):
    """Minimize first rank component strictly. Other components break sibling ties."""
    def recipe(card):
        return {k:v for k,v in card.items() if k != "parent"}

    rows = []
    def test(card, stage, ancestor):
        row = dict(id=len(rows), parent=ancestor, stage=stage, recipe=recipe(card),
                   cost=cost(card), score=measure(card), decision="retained")
        rows.append(row)
        return row

    best = first = test(parent, "founder", None)
    for stage, proposals in rounds:
        eligible = []
        for child in proposals(parent):
            item = test(child, stage, best["id"])
            score = item["score"]
            reasons = protect(first["score"], best["score"], score)
            if rank(score)[0] >= rank(best["score"])[0]:
                reasons.append("no strict target gain")
            if reasons:
                item["decision"] = ", ".join(reasons)
            else:
                eligible.append((child, item))
                item["decision"] = "outranked"
        if eligible:
            parent, best = min(eligible, key=lambda pair: rank(pair[1]["score"]))
            best["decision"] = "retained"
    return parent, dict(port=port, fixed=fixed, rows=rows, selected=best["id"])


def reconstruct(verify):
    slip = HOME / "slip"
    cases = read(slip / "trials.json")
    assert sorted(set(c["seed"] for c in cases)) == list(range(101,113))
    winner, ledger = select(
        design.write(read(slip / "genome.json")),
        [(s, lambda p,s=s: design.children(p,s)) for s in ("material","junction")],
        lambda c: evaluate(c,cases)["rmse"],
        lambda _,b,s: ["ordinary regression"] if s["ordinary"] > b["ordinary"] else [],
        lambda s: (s["slip"],),
        lambda c: dict(contacts=1024, extra_coefficients=48*(1+2*c["order"]) if c["frame"]!="none" else 0),
        "100 ms acceleration", "slip/genome.json, worlds 101-112, ordinary protected, slip minimized")
    original = HOME / "design-school"
    assert winner == read(original / "genome.json")
    for r,o in zip(ledger["rows"],read(original / "lineage.json"),strict=True):
        assert r["recipe"] == o["recipe"] and r["score"] == o["rmse"]
        assert (r["decision"] == "retained") == o.get("selected",True)
    save("prediction", ledger, verify)


if __name__ == "__main__":
    reconstruct(False)
