"""Compile existing page genomes into the same validated study contract as new work."""
import re
from mendel.experiment import load, require, validate, string


def adapt(root, records):
    guide = load(root / "argiope/studies.json")
    studies = {}
    for record in records:
        key = record["id"]
        row = record["routes"][0]
        if key in guide["support"] or row["rank"] == "skip" or not row["path"]:
            continue
        source = f"experiments/site/{key}.json"
        page = load(root / source)
        fields = page["fields"]
        title = row["title"]
        annotation = guide["studies"].get(key, {})
        topic = annotation.get("part", row.get("level", "Instrument").capitalize())
        action = annotation.get("try", row.get("blurb") or fields.get("p") or
                                "Inspect the starting view and change one available control.")
        require(string(topic) and string(action), f"Invalid study guidance for {key}")
        labels = [v for k, v in fields.items() if k.startswith(("label", "button"))
                  and len(v) < 70 and v.strip()]
        starts = [f"{k} = {v}" for k, v in page["initial"].items()]
        summary = row.get("blurb") or next((v for k,v in fields.items()
                    if k.startswith("p") and 48 <= len(v) <= 360), action)
        prompt = re.search(r"(?:^|[.!]\s+)([^?.!]{10,150}\?)", summary)
        question = row.get("question") or (prompt.group(1) if prompt and not title.endswith("?") else title)
        parts = [topic]
        if row.get("level") and row["level"].capitalize() != topic:
            parts.append(row["level"].capitalize())
        # Keep a demonstration distinct from an experimental result. Only cite
        # properties the page actually declares. Never infer a scientific score.
        facts = [["Starting settings", ", ".join(starts), "Page genome"]] if starts else []
        if labels:
            facts.append(["Controls and labels", " · ".join(dict.fromkeys(labels[:8])), "Instrument layout"])
        if not facts:
            facts.append(["From the original page", summary, "Author description"])
        baseline = ("Start again with " + ", ".join(starts) + "." if starts else
                    "Return to the opening view before repeating the comparison.")
        g = dict(version=1, id=key, phase="ship", instrument="site",
                 initial={"page": record["play"]}, title=title, question=question,
                 mechanism=summary, parts=parts, **{"try": action},
                 observe="Look for the first difference between the two views.",
                 prediction="Before trying it, pick one feature you expect to change and one that should stay the same.",
                 control=baseline+" Keep the other settings fixed.",
                 procedure=action+" "+baseline,
                 limits="This guide describes the original instrument. Its settings do not establish a new result.",
                 status="demonstration", claims=facts, sources=[source, "argiope/studies.json"],
                 source_revision="main", related=[])
        studies[key] = validate(g, key, root)
    return studies


def inventory(root):
    """Report source coverage locally. Notebook text is never a publication input."""
    from pandora.ship import deliver
    import json
    from collections import Counter
    catalogue = json.loads(deliver(root)["argiope/catalog.json"])
    studies = catalogue["experiments"]
    cited = {path for s in studies for path in s["genome"]["sources"]}
    notes = sorted(p.relative_to(root).as_posix() for p in (root/"log").glob("????-??-??/*.md"))
    unlinked = [p for p in notes if p not in cited]
    return dict(studies=len(studies), instruments=dict(Counter(s["genome"]["instrument"] for s in studies)),
                pages=len(catalogue["pages"]), support=[r["id"] for r in catalogue["pages"] if "study" not in r],
                drafts=[p.stem for p in sorted((root/"experiments").glob("*.json")) if load(p)["phase"]=="draft"],
                notebooks=len(notes), unlinked_count=len(unlinked), unlinked=unlinked)
