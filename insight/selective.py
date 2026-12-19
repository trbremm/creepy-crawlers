"""Frozen Voice readers for two distinct queries about the same append."""
from mendel.experiment import ROOT, load
from pandora.recipe_hive import Supplier, execute

COMMON = {"mendel/return_seams.py", "volumes/selective.mjs", "pandora/selective.mjs"}
FILES = COMMON | {"insight/selective.py", "volumes/voice.mjs", "volumes/return_seams.mjs",
                  "mendel/voice.py", "pandora/selective.py", "pandora/seam_school.py",
                  "pandora/seam_port.py", "pandora/contact_lab.py", "pandora/seam_cases.py"}
READERS = {"position": ("rail", "AB", "pandora/selective.py"),
           "relation": ("meaning", "ordinary", "pandora/meaning.py")}
DOMAINS = {}
OPS = {}
for goal, (folder, suffix, source) in READERS.items():
    anchors = COMMON | {source, f"ouroboros/{folder}/scores.json"}
    DOMAINS[goal] = anchors, {"Ouroboros": goal+"-state", "Mendel": goal+"-board",
                              "Voice tissue": goal+"-wave", "Pandora": goal}
    FILES.update(anchors)
    FILES.update(f"ouroboros/{folder}/{seed}-{suffix}.json" for seed in (11,29,47))


def checkpoint(ctx):
    folder, suffix, _ = READERS[ctx["goal"]]
    return load(ROOT/f"ouroboros/{folder}/{ctx['seed']}-{suffix}.json")


def board(ctx, state):
    # Only the extraction subprocess loads the numerical runtime.
    from pandora.selective import dna
    dna.grow(state["gene"])
    return state


def read(ctx, state, swap=False):
    relational = ctx["goal"] == "relation"
    cues = ["K","M"] if relational else ["","A"]
    if swap:
        cues = ["M","K"] if relational else ["","B"]
    packet = dict(stream=[0,4,7,6], cues=cues)
    if relational:
        jobs = dict(queries=[dict(packet, append=[5])])
    else:
        jobs = dict(trials=[dict(packet, extra=5, shifted=cues)])
    from pandora.selective import worker
    result, = worker(state["gene"], saved=state, **jobs)
    return result


def compare(ctx, row):
    old = [1,1,0]
    newer = [1,1,1]
    prior = [1,0,1]
    relational = ctx["goal"] == "relation"
    expected = [prior,old] if relational else [old,prior]
    after = row["shifted" if relational else "after"]
    return dict(before=int(row["answers"] == expected),
                append=int(after == [newer,old]),
                cut=int(row["cut"] == [[None]*3]*2),
                cold=int(row["intact"] and row["resumed"] == after))


for goal, (_, _, source) in READERS.items():
    state, model, wave = [goal+"-"+s for s in ("state","board","wave")]
    OPS[goal] = (
        Supplier(state, source, state, (), checkpoint),
        Supplier(model, "mendel/return_seams.py", model, (state,), board),
        Supplier(wave, "volumes/selective.mjs", wave, (model,), read),
        Supplier(goal+"-shift", "volumes/selective.mjs", wave, (model,),
                 lambda c,s: read(c,s,True)),
        Supplier(goal+"-reply", "pandora/selective.mjs", goal, (wave,), compare),
    )

TRUTH = dict(before=1, append=1, cut=1, cold=1)


def probe(plan, fresh=False):
    goal = next(k for k in READERS if k in plan)
    if not fresh:
        return execute(plan, goal=goal, seed=11)[goal]
    rows = {str(seed): execute(plan, goal=goal, seed=seed)[goal] for seed in (29,47)}
    if any(row != TRUTH for row in rows.values()):
        raise ValueError(f"{goal} selective replay failed {rows}")
    return rows
