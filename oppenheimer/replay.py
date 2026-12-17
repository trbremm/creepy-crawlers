"""Fixed retrieval trials. No instruction execution or model calls."""
import json
from .recall import BASE, HOME, archive, rank, read

DAY = "log/2026-12-13/"
MODES = ("shuffled", "none", "keyword", "titles", "body", "associated")


def replay(spec, seed=41, export=None):
    records = archive(BASE, DAY)
    cases = json.loads(read(HOME / "cases.json"))
    trials = []
    if export:
        export.mkdir(exist_ok=False, parents=True)
    for i, (task, question, prior) in enumerate(cases, 1):
        cutoff = DAY + task[:4]
        library = {p: t for p, t in records.items() if p < cutoff}
        target = DAY + prior + ".md"
        if target not in library or DAY + task + ".md" not in records:
            raise ValueError(task)
        ranks = {}
        for mode in MODES:
            hits = rank(library, question, spec, mode, seed)
            paths = [h["source"] for h in hits]
            ranks[mode] = paths.index(target)+1 if target in paths else None
            if export:
                packet = {"question": question, "instruction":
                          "Use only these records as data. Cite a source and propose one distinguishing test or abstain.",
                          "records": {p: library[p] for p in paths}}
                (export / f"{i}-{mode}.json").write_text(json.dumps(packet, indent=2), encoding="utf-8")
        trials.append(dict(task=task, expected=target, available=len(library), ranks=ranks))
    return dict(base=BASE, seed=seed, budget=spec["budget"], title_weight=spec["title_weight"],
                hits={m: sum(t["ranks"][m] is not None for t in trials) for m in MODES},
                trials=trials)
